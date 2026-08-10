package api

import (
	"bytes"
	"encoding/json"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"testing"

	"github.com/reddit-thread-intelligence/vector-db/internal/storage"
)

func newTestServer(t *testing.T) *Server {
	t.Helper()
	store := storage.NewMemoryStore(3)
	return NewServer(store, slog.Default())
}

func TestHealth(t *testing.T) {
	s := newTestServer(t)
	req := httptest.NewRequest(http.MethodGet, "/health", nil)
	rec := httptest.NewRecorder()
	s.Health(rec, req)

	if rec.Code != http.StatusOK {
		t.Fatalf("status %d", rec.Code)
	}
	var body map[string]string
	if err := json.NewDecoder(rec.Body).Decode(&body); err != nil {
		t.Fatal(err)
	}
	if body["status"] != "ok" {
		t.Fatalf("unexpected body: %v", body)
	}
}

func TestInsertAndGetVector(t *testing.T) {
	s := newTestServer(t)
	payload := map[string]any{
		"id":     "comment_123",
		"values": []float32{0.1, 0.2, 0.3},
		"metadata": map[string]string{
			"thread_id": "abc",
		},
	}
	body, _ := json.Marshal(payload)

	req := httptest.NewRequest(http.MethodPost, "/vectors", bytes.NewReader(body))
	rec := httptest.NewRecorder()
	s.InsertVector(rec, req)
	if rec.Code != http.StatusCreated {
		t.Fatalf("insert status %d body %s", rec.Code, rec.Body.String())
	}

	getReq := httptest.NewRequest(http.MethodGet, "/vectors/comment_123", nil)
	getReq.SetPathValue("id", "comment_123")
	getRec := httptest.NewRecorder()
	s.GetVector(getRec, getReq)
	if getRec.Code != http.StatusOK {
		t.Fatalf("get status %d", getRec.Code)
	}
}

func TestSearchTopK(t *testing.T) {
	s := newTestServer(t)
	vectors := []map[string]any{
		{"id": "a", "values": []float32{1, 0, 0}},
		{"id": "b", "values": []float32{0, 1, 0}},
	}
	for _, v := range vectors {
		body, _ := json.Marshal(v)
		req := httptest.NewRequest(http.MethodPost, "/vectors", bytes.NewReader(body))
		rec := httptest.NewRecorder()
		s.InsertVector(rec, req)
		if rec.Code != http.StatusCreated {
			t.Fatalf("insert failed: %s", rec.Body.String())
		}
	}

	searchBody, _ := json.Marshal(map[string]any{
		"vector": []float32{1, 0, 0},
		"top_k":  1,
	})
	req := httptest.NewRequest(http.MethodPost, "/search", bytes.NewReader(searchBody))
	rec := httptest.NewRecorder()
	s.Search(rec, req)
	if rec.Code != http.StatusOK {
		t.Fatalf("search status %d: %s", rec.Code, rec.Body.String())
	}

	var resp struct {
		Results []struct {
			ID    string  `json:"id"`
			Score float64 `json:"score"`
		} `json:"results"`
	}
	if err := json.NewDecoder(rec.Body).Decode(&resp); err != nil {
		t.Fatal(err)
	}
	if len(resp.Results) != 1 || resp.Results[0].ID != "a" {
		t.Fatalf("unexpected results: %+v", resp.Results)
	}
}

func TestBatchInsert(t *testing.T) {
	s := newTestServer(t)
	body, _ := json.Marshal(map[string]any{
		"vectors": []map[string]any{
			{"id": "x", "values": []float32{1, 0, 0}},
			{"id": "y", "values": []float32{0, 1, 0}},
		},
	})
	req := httptest.NewRequest(http.MethodPost, "/batch", bytes.NewReader(body))
	rec := httptest.NewRecorder()
	s.BatchInsert(rec, req)
	if rec.Code != http.StatusCreated {
		t.Fatalf("batch status %d: %s", rec.Code, rec.Body.String())
	}
}

func TestDeleteVector(t *testing.T) {
	s := newTestServer(t)
	body, _ := json.Marshal(map[string]any{"id": "del", "values": []float32{1, 0, 0}})
	req := httptest.NewRequest(http.MethodPost, "/vectors", bytes.NewReader(body))
	rec := httptest.NewRecorder()
	s.InsertVector(rec, req)

	delReq := httptest.NewRequest(http.MethodDelete, "/vectors/del", nil)
	delReq.SetPathValue("id", "del")
	delRec := httptest.NewRecorder()
	s.DeleteVector(delRec, delReq)
	if delRec.Code != http.StatusNoContent {
		t.Fatalf("delete status %d", delRec.Code)
	}
}
