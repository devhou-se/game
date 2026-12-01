// Command devhouse-online is the backend of the online game (mmo.devhou.se).
//
//	devhouse-online              serve (configured by the environment; see online/.env.example)
//	devhouse-online healthcheck  GET its own /healthz; exit 0 when it answers 200, else 1
package main

import (
	"context"
	"errors"
	"fmt"
	"log/slog"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/devhou-se/game/online/server/internal/online"
)

func main() {
	if len(os.Args) > 1 {
		switch os.Args[1] {
		case "healthcheck":
			os.Exit(healthcheck())
		default:
			fmt.Fprintf(os.Stderr, "usage: %s [healthcheck]\n", os.Args[0])
			os.Exit(2)
		}
	}
	log := slog.New(slog.NewTextHandler(os.Stdout, nil))
	if err := run(log); err != nil {
		log.Error("stopped", "err", err.Error())
		os.Exit(1)
	}
}

func healthcheck() int {
	u, err := online.HealthURL(os.Getenv("LISTEN_ADDR"))
	if err != nil {
		fmt.Fprintln(os.Stderr, "LISTEN_ADDR:", err)
		return 1
	}
	client := &http.Client{Timeout: 5 * time.Second}
	resp, err := client.Get(u)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		return 1
	}
	resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		fmt.Fprintln(os.Stderr, "healthz:", resp.Status)
		return 1
	}
	return 0
}

func run(log *slog.Logger) error {
	cfg, err := online.ConfigFromEnv(os.Getenv)
	if err != nil {
		return err
	}
	ctx, stop := signal.NotifyContext(context.Background(), syscall.SIGTERM, os.Interrupt)
	defer stop()

	var store online.Store
	var cache online.Cache
	if cfg.DevMemory {
		log.Warn("DEV_MEMORY=1: saves are kept in memory and lost when the server stops")
		store, cache = online.NewMemStore(), online.NewMemCache()
	} else {
		pg, err := openStore(ctx, log, cfg.DatabaseURL)
		if err != nil {
			return err
		}
		store = pg
		rc, err := online.NewRedisCache(cfg.RedisURL)
		if err != nil {
			return err
		}
		cache = rc
	}
	defer store.Close()
	defer cache.Close()
	if cfg.GitHubMock {
		log.Warn("GITHUB_MOCK=1: sign-in goes to the mock GitHub", "at", cfg.GitHubWebBase)
	}

	repo := online.NewRepo(store, cache, log, cfg.SessionTTL)
	go repo.Maintain(ctx)
	srv := &http.Server{
		Addr:              cfg.ListenAddr,
		Handler:           online.NewServer(cfg, repo, online.NewGitHub(cfg), log),
		ReadHeaderTimeout: 10 * time.Second,
		ReadTimeout:       30 * time.Second,
		WriteTimeout:      60 * time.Second,
		IdleTimeout:       2 * time.Minute,
		MaxHeaderBytes:    64 << 10,
	}
	errc := make(chan error, 1)
	go func() {
		log.Info("listening", "addr", cfg.ListenAddr, "public_url", cfg.PublicURL)
		errc <- srv.ListenAndServe()
	}()
	select {
	case err := <-errc:
		return err
	case <-ctx.Done():
	}
	log.Info("stopping")
	sctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
	defer cancel()
	if err := srv.Shutdown(sctx); err != nil && !errors.Is(err, http.ErrServerClosed) {
		return err
	}
	return nil
}

// openStore connects to Postgres and migrates, retrying for a minute while
// the database starts.
func openStore(ctx context.Context, log *slog.Logger, url string) (*online.PGStore, error) {
	deadline := time.Now().Add(time.Minute)
	for {
		actx, cancel := context.WithTimeout(ctx, 10*time.Second)
		pg, err := online.OpenPGStore(actx, url)
		cancel()
		if err == nil {
			return pg, nil
		}
		if time.Now().After(deadline) || ctx.Err() != nil {
			return nil, fmt.Errorf("postgres: %w", err)
		}
		log.Warn("postgres not ready, retrying", "err", err.Error())
		select {
		case <-time.After(2 * time.Second):
		case <-ctx.Done():
			return nil, ctx.Err()
		}
	}
}
