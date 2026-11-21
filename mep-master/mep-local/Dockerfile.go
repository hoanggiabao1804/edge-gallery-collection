ARG GO_IMAGE=golang:1.14.2
ARG ALPINE_IMAGE=alpine:3.20
FROM ${ALPINE_IMAGE} AS patched-source
ARG MODULE
RUN apk add --no-cache patch
WORKDIR /src
COPY ${MODULE}/ ./
COPY mep-local/patches/ /patches/
RUN if [ -f "/patches/${MODULE}.patch" ]; then patch --batch --fuzz=0 -p2 < "/patches/${MODULE}.patch"; fi

FROM ${GO_IMAGE} AS build
ARG MODULE
ENV GO111MODULE=on GOPROXY=https://proxy.golang.org,direct
WORKDIR /src
COPY ${MODULE}/go.mod ${MODULE}/go.sum ./
RUN --mount=type=cache,target=/go/pkg/mod go mod download
COPY --from=patched-source /src/ ./
RUN --mount=type=cache,target=/go/pkg/mod \
    --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 go build -o /out/app . && mkdir -p /src/conf /src/views

FROM ${ALPINE_IMAGE}
RUN apk add --no-cache python3 curl ca-certificates \
    && mkdir -p /usr/mep /opt/mep/conf \
    && chown 166:166 /usr/mep
COPY --from=build /out/app /opt/mep/app
COPY --from=build /src/conf/ /opt/mep/conf/
COPY --from=build /src/views/ /usr/mep/views/
COPY mep-local/entrypoint.py /opt/mep/entrypoint.py
WORKDIR /usr/mep
USER 166:166
ENTRYPOINT ["python3", "/opt/mep/entrypoint.py"]
