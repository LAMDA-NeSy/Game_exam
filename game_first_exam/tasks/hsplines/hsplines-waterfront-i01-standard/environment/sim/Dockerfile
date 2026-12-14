FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
ENV PYTHONUNBUFFERED=1
COPY --from=ghcr.io/mll-lab-nu/efe:hsplines-files-1.1.1@sha256:56a6a4fe319609fa555569541cfea30f7ccf4dd4f0eafc9c2703b1ce481e8a08 /requirements.txt /srv/requirements.txt
RUN pip install --no-cache-dir --no-deps -r /srv/requirements.txt
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /server.py /srv/server.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /reducers.py /srv/reducers.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /config_schema.py /srv/config_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /contracts.py /srv/contracts.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /encoding.py /srv/encoding.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /recording.py /srv/recording.py
COPY --from=ghcr.io/mll-lab-nu/efe:hsplines-files-1.1.1@sha256:56a6a4fe319609fa555569541cfea30f7ccf4dd4f0eafc9c2703b1ce481e8a08 /adapter.py /srv/adapter.py
COPY --from=ghcr.io/mll-lab-nu/efe:hsplines-files-1.1.1@sha256:56a6a4fe319609fa555569541cfea30f7ccf4dd4f0eafc9c2703b1ce481e8a08 /instance_schema.py /srv/instance_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:hsplines-files-1.1.1@sha256:56a6a4fe319609fa555569541cfea30f7ccf4dd4f0eafc9c2703b1ce481e8a08 /build_engine.py /srv/build_engine.py
COPY --from=ghcr.io/mll-lab-nu/efe:hsplines-files-1.1.1@sha256:56a6a4fe319609fa555569541cfea30f7ccf4dd4f0eafc9c2703b1ce481e8a08 /bridge.ts /srv/bridge.ts
RUN python3 /srv/build_engine.py /opt/hsplines
COPY --from=ghcr.io/mll-lab-nu/efe:hsplines-files-1.1.1@sha256:56a6a4fe319609fa555569541cfea30f7ccf4dd4f0eafc9c2703b1ce481e8a08 /demo_fonts.py /srv/demo_fonts.py
RUN python3 /srv/demo_fonts.py
COPY --from=ghcr.io/mll-lab-nu/efe:hsplines-files-1.1.1@sha256:56a6a4fe319609fa555569541cfea30f7ccf4dd4f0eafc9c2703b1ce481e8a08 /demo.py /srv/demo.py
COPY --from=ghcr.io/mll-lab-nu/efe:hsplines-files-1.1.1@sha256:56a6a4fe319609fa555569541cfea30f7ccf4dd4f0eafc9c2703b1ce481e8a08 /demo_view.py /srv/demo_view.py
COPY instance.json /srv/instance.json
WORKDIR /srv
CMD ["python3", "/srv/server.py"]
