package api

import (
	"log/slog"

	"github.com/reddit-thread-intelligence/vector-db/internal/index"
	"github.com/reddit-thread-intelligence/vector-db/internal/storage"
)

// Server exposes HTTP handlers for the vector database.
type Server struct {
	idx    index.Index
	logger *slog.Logger
}

func NewServer(store storage.Store, logger *slog.Logger) *Server {
	return &Server{
		idx:    index.NewBruteForceIndex(store),
		logger: logger,
	}
}

// Index returns the underlying index (useful in tests).
func (s *Server) Index() index.Index {
	return s.idx
}
