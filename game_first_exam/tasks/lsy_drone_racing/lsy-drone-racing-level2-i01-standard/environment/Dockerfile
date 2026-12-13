FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
ENV JAX_PLATFORMS=cpu JAX_COMPILATION_CACHE_DIR=/tmp/jaxcache OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY --from=ghcr.io/mll-lab-nu/efe:lsy-drone-racing-files-1.0.1@sha256:26a482f207784c3f6ab0dccd879bf27529993c18875e6abfc23bdefe2450c4a7 /controller-requirements.txt /app/controller-requirements.txt
RUN --mount=type=cache,id=lsy-cp312,target=/wheels \
    (pip install --no-index --no-compile --find-links=/wheels --require-hashes --no-deps -r /app/controller-requirements.txt || \
     pip install --no-compile --only-binary=:all: --require-hashes --no-deps -r /app/controller-requirements.txt) && pip check
RUN --mount=type=cache,id=lsy-codex,target=/cli python -c "import urllib.request as u,hashlib,pathlib,tarfile; p=pathlib.Path('/cli/codex.tgz'); p.exists() or u.urlretrieve('https://registry.npmjs.org/@openai/codex/-/codex-0.167.1-linux-x64.tgz',p); assert hashlib.file_digest(p.open('rb'),'sha256').hexdigest()=='944cbabe58a2c599a30141bc0220c31963205c33e69b43b414dd5da6adaf957f'; tarfile.open(p).extractall('/opt',filter='data')"
ENV PATH=/opt/package/vendor/x86_64-unknown-linux-musl/bin:/opt/package/vendor/x86_64-unknown-linux-musl/codex-path:$PATH
COPY --from=ghcr.io/mll-lab-nu/efe:lsy-drone-racing-files-1.0.1@sha256:26a482f207784c3f6ab0dccd879bf27529993c18875e6abfc23bdefe2450c4a7 /public/ /usr/local/lib/python3.12/site-packages/
COPY --from=ghcr.io/mll-lab-nu/efe:lsy-drone-racing-files-1.0.1@sha256:26a482f207784c3f6ab0dccd879bf27529993c18875e6abfc23bdefe2450c4a7 /game_client.py /app/game_client.py
COPY --from=ghcr.io/mll-lab-nu/efe:connection-files-0.1.0@sha256:6d1002dea6ca507b4148d3196e233838e645b33bcfa9a27ae4a43027ae519999 /service_connection.py /app/service_connection.py
ENV PYTHONPATH=/app
RUN mkdir -p /app/output/submission
WORKDIR /app
