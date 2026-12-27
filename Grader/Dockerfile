# Local exercise runtime only; the worker supplies per-job isolation settings.
# Pin an audited image digest separately before production deployment.
FROM python:3.13-slim

LABEL org.opencontainers.image.title="999 HUB Python exercise runtime"

WORKDIR /tmp
USER 65534:65534
CMD ["python", "-I", "-B", "-"]
