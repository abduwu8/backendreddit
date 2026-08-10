package vector

import (
	"errors"
	"fmt"
	"strings"
)

// Vector is the core stored item: embedding values plus optional metadata.
type Vector struct {
	ID       string            `json:"id"`
	Values   []float32         `json:"values"`
	Metadata map[string]string `json:"metadata"`
}

var (
	ErrEmptyID       = errors.New("vector id is required")
	ErrEmptyVector   = errors.New("vector values must not be empty")
	ErrDimension     = errors.New("vector dimension mismatch")
	ErrInvalidTopK   = errors.New("top_k must be greater than zero")
	ErrNilMetadata   = errors.New("metadata must not be nil when provided")
)

// Normalize ensures metadata is non-nil for storage.
func (v Vector) Normalize() Vector {
	if v.Metadata == nil {
		v.Metadata = map[string]string{}
	}
	return v
}

// Validate checks ID and dimensions against expectedDim (0 = only non-empty check).
func (v Vector) Validate(expectedDim int) error {
	if strings.TrimSpace(v.ID) == "" {
		return ErrEmptyID
	}
	if len(v.Values) == 0 {
		return ErrEmptyVector
	}
	if expectedDim > 0 && len(v.Values) != expectedDim {
		return fmt.Errorf("%w: expected %d, got %d", ErrDimension, expectedDim, len(v.Values))
	}
	return nil
}

// Dimension returns the length of the embedding.
func (v Vector) Dimension() int {
	return len(v.Values)
}
