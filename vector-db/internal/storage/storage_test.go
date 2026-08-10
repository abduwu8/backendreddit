package storage

import (
	"strconv"
	"sync"
	"testing"

	"github.com/reddit-thread-intelligence/vector-db/internal/vector"
)

func TestMemoryStore_InsertGetDelete(t *testing.T) {
	store := NewMemoryStore(0)
	v := vector.Vector{
		ID:     "v1",
		Values: []float32{1, 0, 0},
		Metadata: map[string]string{"thread_id": "t1"},
	}
	if err := store.Insert(v); err != nil {
		t.Fatal(err)
	}
	got, ok := store.Get("v1")
	if !ok || got.ID != "v1" {
		t.Fatal("expected vector v1")
	}
	if !store.Delete("v1") {
		t.Fatal("expected delete true")
	}
	if _, ok := store.Get("v1"); ok {
		t.Fatal("expected vector gone")
	}
}

func TestMemoryStore_DimensionValidation(t *testing.T) {
	store := NewMemoryStore(3)
	if err := store.Insert(vector.Vector{ID: "a", Values: []float32{1, 2}}); err == nil {
		t.Fatal("expected dimension error")
	}
	if err := store.Insert(vector.Vector{ID: "a", Values: []float32{1, 2, 3}}); err != nil {
		t.Fatal(err)
	}
	if err := store.Insert(vector.Vector{ID: "b", Values: []float32{1, 2}}); err == nil {
		t.Fatal("expected mismatch after first insert set dimension")
	}
}

func TestMemoryStore_ConcurrentAccess(t *testing.T) {
	store := NewMemoryStore(4)
	var wg sync.WaitGroup
	for i := 0; i < 50; i++ {
		wg.Add(1)
		go func(n int) {
			defer wg.Done()
			id := "v-" + strconv.Itoa(n)
			_ = store.Insert(vector.Vector{
				ID:     id,
				Values: []float32{1, 0, 0, 0},
			})
			_, _ = store.Get(id)
		}(i)
	}
	wg.Wait()
	if store.Len() == 0 {
		t.Fatal("expected vectors inserted")
	}
}