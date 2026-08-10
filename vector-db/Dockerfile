# Build stage
FROM golang:1.24-alpine AS builder

WORKDIR /src
COPY go.mod ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -o /vector-db ./cmd/server

# Runtime stage
FROM alpine:3.21
RUN apk add --no-cache ca-certificates wget
WORKDIR /app
COPY --from=builder /vector-db /app/vector-db

ENV PORT=8081
ENV LOG_LEVEL=INFO
EXPOSE 8081

CMD ["/app/vector-db"]
