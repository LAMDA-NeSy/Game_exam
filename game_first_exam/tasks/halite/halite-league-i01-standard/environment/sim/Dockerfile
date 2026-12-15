# check=skip=InvalidBaseImagePlatform
FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
COPY --from=ghcr.io/mll-lab-nu/efe:halite-files-0.7.0@sha256:cbd728e9e1af1be3ac2e295a87553cff52f9d426ce82bf48371acbaacad56b10 /requirements.txt /srv/requirements.txt
ENV PYTHONHASHSEED=0 SDL_VIDEODRIVER=dummy OPENBLAS_NUM_THREADS=1 PYTHONUNBUFFERED=1
RUN pip install --no-cache-dir -r /srv/requirements.txt
COPY --from=ghcr.io/mll-lab-nu/efe:halite-files-0.7.0@sha256:cbd728e9e1af1be3ac2e295a87553cff52f9d426ce82bf48371acbaacad56b10 /install_engine.py /srv/install_engine.py
RUN python /srv/install_engine.py /srv
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /server.py /srv/server.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /reducers.py /srv/reducers.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /config_schema.py /srv/config_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /contracts.py /srv/contracts.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /encoding.py /srv/encoding.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /recording.py /srv/recording.py
COPY --from=ghcr.io/mll-lab-nu/efe:halite-files-0.7.0@sha256:cbd728e9e1af1be3ac2e295a87553cff52f9d426ce82bf48371acbaacad56b10 /spectator.py /srv/spectator.py
COPY --from=ghcr.io/mll-lab-nu/efe:halite-files-0.7.0@sha256:cbd728e9e1af1be3ac2e295a87553cff52f9d426ce82bf48371acbaacad56b10 /adapter.py /srv/adapter.py
COPY --from=ghcr.io/mll-lab-nu/efe:halite-files-0.7.0@sha256:cbd728e9e1af1be3ac2e295a87553cff52f9d426ce82bf48371acbaacad56b10 /opponents.py /srv/opponents.py
COPY --from=ghcr.io/mll-lab-nu/efe:halite-files-0.7.0@sha256:cbd728e9e1af1be3ac2e295a87553cff52f9d426ce82bf48371acbaacad56b10 /metric_rules.py /srv/metric_rules.py
COPY --from=ghcr.io/mll-lab-nu/efe:halite-files-0.7.0@sha256:cbd728e9e1af1be3ac2e295a87553cff52f9d426ce82bf48371acbaacad56b10 /instance_schema.py /srv/instance_schema.py
COPY instance.json /srv/instance.json
WORKDIR /srv
CMD ["python3", "/srv/server.py"]
