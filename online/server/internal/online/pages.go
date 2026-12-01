package online

import (
	"errors"
	"net/http"
	"regexp"
	"strconv"
	"strings"
)

// The async social features (#561): who heard a blog post, the Devhouse
// guestbooks and the shrine ema walls, all on one table of entries per place
// (place_entries). Every field is an id, a date or a preset choice: nothing typed.

var (
	pagePost   = regexp.MustCompile(`^[A-Za-z0-9_-]{1,32}$`)
	pagePlace  = liveID // ^[A-Za-z0-9_.:-]{1,64}$
	pageChoice = regexp.MustCompile(`^[a-z0-9-]{0,24}$`)
	pageKinds  = map[string]bool{"guestbook": true, "ema": true}
)

// HeardLast is how many of the newest listeners `PUT /v1/heard` names.
const HeardLast = 3

// handleHeard: PUT /v1/heard/{post} -> {count, last}: records the caller once.
func (s *Server) handleHeard(w http.ResponseWriter, r *http.Request, sess Session, _ []byte) {
	post := r.PathValue("post")
	if !pagePost.MatchString(post) {
		writeError(w, http.StatusBadRequest, "bad post")
		return
	}
	n, last, err := s.repo.Store.Heard(r.Context(), post, sess.User.ID, HeardLast)
	if err != nil {
		s.log.Error("heard failed", "err", err.Error())
		writeError(w, http.StatusInternalServerError, "internal error")
		return
	}
	writeJSON(w, http.StatusOK, map[string]any{"count": n, "last": last})
}

// handleGetPage: GET /v1/pages/{kind}/{place}?before&limit&also -> {total, entries, signed}.
func (s *Server) handleGetPage(w http.ResponseWriter, r *http.Request, sess Session, _ []byte) {
	kind, place := r.PathValue("kind"), r.PathValue("place")
	if !pageKinds[kind] || !pagePlace.MatchString(place) {
		writeError(w, http.StatusBadRequest, "bad kind or place")
		return
	}
	q := r.URL.Query()
	query := EntryQuery{Kind: kind, Places: []string{place}, Limit: 12, Viewer: sess.User.ID, Day: s.repo.now()}
	if v := q.Get("limit"); v != "" {
		n, err := strconv.Atoi(v)
		if err != nil || n < 1 || n > 50 {
			writeError(w, http.StatusBadRequest, "limit is 1 to 50")
			return
		}
		query.Limit = n
	}
	if v := q.Get("before"); v != "" {
		n, err := strconv.ParseInt(v, 10, 64)
		if err != nil || n < 0 {
			writeError(w, http.StatusBadRequest, "bad before")
			return
		}
		query.Before = n
	}
	if v := q.Get("also"); v != "" {
		also := strings.Split(v, ",")
		if len(also) > 8 {
			writeError(w, http.StatusBadRequest, "at most 8 older places")
			return
		}
		for _, a := range also {
			if !pagePlace.MatchString(a) {
				writeError(w, http.StatusBadRequest, "bad place")
				return
			}
			query.Places = append(query.Places, a)
		}
	}
	page, err := s.repo.Store.Entries(r.Context(), query)
	if err != nil {
		s.log.Error("pages failed", "err", err.Error())
		writeError(w, http.StatusInternalServerError, "internal error")
		return
	}
	writeJSON(w, http.StatusOK, page)
}

// handlePutPage: PUT /v1/pages/{kind}/{place} {choice} -> {entry, total};
// one entry a user a place a UTC day (again: the choice changes), 429 past the cap.
func (s *Server) handlePutPage(w http.ResponseWriter, r *http.Request, sess Session, _ []byte) {
	kind, place := r.PathValue("kind"), r.PathValue("place")
	if !pageKinds[kind] || !pagePlace.MatchString(place) {
		writeError(w, http.StatusBadRequest, "bad kind or place")
		return
	}
	var body struct {
		Choice *string `json:"choice"`
	}
	if !decodeBody(w, r, &body) {
		return
	}
	if body.Choice == nil || !pageChoice.MatchString(*body.Choice) {
		writeError(w, http.StatusBadRequest, "choice is a preset id")
		return
	}
	e, total, err := s.repo.Store.Sign(r.Context(), kind, place, sess.User.ID, s.repo.now(), *body.Choice)
	if errors.Is(err, ErrTooManyEntries) {
		writeError(w, http.StatusTooManyRequests, "too many entries today")
		return
	}
	if err != nil {
		s.log.Error("sign failed", "err", err.Error())
		writeError(w, http.StatusInternalServerError, "internal error")
		return
	}
	writeJSON(w, http.StatusOK, map[string]any{"entry": e, "total": total})
}
