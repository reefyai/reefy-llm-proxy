FROM python:3.12.16-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /opt/reefy-llm-proxy

# The pinned base predates the Trixie OpenSSL security update.
RUN apt-get update \
    && apt-get upgrade -y \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN python -m pip install --upgrade pip==26.3.1 \
    && python -m pip install -r requirements.txt \
    && python -m pip check \
    && python -m pip uninstall --yes pip

COPY tests/verify_container_runtime.py /tmp/verify_container_runtime.py
RUN python /tmp/verify_container_runtime.py && rm /tmp/verify_container_runtime.py

COPY src/reefy_llm_proxy/ ./reefy_llm_proxy/

ENV PYTHONPATH=/opt/reefy-llm-proxy
ENV DATA_DIR=/data
EXPOSE 9080

# Use a non-root user for the runtime, but DATA_DIR is host-mounted
# and the host owner is set by the reconciler (uid 0). For now we
# run as root to avoid permission issues on the credentials.json
# write path. Tighten in a follow-up if needed.

CMD ["python", "-m", "reefy_llm_proxy.main"]
