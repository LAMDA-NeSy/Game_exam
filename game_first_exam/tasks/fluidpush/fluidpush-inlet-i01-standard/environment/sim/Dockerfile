# check=skip=InvalidBaseImagePlatform
FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
COPY --from=ghcr.io/mll-lab-nu/efe:fluidpush-files-0.2.0@sha256:4c1b25715aa8a186d92e824a0224b883b72279a52d1fa79ca7d1f894b2813543 /requirements.txt /srv/requirements.txt
RUN pip install --timeout 90 --no-cache-dir -r /srv/requirements.txt
RUN apt-get update && apt-get install -y --no-install-recommends libegl1 libgles2 libgl1-mesa-dri gcc libc6-dev && pip install --no-cache-dir quickjs==1.19.4 && apt-get purge -y --auto-remove gcc libc6-dev && rm -rf /var/lib/apt/lists/*
ENV EGL_PLATFORM=surfaceless LIBGL_ALWAYS_SOFTWARE=true LP_NUM_THREADS=1
COPY --from=ghcr.io/mll-lab-nu/efe:fluidpush-files-0.2.0@sha256:4c1b25715aa8a186d92e824a0224b883b72279a52d1fa79ca7d1f894b2813543 /runtime_files.py /srv/runtime_files.py
RUN python /srv/runtime_files.py /opt/fluidpush
COPY --from=ghcr.io/mll-lab-nu/efe:fluidpush-files-0.2.0@sha256:4c1b25715aa8a186d92e824a0224b883b72279a52d1fa79ca7d1f894b2813543 /adapter.py /srv/adapter.py
COPY --from=ghcr.io/mll-lab-nu/efe:fluidpush-files-0.2.0@sha256:4c1b25715aa8a186d92e824a0224b883b72279a52d1fa79ca7d1f894b2813543 /flow.py /srv/flow.py
COPY --from=ghcr.io/mll-lab-nu/efe:fluidpush-files-0.2.0@sha256:4c1b25715aa8a186d92e824a0224b883b72279a52d1fa79ca7d1f894b2813543 /host.js /srv/host.js
COPY --from=ghcr.io/mll-lab-nu/efe:fluidpush-files-0.2.0@sha256:4c1b25715aa8a186d92e824a0224b883b72279a52d1fa79ca7d1f894b2813543 /instance_schema.py /srv/instance_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:fluidpush-files-0.2.0@sha256:4c1b25715aa8a186d92e824a0224b883b72279a52d1fa79ca7d1f894b2813543 /metric_rules.py /srv/metric_rules.py
COPY --from=ghcr.io/mll-lab-nu/efe:fluidpush-files-0.2.0@sha256:4c1b25715aa8a186d92e824a0224b883b72279a52d1fa79ca7d1f894b2813543 /spectator.py /srv/spectator.py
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
