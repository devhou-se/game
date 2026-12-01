package online

import (
	"encoding/json"
	"errors"
	"net/http"
	"regexp"
)

// MaxDataBytes bounds one part's data.
const MaxDataBytes = 512 << 10

var (
	partNameRe = regexp.MustCompile(`^[a-z]{1,16}$`)
	widRe      = regexp.MustCompile(`^[A-Za-z0-9_-]{1,64}$`)
)

type stateResponse struct {
	User  User            `json:"user"`
	Parts map[string]Part `json:"parts"`
}

// handleGetState: GET /v1/state -> {user, parts: {<part>: {rev, ts, data}}}.
func (s *Server) handleGetState(w http.ResponseWriter, r *http.Request, sess Session, _ []byte) {
	parts, err := s.repo.State(r.Context(), sess.User.ID)
	if err != nil {
		s.log.Error("state: cannot load", "err", err.Error())
		writeError(w, http.StatusInternalServerError, "internal error")
		return
	}
	if parts == nil {
		parts = map[string]Part{}
	}
	writeJSON(w, http.StatusOK, stateResponse{User: sess.User, Parts: parts})
}

// handlePutPart: PUT /v1/state/{part} {wid, base, ts, data} -> 200 {rev} or
// 409 {rev, ts, data}.
func (s *Server) handlePutPart(w http.ResponseWriter, r *http.Request, sess Session, _ []byte) {
	part := r.PathValue("part")
	if !partNameRe.MatchString(part) {
		writeError(w, http.StatusBadRequest, "a part name is 1 to 16 lower-case letters")
		return
	}
	var body struct {
		WID  *string         `json:"wid"`
		Base *int64          `json:"base"`
		TS   *int64          `json:"ts"`
		Data json.RawMessage `json:"data"`
	}
	if !decodeBody(w, r, &body) {
		return
	}
	switch {
	case body.WID == nil || !widRe.MatchString(*body.WID):
		writeError(w, http.StatusBadRequest, "wid must be 1 to 64 base64url characters")
		return
	case body.Base == nil || *body.Base < 0:
		writeError(w, http.StatusBadRequest, "base must be a revision, 0 to create")
		return
	case body.TS == nil:
		writeError(w, http.StatusBadRequest, "ts must be an integer")
		return
	case body.Data == nil:
		writeError(w, http.StatusBadRequest, "data is required")
		return
	case len(body.Data) > MaxDataBytes:
		writeError(w, http.StatusRequestEntityTooLarge, "data is over 512 KB")
		return
	}
	res, err := s.repo.WritePart(r.Context(), Write{
		UserID: sess.User.ID, Part: part, WID: *body.WID, Base: *body.Base, TS: *body.TS, Data: body.Data,
	})
	switch {
	case errors.Is(err, ErrTooManyParts):
		writeError(w, http.StatusBadRequest, "at most 8 parts")
		return
	case errors.Is(err, ErrBadData):
		writeError(w, http.StatusBadRequest, "data cannot be stored")
		return
	case err != nil:
		s.log.Error("state: cannot write", "err", err.Error())
		writeError(w, http.StatusInternalServerError, "internal error")
		return
	}
	if res.Conflict {
		writeJSON(w, http.StatusConflict, res.Current)
		return
	}
	writeJSON(w, http.StatusOK, map[string]int64{"rev": res.Rev})
}
