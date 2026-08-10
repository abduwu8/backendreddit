package vector

import "testing"

func TestCosineSimilarity_Identical(t *testing.T) {
	a := []float32{1, 0, 0}
	score, err := CosineSimilarity(a, a)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if score < 0.9999 {
		t.Fatalf("expected ~1.0, got %f", score)
	}
}

func TestCosineSimilarity_Orthogonal(t *testing.T) {
	a := []float32{1, 0}
	b := []float32{0, 1}
	score, err := CosineSimilarity(a, b)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if score > 1e-6 || score < -1e-6 {
		t.Fatalf("expected 0, got %f", score)
	}
}

func TestCosineSimilarity_DifferentDimensions(t *testing.T) {
	_, err := CosineSimilarity([]float32{1}, []float32{1, 2})
	if err != ErrDifferentDims {
		t.Fatalf("expected ErrDifferentDims, got %v", err)
	}
}

func TestCosineSimilarity_Empty(t *testing.T) {
	_, err := CosineSimilarity([]float32{}, []float32{1})
	if err != ErrEmptyQuery {
		t.Fatalf("expected ErrEmptyQuery, got %v", err)
	}
}

func TestCosineSimilarity_ZeroVector(t *testing.T) {
	_, err := CosineSimilarity([]float32{0, 0}, []float32{1, 1})
	if err != ErrZeroVector {
		t.Fatalf("expected ErrZeroVector, got %v", err)
	}
}

func TestVectorValidate(t *testing.T) {
	v := Vector{ID: "a", Values: []float32{1, 2, 3}}
	if err := v.Validate(3); err != nil {
		t.Fatal(err)
	}
	if err := v.Validate(2); err == nil {
		t.Fatal("expected dimension error")
	}
	if err := (Vector{ID: "", Values: []float32{1}}).Validate(0); err != ErrEmptyID {
		t.Fatalf("expected ErrEmptyID, got %v", err)
	}
}
