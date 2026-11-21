ARG GO_IMAGE=golang:1.14.2
ARG ALPINE_IMAGE=alpine:3.20
FROM ${ALPINE_IMAGE} AS patched-source
ARG MODULE
RUN apk add --no-cache patch
WORKDIR /src
COPY ${MODULE}/ ./
COPY applcm-local/patches/ /patches/
RUN if [ -f "/patches/${MODULE}.patch" ]; then patch --batch --fuzz=0 -p1 < "/patches/${MODULE}.patch"; fi
RUN if [ -f "/patches/${MODULE}-auth.patch" ]; then patch --batch --fuzz=0 -p1 < "/patches/${MODULE}-auth.patch"; fi
RUN if [ -f "/patches/${MODULE}-host-list.patch" ]; then patch --batch --fuzz=0 -p1 < "/patches/${MODULE}-host-list.patch"; fi
RUN if [ -f "/patches/${MODULE}-remove-config.patch" ]; then patch --batch --fuzz=0 -p1 < "/patches/${MODULE}-remove-config.patch"; fi

FROM ${GO_IMAGE} AS build
ENV GO111MODULE=on GOPROXY=https://proxy.golang.org,direct
WORKDIR /src
COPY --from=patched-source /src/go.mod /src/go.sum ./
RUN --mount=type=cache,target=/go/pkg/mod go mod download
COPY --from=patched-source /src/ ./
RUN --mount=type=cache,target=/go/pkg/mod \
    --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 go build -o /out/app . && mkdir -p /src/views

FROM ${ALPINE_IMAGE}
RUN apk add --no-cache python3 ca-certificates \
    && mkdir -p /usr/app/conf /usr/app/log /usr/app/ssl /usr/app/artifacts/config /usr/app/artifacts/packages /opt/applcm/conf \
    && chown -R 166:166 /usr/app
COPY --from=build /out/app /opt/applcm/app
COPY --from=build /src/conf/ /opt/applcm/conf/
COPY --from=build /src/views/ /usr/app/views/
COPY applcm-local/entrypoint.py /opt/applcm/entrypoint.py
WORKDIR /usr/app
USER 166:166
ENTRYPOINT ["python3", "/opt/applcm/entrypoint.py"]
