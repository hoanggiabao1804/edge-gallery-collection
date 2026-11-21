ARG NODE_IMAGE=node:14-bullseye
ARG NGINX_IMAGE=nginx:1.27-alpine
FROM ${NODE_IMAGE} AS build
WORKDIR /app
COPY . .
RUN patch -p1 -i mepm-fe-local/patches/local-build.patch \
    && npm install --legacy-peer-deps --no-audit --no-fund \
    && ./node_modules/.bin/vue-cli-service build

FROM ${NGINX_IMAGE}
COPY --from=build /app/dist/ /usr/share/nginx/html/
COPY mepm-fe-local/nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 8200
HEALTHCHECK --interval=10s --timeout=4s --retries=10 \
  CMD wget -q -O /dev/null http://127.0.0.1:8200/healthz || exit 1
