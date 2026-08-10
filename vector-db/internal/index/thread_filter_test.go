package index

import (
	"testing"

	"github.com/reddit-thread-intelligence/vector-db/internal/storage"
	"github.com/reddit-thread-intelligence/vector-db/internal/vector"
)

func TestBruteForceIndex_SearchThreadFilter(t *testing.T) {
	store := storage.NewMemoryStore(3)
	idx := NewBruteForceIndex(store)

	vectors := []vector.Vector{
		{
			ID: "a", Values: []float32{1, 0, 0},
			Metadata: map[string]string{"thread_id": "thread_a"},
		},
		{
			ID: "b", Values: []float32{0.99, 0.01, 0},
			Metadata: map[string]string{"thread_id": "thread_b"},
		},
	}
	for _, v := range vectors {
		if err := idx.Insert(v); err != nil {
			t.Fatal(err)
		}
	}

	results, err := idx.Search(
		[]float32{1, 0, 0},
		5,
		map[string]string{"thread_id": "thread_a"},
	)
	if err != nil {
		t.Fatal(err)
	}
	if len(results) != 1 {
		t.Fatalf("expected 1 result, got %d", len(results))
	}
	if results[0].ID != "a" {
		t.Fatalf("expected thread_a vector, got %s", results[0].ID)
	}
}
