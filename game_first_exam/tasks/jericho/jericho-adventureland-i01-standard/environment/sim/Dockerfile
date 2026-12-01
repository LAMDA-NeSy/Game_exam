FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
ENV PYTHONUNBUFFERED=1
COPY --from=ghcr.io/mll-lab-nu/efe:jericho-files-0.3.1@sha256:fef6cb58123b40dced9bab4151574dda7ebdb104983520be7d69246d08d9da4d /requirements.txt /srv/requirements.txt
RUN apt-get update && apt-get install -y --no-install-recommends build-essential ca-certificates && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir --no-deps setuptools==84.2.1 \
    && pip install --no-cache-dir --no-build-isolation --no-deps -r /srv/requirements.txt \
    && pip check
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /server.py /srv/server.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /reducers.py /srv/reducers.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /config_schema.py /srv/config_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /contracts.py /srv/contracts.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /encoding.py /srv/encoding.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /recording.py /srv/recording.py
COPY --from=ghcr.io/mll-lab-nu/efe:jericho-files-0.3.1@sha256:fef6cb58123b40dced9bab4151574dda7ebdb104983520be7d69246d08d9da4d /adapter.py /srv/adapter.py
COPY --from=ghcr.io/mll-lab-nu/efe:jericho-files-0.3.1@sha256:fef6cb58123b40dced9bab4151574dda7ebdb104983520be7d69246d08d9da4d /instance_schema.py /srv/instance_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:jericho-files-0.3.1@sha256:fef6cb58123b40dced9bab4151574dda7ebdb104983520be7d69246d08d9da4d /live_server.py /srv/live_server.py
COPY instance.json /srv/instance.json
ADD --checksum=sha256:ca19b493a8190382a95b15c7645480ef467207ecaa0b446525f0328b89996777 https://raw.githubusercontent.com/BYU-PCCL/z-machine-games/bfd7544aa1f50549fc327bd4eb3bc8144bfd80ea/jericho-game-suite/adventureland.z5 /srv/adventureland.z5
WORKDIR /srv
CMD ["python3", "/srv/live_server.py"]
