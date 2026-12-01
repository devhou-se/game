// Command devhouse-online is the backend of the online game (mmo.devhou.se).
//
//	devhouse-online              serve (configured by the environment; see online/.env.example)
//	devhouse-online healthcheck  GET its own /healthz; exit 0 when it answers 200, else 1
//	devhouse-online ban <login> [reason…]   refuse sign-in and the live socket, end every session (#561)
//	devhouse-online unban <login>
//	devhouse-online kick <login>            end every session and the live socket; they can sign in again
//	devhouse-online bans                    list the bans
//
// The four owner's commands need DATABASE_URL and REDIS_URL (they reach the
// running server through Redis): `docker compose exec online /devhouse-online …`.
package main

import (
	"context"
	"errors"
	"fmt"
	"log/slog"
	"net/http"
	"os"
	"os/signal"
	"strings"
	"syscall"
	"time"

	"github.com/devhou-se/game/online/server/internal/online"
)

func main() {
	if len(os.Args) > 1 {
		switch os.Args[1] {
		case "healthcheck":
			os.Exit(healthcheck())
		case "ban", "unban", "kick", "bans":
			os.Exit(moderate(os.Args[1], os.Args[2:]))
		default:
			fmt.Fprintf(os.Stderr, "usage: %s [healthcheck | ban <login> [reason…] | unban <login> | kick <login> | bans]\n", os.Args[0])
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
	api := online.NewServer(cfg, repo, online.NewGitHub(cfg), log)
	go api.Hub().Control(ctx)
	srv := &http.Server{
		Addr:              cfg.ListenAddr,
		Handler:           api,
		ReadHeaderTimeout: 10 * time.Second,
		ReadTimeout:       30 * time.Second,
		WriteTimeout:      60 * time.Second,
		IdleTimeout:       2 * time.Minute,
		MaxHeaderBytes:    64 << 10,
	}
	// Shutdown neither waits for nor closes the live sockets (hijacked): the hub
	// closes them with 1001 and the browsers reconnect to the next server
	srv.RegisterOnShutdown(api.Hub().Close)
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

// moderate runs one of the owner's commands against the store and Redis.
func moderate(cmd string, args []string) int {
	usage := map[string]string{"ban": "ban <login> [reason…]", "unban": "unban <login>", "kick": "kick <login>", "bans": "bans"}
	if (cmd == "bans") != (len(args) == 0) || (cmd != "ban" && len(args) > 1) {
		fmt.Fprintf(os.Stderr, "usage: %s %s\n", os.Args[0], usage[cmd])
		return 2
	}
	if os.Getenv("DEV_MEMORY") == "1" {
		fmt.Fprintln(os.Stderr, "DEV_MEMORY=1: the server's memory cannot be reached from another process")
		return 1
	}
	dbURL, redisURL := os.Getenv("DATABASE_URL"), os.Getenv("REDIS_URL")
	if dbURL == "" || redisURL == "" {
		fmt.Fprintln(os.Stderr, "DATABASE_URL and REDIS_URL are required")
		return 1
	}
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	store, err := online.OpenPGStore(ctx, dbURL)
	if err != nil {
		fmt.Fprintln(os.Stderr, "postgres:", err)
		return 1
	}
	defer store.Close()
	cache, err := online.NewRedisCache(redisURL)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		return 1
	}
	defer cache.Close()
	log := slog.New(slog.NewTextHandler(os.Stderr, &slog.HandlerOptions{Level: slog.LevelError}))
	repo := online.NewRepo(store, cache, log, 0)
	report := func(verb string, m online.Moderation) {
		if m.User == nil {
			fmt.Printf("%s %s: no player has that login yet; they are refused if they sign in\n", verb, args[0])
			return
		}
		fmt.Printf("%s %s (id %d): %d session(s) ended\n", verb, m.User.Login, m.User.ID, m.Sessions)
		if !m.Published {
			fmt.Fprintln(os.Stderr, "warning: Redis could not be reached, so a socket open now stays open until it reconnects")
		}
	}
	switch cmd {
	case "ban":
		m, err := repo.Ban(ctx, args[0], strings.Join(args[1:], " "))
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			return 1
		}
		report("banned", m)
	case "kick":
		m, err := repo.Kick(ctx, args[0])
		if errors.Is(err, online.ErrNotFound) {
			fmt.Fprintf(os.Stderr, "no player has the login %s\n", args[0])
			return 1
		}
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			return 1
		}
		report("kicked", m)
	case "unban":
		found, err := repo.Unban(ctx, args[0])
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			return 1
		}
		if !found {
			fmt.Printf("%s was not banned\n", args[0])
			return 0
		}
		fmt.Printf("unbanned %s\n", args[0])
	case "bans":
		bans, err := store.Bans(ctx)
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			return 1
		}
		if len(bans) == 0 {
			fmt.Println("no bans")
		}
		for _, b := range bans {
			id := "id unknown"
			if b.UserID != 0 {
				id = fmt.Sprintf("id %d", b.UserID)
			}
			fmt.Printf("%s\t%s\t%s\t%s\n", b.Login, id, b.Created.UTC().Format("2006-01-02"), b.Reason)
		}
	}
	return 0
}
