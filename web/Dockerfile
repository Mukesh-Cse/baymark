FROM node:26-bookworm-slim AS build
RUN --mount=type=bind,target=/src \
    --mount=type=secret,id=trust,mode=0444 \
    --mount=type=tmpfs,target=/tmp \
    set -eu; \
    if test -f /run/secrets/trust; then export NODE_EXTRA_CA_CERTS=/run/secrets/trust; fi; \
    cp -R /src/. /tmp; cd /tmp; npm ci --no-fund --no-audit --cache=/tmp/cache; npm run build; cp -R dist /dist
FROM alpine:3.25
RUN --mount=type=secret,id=trust,mode=0444 \
    set -eu; \
    if test -f /run/secrets/trust; then export SSL_CERT_FILE=/run/secrets/trust; fi; \
    apk upgrade --no-cache; apk add --no-cache nginx; mkdir -p /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf
COPY --from=build /dist/ /usr/share/nginx/html/
RUN chmod 644 /etc/nginx/nginx.conf && chmod -R a+rX /usr/share/nginx/html
USER nginx
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=5s --retries=8 CMD ["wget","-Y","off","-q","--spider","http://127.0.0.1:8080/healthz"]
CMD ["nginx","-g","daemon off;"]
