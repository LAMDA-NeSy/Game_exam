FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
ENV JAX_PLATFORMS=cpu JAX_COMPILATION_CACHE_DIR=/tmp/jaxcache OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY --from=ghcr.io/mll-lab-nu/efe:lsy-drone-racing-files-1.0.0@sha256:896b979e5ae2474ecce42fdc6926d688be29c240063ad693652704c24d713cfd /requirements.txt /requirements.txt
RUN --mount=type=cache,id=lsy-cp312,target=/wheels \
    (pip install --no-index --no-compile --find-links=/wheels --require-hashes --no-deps -r /requirements.txt || \
     pip install --no-compile --only-binary=:all: --require-hashes --no-deps -r /requirements.txt) && pip check
COPY --from=ghcr.io/mll-lab-nu/efe:lsy-drone-racing-files-1.0.0@sha256:896b979e5ae2474ecce42fdc6926d688be29c240063ad693652704c24d713cfd /native/ /srv/native/
COPY --from=ghcr.io/mll-lab-nu/efe:lsy-drone-racing-files-1.0.0@sha256:896b979e5ae2474ecce42fdc6926d688be29c240063ad693652704c24d713cfd /adapter.py /practice.py /level0.toml /srv/
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /contracts.py /srv/contracts.py
COPY instance.json /srv/instance.json
RUN mkdir -p /data
WORKDIR /srv
