# check=skip=InvalidBaseImagePlatform
FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /requirements.txt /srv/requirements.txt
RUN pip install --timeout 90 --no-cache-dir -r /srv/requirements.txt
RUN apt-get update && apt-get install -y --no-install-recommends nodejs && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /UPSTREAM-LICENSE /srv/UPSTREAM-LICENSE
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /adapter.py /srv/adapter.py
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /boards.json /srv/boards.json
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /collections.mjs /srv/collections.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /const.mjs /srv/const.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /direction.mjs /srv/direction.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /engine.mjs /srv/engine.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /full.mjs /srv/full.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /instance_schema.py /srv/instance_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /metric_rules.py /srv/metric_rules.py
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /polarization.mjs /srv/polarization.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /print.mjs /srv/print.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /simulation.mjs /srv/simulation.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /spectator.py /srv/spectator.py
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /tensor.mjs /srv/tensor.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.2.0@sha256:3fea71626c9d6771cebc3875a71a5590435fc6d848e66485cbedc99c0d5efbd0 /winning_status.mjs /srv/winning_status.mjs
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
