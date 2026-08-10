package storage

import (
	"fmt"
	"sync"

	"github.com/reddit-thread-intelligence/vector-db/internal/vector"
)

// Store persists vectors. Implementations may be in-memory or durable storage.
type Store interface {
	Insert(v vector.Vector) error
	Get(id string) (vector.Vector, bool)
	Delete(id string) bool
	All() []vector.Vector
	Len() int
	ExpectedDimension() int
}

// MemoryStore is a thread-safe in-memory vector store (single-node).
type MemoryStore struct {
	mu          sync.RWMutex
	vectors     map[string]vector.Vector
	expectedDim int
}

// NewMemoryStore creates an empty in-memory store.
// expectedDim of 0 means dimension is inferred from the first insert and then enforced.
func NewMemoryStore(expectedDim int) *MemoryStore {
	return &MemoryStore{
		vectors:     make(map[string]vector.Vector),
		expectedDim: expectedDim,
	}
}

func (s *MemoryStore) ExpectedDimension() int {
	s.mu.RLock()
	defer s.mu.RUnlock()
	return s.expectedDim
}

func (s *MemoryStore) Insert(v vector.Vector) error {
	v = v.Normalize()
	if err := v.Validate(s.expectedDim); err != nil {
		return err
	}

	s.mu.Lock()
	defer s.mu.Unlock()

	if s.expectedDim == 0 {
		s.expectedDim = len(v.Values)
	} else if len(v.Values) != s.expectedDim {
		return fmt.Errorf("%w: expected %d, got %d", vector.ErrDimension, s.expectedDim, len(v.Values))
	}

	s.vectors[v.ID] = v
	return nil
}

func (s *MemoryStore) Get(id string) (vector.Vector, bool) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	v, ok := s.vectors[id]
	return v, ok
}

func (s *MemoryStore) Delete(id string) bool {
	s.mu.Lock()
	defer s.mu.Unlock()
	if _, ok := s.vectors[id]; !ok {
		return false
	}
	delete(s.vectors, id)
	return true
}

func (s *MemoryStore) All() []vector.Vector {
	s.mu.RLock()
	defer s.mu.RUnlock()
	out := make([]vector.Vector, 0, len(s.vectors))
	for _, v := range s.vectors {
		out = append(out, v)
	}
	return out
}

func (s *MemoryStore) Len() int {
	s.mu.RLock()
	defer s.mu.RUnlock()
	return len(s.vectors)
}
