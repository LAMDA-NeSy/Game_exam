FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
ENV PYTHONUNBUFFERED=1 MPLBACKEND=Agg PYTHONPATH=/srv/native
COPY --from=ghcr.io/mll-lab-nu/efe:gamebench-files-0.5.0@sha256:c5f3955353d85d340b6b8bab23c62f840d89c6c7c04370b6cf2cc8043099884a /gamebench/requirements.txt /srv/requirements.txt
RUN pip install --no-cache-dir --only-binary=:all: --no-deps -r /srv/requirements.txt && pip check
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /server.py /contracts.py /config_schema.py /reducers.py /encoding.py /recording.py /srv/
COPY --from=ghcr.io/mll-lab-nu/efe:gamebench-files-0.5.0@sha256:c5f3955353d85d340b6b8bab23c62f840d89c6c7c04370b6cf2cc8043099884a /gamebench/match_adapter.py /gamebench/match_server.py /gamebench/match_schema.py /gamebench/search.py /santorini/adapter.py /santorini/instance_schema.py /santorini/santorini_search.py /srv/
COPY --from=ghcr.io/mll-lab-nu/efe:gamebench-files-0.5.0@sha256:c5f3955353d85d340b6b8bab23c62f840d89c6c7c04370b6cf2cc8043099884a /gamebench/native/ /srv/native/
COPY instance.json /srv/instance.json
WORKDIR /srv
CMD ["python3", "/srv/match_server.py"]
