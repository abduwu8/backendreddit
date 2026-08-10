package index

import (
	"fmt"
	"sort"

	"github.com/reddit-thread-intelligence/vector-db/internal/storage"
	"github.com/reddit-thread-intelligence/vector-db/internal/vector"
)

// SearchResult is one match from a similarity search.
type SearchResult struct {
	ID       string            `json:"id"`
	Score    float64           `json:"score"`
	Metadata map[string]string `json:"metadata"`
}

// Index supports vector insert, delete, retrieval, and similarity search.
// BruteForceIndex performs exact linear scan (not ANN).
type Index interface {
	Insert(v vector.Vector) error
	Get(id string) (vector.Vector, bool)
	Delete(id string) error
	Search(queryVector []float32, topK int, filter map[string]string) ([]SearchResult, error)
}

// BruteForceIndex implements Index using a full scan over all stored vectors.
// TODO: Replace or complement with an ANN structure (e.g. HNSW) for large corpora.
type BruteForceIndex struct {
	store storage.Store
}

func NewBruteForceIndex(store storage.Store) *BruteForceIndex {
	return &BruteForceIndex{store: store}
}

func (idx *BruteForceIndex) Insert(v vector.Vector) error {
	return idx.store.Insert(v)
}

func (idx *BruteForceIndex) Get(id string) (vector.Vector, bool) {
	return idx.store.Get(id)
}

func (idx *BruteForceIndex) Delete(id string) error {
	if !idx.store.Delete(id) {
		return fmt.Errorf("vector not found: %s", id)
	}
	return nil
}

func (idx *BruteForceIndex) Search(
	queryVector []float32,
	topK int,
	filter map[string]string,
) ([]SearchResult, error) {
	if topK <= 0 {
		return nil, vector.ErrInvalidTopK
	}
	if len(queryVector) == 0 {
		return nil, vector.ErrEmptyVector
	}

	expected := idx.store.ExpectedDimension()
	if expected > 0 && len(queryVector) != expected {
		return nil, fmt.Errorf("%w: expected %d, got %d", vector.ErrDimension, expected, len(queryVector))
	}

	candidates := idx.store.All()
	results := make([]SearchResult, 0, len(candidates))

	for _, stored := range candidates {
		if !matchesFilter(stored.Metadata, filter) {
			continue
		}
		score, err := vector.CosineSimilarity(queryVector, stored.Values)
		if err != nil {
			continue
		}
		meta := stored.Metadata
		if meta == nil {
			meta = map[string]string{}
		}
		results = append(results, SearchResult{
			ID:       stored.ID,
			Score:    score,
			Metadata: meta,
		})
	}

	sort.Slice(results, func(i, j int) bool {
		return results[i].Score > results[j].Score
	})

	if topK > len(results) {
		topK = len(results)
	}
	return results[:topK], nil
}

func matchesFilter(metadata map[string]string, filter map[string]string) bool {
	if len(filter) == 0 {
		return true
	}
	if metadata == nil {
		return false
	}
	for key, value := range filter {
		if metadata[key] != value {
			return false
		}
	}
	return true
}
