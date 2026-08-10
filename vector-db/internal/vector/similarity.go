package vector

import (
	"errors"
	"math"
)

var (
	ErrZeroVector     = errors.New("zero vector: cosine similarity undefined")
	ErrDifferentDims  = errors.New("vectors must have the same dimension")
	ErrEmptyQuery     = errors.New("query vector must not be empty")
)

// CosineSimilarity returns the cosine similarity of a and b in [-1, 1].
// Returns an error for empty vectors, dimension mismatch, or zero-norm vectors.
func CosineSimilarity(a, b []float32) (float64, error) {
	if len(a) == 0 || len(b) == 0 {
		return 0, ErrEmptyQuery
	}
	if len(a) != len(b) {
		return 0, ErrDifferentDims
	}

	var dot, normA, normB float64
	for i := range a {
		av := float64(a[i])
		bv := float64(b[i])
		dot += av * bv
		normA += av * av
		normB += bv * bv
	}

	if normA == 0 || normB == 0 {
		return 0, ErrZeroVector
	}

	return dot / (math.Sqrt(normA) * math.Sqrt(normB)), nil
}
