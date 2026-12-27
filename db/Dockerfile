FROM postgres:17-alpine
# Use Alpine's privilege-drop utility in place of the bundled standalone Go binary.
RUN --mount=type=secret,id=trust,mode=0444 \
    set -eu; \
    if test -f /run/secrets/trust; then export SSL_CERT_FILE=/run/secrets/trust; fi; \
    apk upgrade --no-cache; apk add --no-cache su-exec; \
    grep -q 'exec gosu postgres' /usr/local/bin/docker-entrypoint.sh;     sed -i 's|exec gosu postgres|exec /sbin/su-exec postgres|' /usr/local/bin/docker-entrypoint.sh;     rm /usr/local/bin/gosu
