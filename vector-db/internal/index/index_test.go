package index

import (
	"testing"

	"github.com/reddit-thread-intelligence/vector-db/internal/storage"
	"github.com/reddit-thread-intelligence/vector-db/internal/vector"
)

func TestBruteForceIndex_Get(t *testing.T) {
	store := storage.NewMemoryStore(2)
	idx := NewBruteForceIndex(store)
	_ = idx.Insert(vector.Vector{ID: "g1", Values: []float32{1, 0}})
	got, ok := idx.Get("g1")
	if !ok || got.ID != "g1" {
		t.Fatal("expected get to succeed")
	}
}

func TestBruteForceIndex_SearchTopK(t *testing.T) {
	store := storage.NewMemoryStore(3)
	idx := NewBruteForceIndex(store)

	vectors := []vector.Vector{
		{ID: "a", Values: []float32{1, 0, 0}},
		{ID: "b", Values: []float32{0.9, 0.1, 0}},
		{ID: "c", Values: []float32{0, 1, 0}},
	}
	for _, v := range vectors {
		if err := idx.Insert(v); err != nil {
			t.Fatal(err)
		}
	}

	results, err := idx.Search([]float32{1, 0, 0}, 2, nil)
	if err != nil {
		t.Fatal(err)
	}
	if len(results) != 2 {
		t.Fatalf("expected 2 results, got %d", len(results))
	}
	if results[0].ID != "a" {
		t.Fatalf("expected top result a, got %s", results[0].ID)
	}
	if results[0].Score < results[1].Score {
		t.Fatal("expected descending scores")
	}
}

func TestBruteForceIndex_SearchDimensionValidation(t *testing.T) {
	store := storage.NewMemoryStore(3)
	idx := NewBruteForceIndex(store)
	_ = idx.Insert(vector.Vector{ID: "a", Values: []float32{1, 0, 0}})

	_, err := idx.Search([]float32{1, 0}, 1, nil)
	if err == nil {
		t.Fatal("expected dimension error")
	}
}

func TestBruteForceIndex_Delete(t *testing.T) {
	store := storage.NewMemoryStore(2)
	idx := NewBruteForceIndex(store)
	_ = idx.Insert(vector.Vector{ID: "x", Values: []float32{1, 0}})
	if err := idx.Delete("x"); err != nil {
		t.Fatal(err)
	}
	results, err := idx.Search([]float32{1, 0}, 1, nil)
	if err != nil {
		t.Fatal(err)
	}
	if len(results) != 0 {
		t.Fatal("expected empty search after delete")
	}
}
