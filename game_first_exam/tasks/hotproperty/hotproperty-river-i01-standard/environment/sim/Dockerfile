# check=skip=InvalidBaseImagePlatform
FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
COPY --from=ghcr.io/mll-lab-nu/efe:hotproperty-files-0.2.0@sha256:cd84c043feb204d34c2fe72149d37cb71b9fee61f507385dd9ac7c8b6fd4a92d /requirements.txt /srv/requirements.txt
RUN pip install --timeout 90 --no-cache-dir -r /srv/requirements.txt
RUN apt-get update && apt-get install -y --no-install-recommends nodejs && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/mll-lab-nu/efe:hotproperty-files-0.2.0@sha256:cd84c043feb204d34c2fe72149d37cb71b9fee61f507385dd9ac7c8b6fd4a92d /runtime_files.py /srv/runtime_files.py
RUN python /srv/runtime_files.py /opt/hotproperty
COPY --from=ghcr.io/mll-lab-nu/efe:hotproperty-files-0.2.0@sha256:cd84c043feb204d34c2fe72149d37cb71b9fee61f507385dd9ac7c8b6fd4a92d /adapter.py /srv/adapter.py
COPY --from=ghcr.io/mll-lab-nu/efe:hotproperty-files-0.2.0@sha256:cd84c043feb204d34c2fe72149d37cb71b9fee61f507385dd9ac7c8b6fd4a92d /instance_schema.py /srv/instance_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:hotproperty-files-0.2.0@sha256:cd84c043feb204d34c2fe72149d37cb71b9fee61f507385dd9ac7c8b6fd4a92d /metric_rules.py /srv/metric_rules.py
COPY --from=ghcr.io/mll-lab-nu/efe:hotproperty-files-0.2.0@sha256:cd84c043feb204d34c2fe72149d37cb71b9fee61f507385dd9ac7c8b6fd4a92d /pilot.mjs /srv/pilot.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:hotproperty-files-0.2.0@sha256:cd84c043feb204d34c2fe72149d37cb71b9fee61f507385dd9ac7c8b6fd4a92d /spectator.py /srv/spectator.py
ENV PYTHONHASHSEED=0 PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=1
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /server.py /srv/server.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /reducers.py /srv/reducers.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /config_schema.py /srv/config_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /contracts.py /srv/contracts.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /encoding.py /srv/encoding.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /recording.py /srv/recording.py
COPY instance.json /srv/instance.json
WORKDIR /srv
CMD ["python3", "/srv/server.py"]
