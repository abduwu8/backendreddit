package api

import (
	"encoding/json"
	"errors"
	"io"
	"net/http"
	"strings"

	"github.com/reddit-thread-intelligence/vector-db/internal/index"
	"github.com/reddit-thread-intelligence/vector-db/internal/vector"
)

// Server HTTP handlers — see server.go for Server struct and constructor.

type errorResponse struct {
	Error string `json:"error"`
}

type searchRequest struct {
	Vector []float32        `json:"vector"`
	TopK   int               `json:"top_k"`
	Filter map[string]string `json:"filter,omitempty"`
}

type searchResponse struct {
	Results []index.SearchResult `json:"results"`
}

type batchRequest struct {
	Vectors []vector.Vector `json:"vectors"`
}

type batchResponse struct {
	Inserted int `json:"inserted"`
}

func (s *Server) Health(w http.ResponseWriter, _ *http.Request) {
	writeJSON(w, http.StatusOK, map[string]string{"status": "ok"})
}

func (s *Server) InsertVector(w http.ResponseWriter, r *http.Request) {
	var v vector.Vector
	if err := decodeJSON(w, r, &v); err != nil {
		writeError(w, http.StatusBadRequest, err)
		return
	}
	if err := s.idx.Insert(v); err != nil {
		writeError(w, statusFromErr(err), err)
		return
	}
	writeJSON(w, http.StatusCreated, v.Normalize())
}

func (s *Server) GetVector(w http.ResponseWriter, r *http.Request) {
	id := strings.TrimSpace(r.PathValue("id"))
	if id == "" {
		writeError(w, http.StatusBadRequest, vector.ErrEmptyID)
		return
	}
	v, ok := s.idx.Get(id)
	if !ok {
		writeError(w, http.StatusNotFound, errors.New("vector not found"))
		return
	}
	writeJSON(w, http.StatusOK, v.Normalize())
}

func (s *Server) DeleteVector(w http.ResponseWriter, r *http.Request) {
	id := strings.TrimSpace(r.PathValue("id"))
	if id == "" {
		writeError(w, http.StatusBadRequest, vector.ErrEmptyID)
		return
	}
	if err := s.idx.Delete(id); err != nil {
		writeError(w, http.StatusNotFound, err)
		return
	}
	w.WriteHeader(http.StatusNoContent)
}

func (s *Server) Search(w http.ResponseWriter, r *http.Request) {
	var req searchRequest
	if err := decodeJSON(w, r, &req); err != nil {
		writeError(w, http.StatusBadRequest, err)
		return
	}
	results, err := s.idx.Search(req.Vector, req.TopK, req.Filter)
	if err != nil {
		writeError(w, statusFromErr(err), err)
		return
	}
	writeJSON(w, http.StatusOK, searchResponse{Results: results})
}

func (s *Server) BatchInsert(w http.ResponseWriter, r *http.Request) {
	var req batchRequest
	if err := decodeJSON(w, r, &req); err != nil {
		writeError(w, http.StatusBadRequest, err)
		return
	}
	if len(req.Vectors) == 0 {
		writeError(w, http.StatusBadRequest, errors.New("vectors must not be empty"))
		return
	}

	inserted := 0
	for _, v := range req.Vectors {
		if err := s.idx.Insert(v); err != nil {
			writeError(w, statusFromErr(err), err)
			return
		}
		inserted++
	}
	writeJSON(w, http.StatusCreated, batchResponse{Inserted: inserted})
}

const maxBodyBytes = 4 << 20 // 4 MiB

func decodeJSON(w http.ResponseWriter, r *http.Request, dst any) error {
	r.Body = http.MaxBytesReader(w, r.Body, maxBodyBytes)
	dec := json.NewDecoder(r.Body)
	dec.DisallowUnknownFields()
	if err := dec.Decode(dst); err != nil {
		return err
	}
	if err := dec.Decode(&struct{}{}); err != io.EOF {
		if err == nil {
			return errors.New("request body must contain a single JSON object")
		}
		return err
	}
	return nil
}

func writeJSON(w http.ResponseWriter, status int, payload any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(payload)
}

func writeError(w http.ResponseWriter, status int, err error) {
	writeJSON(w, status, errorResponse{Error: err.Error()})
}

func statusFromErr(err error) int {
	switch {
	case errors.Is(err, vector.ErrEmptyID),
		errors.Is(err, vector.ErrEmptyVector),
		errors.Is(err, vector.ErrDimension),
		errors.Is(err, vector.ErrInvalidTopK):
		return http.StatusBadRequest
	default:
		if strings.Contains(err.Error(), "not found") {
			return http.StatusNotFound
		}
		return http.StatusBadRequest
	}
}
