package api

import "net/http"

// RegisterRoutes mounts vector database HTTP endpoints on mux.
func RegisterRoutes(mux *http.ServeMux, s *Server) {
	mux.HandleFunc("GET /health", s.Health)
	mux.HandleFunc("POST /vectors", s.InsertVector)
	mux.HandleFunc("GET /vectors/{id}", s.GetVector)
	mux.HandleFunc("DELETE /vectors/{id}", s.DeleteVector)
	mux.HandleFunc("POST /search", s.Search)
	mux.HandleFunc("POST /batch", s.BatchInsert)
}
