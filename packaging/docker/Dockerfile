# The official anyhop container image — the opt-in container profile.
#
# Design (see docs/docker.md):
# * The container boundary is the trust boundary: ANYHOP_LISTEN=0.0.0.0 makes
#   channel/router proxy ports reachable on the container network; nothing is
#   reachable beyond it unless the operator publishes a port. The Web UI stays
#   loopback-only — manage via `docker exec <name> anyhop …`.
# * No sing-box is baked into this image (GPL option A): the pinned build is
#   fetched and checksum-verified on first start, into the state volume, so a
#   container recreate never re-downloads.
# * pip is not a runtime dependency. It installs the hash-checked requirements
#   and the wheel, then that same layer deletes pip, its dist-info, and
#   ensurepip. Vendored copies inside pip (msgpack, urllib3, certifi) are not
#   shipped, and `python -m pip` is not available in the running container.
# * PID 1 is `anyhop run` (the daemon loop, foreground, logs on stderr);
#   restart policies replace launchd/systemd. `docker stop` = clean SIGTERM,
#   and foreground ownership stops/reaps sing-box + tears down TUN in the
#   stop grace period.
# * The image USER is 1000 (the `anyhop` user) — proxy mode is non-root in the
#   image *metadata*, so `runAsNonRoot`-style admission checks can verify it.
#   Gateway mode is the explicit root override: user: "0" + ANYHOP_RUN_AS_ROOT=1
#   + ANYHOP_GATEWAY=1 (plus --cap-add NET_ADMIN --device /dev/net/tun).
#   A named state volume inherits the image's anyhop-owned /var/lib/anyhop; for a
#   bind-mounted state dir either chown it to uid 1000 or run the root
#   override, where the entrypoint repairs only wrong-owned entries.

# Runtime requirements are exported from uv.lock here rather than committed, so
# a dependency bump touches one file and cannot leave a stale copy behind.
FROM --platform=$BUILDPLATFORM ghcr.io/astral-sh/uv:0.13.7@sha256:96f40d3904aad8d0bd010539001d36c8e2188b981e1334471a90c4a1d93bb490 AS requirements
WORKDIR /src
COPY pyproject.toml uv.lock ./
RUN ["/uv", "export", "--frozen", "--no-dev", "--no-emit-project", "--format", "requirements-txt", "--output-file", "/requirements.txt"]

# Base images pinned by immutable digest — same discipline as the SHA-pinned
# CI Actions. The tag rides in the reference, not a trailing comment: with a
# digest-only `python@sha256:…` dependabot tracked the default `python` tag
# and offered the full (non-slim) image. Resolved 2026-08-26; the digest is
# the multi-arch manifest list.
FROM python:3.15-slim@sha256:08a4c22c92b79ec821a7ad49768480039ee5b7accac3955228e75366e30abc8e
ARG ANYHOP_WHEEL_SHA256
LABEL org.opencontainers.image.anyhop-wheel-sha256=$ANYHOP_WHEEL_SHA256
# Apply Debian security updates at build time. The pin above freezes the base
# layer, so without this the image ships whatever package versions the last
# official rebuild happened to bake in — and that rebuild is on nobody's
# schedule here. When trixie published fixes for gzip, pcre2, sqlite3 and perl,
# python:3.14-slim kept resolving to the same digest, so the pin could not move
# and the image scan sat red on 12 CRITICAL/HIGH findings no bump could clear.
# This is the one place the pin-everything discipline is deliberately relaxed:
# exact build reproducibility is traded for patched packages, and the Trivy job
# is what verifies the result.
RUN set -eu; \
    export DEBIAN_FRONTEND=noninteractive; \
    apt-get update; \
    apt-get upgrade -y --no-install-recommends; \
    rm -rf /var/lib/apt/lists/*; \
    useradd --uid 1000 --user-group --home-dir /var/lib/anyhop --create-home \
      --shell /usr/sbin/nologin anyhop; \
    mkdir -p /etc/anyhop
COPY --from=requirements /requirements.txt /tmp/requirements.txt
COPY dist/*.whl /tmp/
RUN set -eu; \
    wheel=$(find /tmp -maxdepth 1 -name 'anyhop-*.whl' -type f); \
    [ "$(printf '%s\n' $wheel | wc -l)" = 1 ]; \
    actual=$(sha256sum "$wheel" | awk '{print $1}'); \
    [ -z "$ANYHOP_WHEEL_SHA256" ] || [ "$actual" = "$ANYHOP_WHEEL_SHA256" ]; \
    pip install --no-cache-dir --require-hashes -r /tmp/requirements.txt; \
    pip install --no-cache-dir --no-deps "$wheel"; \
    pip check; \
    py=$(python -c 'import sys; print(f"{sys.version_info[0]}.{sys.version_info[1]}")'); \
    rm -rf \
      "/usr/local/lib/python${py}/site-packages/pip" \
      /usr/local/lib/python${py}/site-packages/pip-*.dist-info \
      /usr/local/bin/pip /usr/local/bin/pip3 /usr/local/bin/pip3.* \
      "/usr/local/lib/python${py}/ensurepip"; \
    python -c 'import importlib.util as u; assert u.find_spec("pip") is None'; \
    test ! -e "/usr/local/lib/python${py}/ensurepip"; \
    test ! -e /usr/local/bin/pip; \
    test ! -e /usr/local/bin/pip3; \
    if ls /usr/local/bin/pip3.* >/dev/null 2>&1; then exit 1; fi; \
    rm /tmp/*.whl /tmp/requirements.txt
COPY packaging/docker/entrypoint.sh /usr/local/bin/anyhop-entrypoint
RUN chmod 0755 /usr/local/bin/anyhop-entrypoint

# The container profile knobs (each opt-in in core; the image opts in):
#   ANYHOP_CONTAINER  — authoritative "in a container" signal (guardrails/hints)
#   ANYHOP_SERVICE    — CLI calls via `docker exec` never self-spawn a second
#                     daemon around PID 1
#   ANYHOP_HOME       — state volume mount point
#   ANYHOP_LISTEN     — proxy inbounds bind the container network, not loopback
#   ANYHOP_PORT_BASE  — deterministic ports (publishable ahead of time); declare
#                     ports in the bundle for full control
ENV ANYHOP_CONTAINER=1 \
    ANYHOP_SERVICE=1 \
    ANYHOP_HOME=/var/lib/anyhop \
    ANYHOP_LISTEN=0.0.0.0 \
    ANYHOP_PORT_BASE=20000

VOLUME /var/lib/anyhop

# Numeric so runAsNonRoot admission checks can prove the non-root contract
# (a named user would be rejected as unverifiable). uid 1000 = the anyhop user.
USER 1000:1000

# Generous start period: the first ever start downloads sing-box into the volume.
HEALTHCHECK --interval=30s --timeout=10s --start-period=90s --retries=3 \
    CMD ["anyhop", "health"]

ENTRYPOINT ["anyhop-entrypoint"]
CMD ["anyhop", "run"]
