# syntax=docker/dockerfile:1.7
#
# Commit image for chat-miner (pure Python + Atheris), on the org base. The dependency closure is baked in as a
# wheelhouse and a venv under /opt/toolchains/python, so mayhem/build.sh and mayhem/test.sh run offline.
#
#   DOCKER_BUILDKIT=1 docker build -f mayhem/Dockerfile --build-arg COMMIT=$(git rev-parse HEAD) -t mytag .
FROM ghcr.io/savantenvs/base:20261023

ARG COMMIT
ARG REPO_URL
ARG SOURCE_DATE_EPOCH
ARG SANITIZER_FLAGS
ARG COVERAGE_FLAGS=
ARG MAYHEM_JOBS=

# Python deps: pinned wheels (mayhem/requirements.txt) downloaded once into a wheelhouse, installed into a venv from
# it with no index. The venv's interpreter is a COPY (--copies) so it is the project's own binary, not /usr/bin's.
USER root
COPY mayhem/requirements.txt /tmp/requirements.txt
RUN [ -n "$SOURCE_DATE_EPOCH" ] && repro-sources-list.sh || true ; \
    apt-get update && apt-get install -yq --no-install-recommends python3-venv \
 && rm -rf /var/lib/apt/lists/* \
 && mkdir -p /opt/toolchains/python \
 && python3 -m venv --copies /opt/toolchains/python/venv \
 && /opt/toolchains/python/venv/bin/pip wheel -q -r /tmp/requirements.txt -w /opt/toolchains/python/wheelhouse \
 && /opt/toolchains/python/venv/bin/pip install -q --no-index --find-links /opt/toolchains/python/wheelhouse \
      -r /tmp/requirements.txt \
 && rm /tmp/requirements.txt && chmod -R a+rX /opt/toolchains/python

USER mayhem
WORKDIR /mayhem
COPY --chown=2000:2000 . /mayhem

RUN if [ -x /opt/mayhem/ccache/prefill ]; then /opt/mayhem/ccache/prefill bash mayhem/build.sh; \
    else bash mayhem/build.sh; fi

RUN if [ -f mayhem/test.sh ]; then bash mayhem/test.sh; else echo "no mayhem/test.sh — repo ships no functional tests"; fi

LABEL org.opencontainers.image.source="${REPO_URL}" \
      org.opencontainers.image.revision="${COMMIT}" \
      rlenv.tier="commit" \
      rlenv.source_date_epoch="${SOURCE_DATE_EPOCH}" \
      rlenv.user="mayhem"

USER mayhem
WORKDIR /mayhem
