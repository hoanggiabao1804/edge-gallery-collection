ARG GO_IMAGE=golang:1.14.2
ARG RUNTIME_IMAGE=alpine:3.20
FROM ${RUNTIME_IMAGE} AS patched-source
RUN apk add --no-cache patch
WORKDIR /src
COPY go.mod go.sum ./
COPY main.go ./
COPY controllers/ controllers/
COPY models/ models/
COPY routers/ routers/
COPY util/ util/
COPY log/ log/
COPY conf/ conf/
COPY views/ views/
COPY apprulemgr-local/patches/apprulemgr.patch /tmp/apprulemgr.patch
RUN patch --batch --forward --fuzz=0 -p1 < /tmp/apprulemgr.patch
COPY apprulemgr-local/patches/apprulemgr-auth.patch /tmp/apprulemgr-auth.patch
RUN patch --batch --forward --fuzz=0 -p1 < /tmp/apprulemgr-auth.patch

FROM ${GO_IMAGE} AS build
ENV GO111MODULE=on GOPROXY=https://proxy.golang.org,direct
WORKDIR /src
COPY --from=patched-source /src/go.mod /src/go.sum ./
RUN --mount=type=cache,target=/go/pkg/mod go mod download
COPY --from=patched-source /src/ ./
RUN --mount=type=cache,target=/go/pkg/mod \
    --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 go build -o /out/apprulemgr .

FROM ${RUNTIME_IMAGE}
RUN apk add --no-cache python3 ca-certificates \
    && mkdir -p /usr/app/conf /usr/app/ssl /usr/app/log /opt/apprulemgr \
    && chown -R 166:166 /usr/app
COPY --from=build /out/apprulemgr /opt/apprulemgr/apprulemgr
COPY --from=build /src/conf/app.conf /opt/apprulemgr/app.conf
COPY --from=build /src/views/ /usr/app/views/
COPY apprulemgr-local/entrypoint.py /opt/apprulemgr/entrypoint.py
WORKDIR /usr/app
USER 166:166
EXPOSE 8096
ENTRYPOINT ["python3", "/opt/apprulemgr/entrypoint.py"]
