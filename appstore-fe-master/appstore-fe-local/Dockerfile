# syntax=docker/dockerfile:1.4
ARG NODE_IMAGE=node:14-bullseye
ARG NGINX_IMAGE=nginx:1.27-alpine
FROM ${NODE_IMAGE} AS build
WORKDIR /build
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm install --legacy-peer-deps --no-audit --no-fund
COPY . .
RUN patch -p1 --forward -i appstore-fe-local/patches/local-integration.patch && ./node_modules/.bin/vue-cli-service build
FROM ${NGINX_IMAGE}
COPY --from=build /build/dist/ /usr/share/nginx/html/
COPY appstore-fe-local/local-login.html /usr/share/nginx/html/local-login.html
COPY appstore-fe-local/nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=4s --retries=10 CMD wget -q -O /dev/null http://127.0.0.1:8080/healthz || exit 1
