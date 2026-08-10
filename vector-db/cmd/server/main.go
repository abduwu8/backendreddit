package main

import (
	"fmt"
	"log/slog"
	"net/http"
	"os"
	"strconv"

	"github.com/reddit-thread-intelligence/vector-db/internal/api"
	"github.com/reddit-thread-intelligence/vector-db/internal/cluster"
	"github.com/reddit-thread-intelligence/vector-db/internal/storage"
)

func main() {
	cfg := loadConfig()
	logger := newLogger(cfg.LogLevel)

	store := storage.NewMemoryStore(cfg.VectorDimension)
	server := api.NewServer(store, logger)

	node := cluster.LocalNode("local-1", fmt.Sprintf("http://127.0.0.1:%s", cfg.Port))
	logger.Info("starting vector database node",
		"node_id", node.NodeID,
		"address", node.Address,
		"vector_dimension", cfg.VectorDimension,
		"mode", "single-node-brute-force",
	)

	mux := http.NewServeMux()
	api.RegisterRoutes(mux, server)

	addr := ":" + cfg.Port
	logger.Info("listening", "addr", addr)
	if err := http.ListenAndServe(addr, mux); err != nil {
		logger.Error("server stopped", "error", err)
		os.Exit(1)
	}
}

type config struct {
	Port            string
	VectorDimension int
	LogLevel        string
}

func loadConfig() config {
	port := getenv("PORT", "8081")
	logLevel := getenv("LOG_LEVEL", "INFO")

	dim := 0
	if raw := os.Getenv("VECTOR_DIMENSION"); raw != "" {
		parsed, err := strconv.Atoi(raw)
		if err != nil || parsed < 0 {
			fmt.Fprintln(os.Stderr, "VECTOR_DIMENSION must be a non-negative integer")
			os.Exit(1)
		}
		dim = parsed
	}

	return config{
		Port:            port,
		VectorDimension: dim,
		LogLevel:        logLevel,
	}
}

func getenv(key, fallback string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return fallback
}

func newLogger(level string) *slog.Logger {
	var slogLevel slog.Level
	switch level {
	case "DEBUG":
		slogLevel = slog.LevelDebug
	case "WARN":
		slogLevel = slog.LevelWarn
	case "ERROR":
		slogLevel = slog.LevelError
	default:
		slogLevel = slog.LevelInfo
	}
	return slog.New(slog.NewTextHandler(os.Stdout, &slog.HandlerOptions{Level: slogLevel}))
}
