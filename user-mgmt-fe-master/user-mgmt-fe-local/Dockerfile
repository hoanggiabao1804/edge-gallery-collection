ARG NODE_IMAGE=node:14-bullseye
ARG NGINX_IMAGE=nginx:1.27-alpine
FROM ${NODE_IMAGE} AS build
WORKDIR /app
COPY package.json ./
RUN npm install --legacy-peer-deps --no-audit --no-fund
COPY . .
# Invoke Vue CLI directly: upstream "npm run build" runs lint --fix.
RUN ./node_modules/.bin/vue-cli-service build

FROM ${NGINX_IMAGE}
COPY --from=build /app/dist/ /usr/share/nginx/html/
COPY user-mgmt-fe-local/nginx.conf /etc/nginx/conf.d/default.conf
COPY user-mgmt-fe-local/proxy.conf /etc/nginx/proxy_local.conf
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=4s --retries=10 \
  CMD wget -q -O /dev/null http://127.0.0.1:8080/healthz || exit 1
