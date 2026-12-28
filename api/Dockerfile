FROM python:3.15-slim-bookworm AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONUNBUFFERED=1
WORKDIR /service
RUN --mount=type=secret,id=trust,mode=0444 sed -i 's|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list.d/debian.sources && apt-get -o Acquire::https::CaInfo=$(if test -f /run/secrets/trust; then echo /run/secrets/trust; else echo /etc/ssl/certs/ca-certificates.crt; fi) update && apt-get -o Acquire::https::CaInfo=$(if test -f /run/secrets/trust; then echo /run/secrets/trust; else echo /etc/ssl/certs/ca-certificates.crt; fi) install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
# BuildKit mounts keep the trainer, dataset and optional corporate CA out of runtime layers.
RUN --mount=type=bind,target=/src \
    --mount=type=secret,id=trust,mode=0444 \
    --mount=type=tmpfs,target=/tmp \
    set -eu; \
    if test -f /run/secrets/trust; then export PIP_CERT=/run/secrets/trust SSL_CERT_FILE=/run/secrets/trust; fi; \
    pip install --no-cache-dir --require-hashes -r /src/requirements.txt; \
    pip install --no-cache-dir --target=/tmp/trainer --no-deps --require-hashes -r /src/trainer.txt; \
    cp -R /src/baymark .; \
    PYTHONPATH=/tmp/trainer python -m baymark.train --archive /tmp/data.zip; \
    chown -R 10001:10001 baymark models
USER 10001:10001
EXPOSE 8100
HEALTHCHECK --interval=10s --timeout=5s --retries=8 CMD ["python","-c","import urllib.request; urllib.request.urlopen('http://127.0.0.1:8100/api/health/ready')"]
CMD ["uvicorn","baymark.main:app","--host","0.0.0.0","--port","8100","--no-access-log","--no-proxy-headers","--limit-concurrency","40","--timeout-graceful-shutdown","20"]
