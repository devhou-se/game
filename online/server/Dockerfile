# The devhouse online backend (#559): registry.baileys.dev/devhouse-online.
# Built for linux/amd64 and linux/arm64 by .github/workflows/deploy-online.yml.
FROM --platform=$BUILDPLATFORM golang:1.27.4 AS build
ARG TARGETOS
ARG TARGETARCH
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH go build -trimpath -ldflags="-s -w" -o /out/devhouse-online ./cmd/devhouse-online

FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /out/devhouse-online /devhouse-online
EXPOSE 8080
USER nonroot:nonroot
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 CMD ["/devhouse-online", "healthcheck"]
ENTRYPOINT ["/devhouse-online"]
