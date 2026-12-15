# check=skip=InvalidBaseImagePlatform
FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
COPY --from=ghcr.io/mll-lab-nu/efe:crowds-files-0.9.0@sha256:13bfa90338ba745a992c4933000e8765e68f4f5574736b2e24bda22f585b78ec /requirements.txt /srv/requirements.txt
RUN pip install --timeout 90 --no-cache-dir -r /srv/requirements.txt
COPY --from=ghcr.io/mll-lab-nu/efe:crowds-files-0.9.0@sha256:13bfa90338ba745a992c4933000e8765e68f4f5574736b2e24bda22f585b78ec /Connection.js /srv/Connection.js
COPY --from=ghcr.io/mll-lab-nu/efe:crowds-files-0.9.0@sha256:13bfa90338ba745a992c4933000e8765e68f4f5574736b2e24bda22f585b78ec /Peep.js /srv/Peep.js
COPY --from=ghcr.io/mll-lab-nu/efe:crowds-files-0.9.0@sha256:13bfa90338ba745a992c4933000e8765e68f4f5574736b2e24bda22f585b78ec /Simulations.js /srv/Simulations.js
COPY --from=ghcr.io/mll-lab-nu/efe:crowds-files-0.9.0@sha256:13bfa90338ba745a992c4933000e8765e68f4f5574736b2e24bda22f585b78ec /UPSTREAM-LICENSE /srv/UPSTREAM-LICENSE
COPY --from=ghcr.io/mll-lab-nu/efe:crowds-files-0.9.0@sha256:13bfa90338ba745a992c4933000e8765e68f4f5574736b2e24bda22f585b78ec /adapter.py /srv/adapter.py
COPY --from=ghcr.io/mll-lab-nu/efe:crowds-files-0.9.0@sha256:13bfa90338ba745a992c4933000e8765e68f4f5574736b2e24bda22f585b78ec /engine.cjs /srv/engine.cjs
COPY --from=ghcr.io/mll-lab-nu/efe:crowds-files-0.9.0@sha256:13bfa90338ba745a992c4933000e8765e68f4f5574736b2e24bda22f585b78ec /headless.cjs /srv/headless.cjs
COPY --from=ghcr.io/mll-lab-nu/efe:crowds-files-0.9.0@sha256:13bfa90338ba745a992c4933000e8765e68f4f5574736b2e24bda22f585b78ec /instance_schema.py /srv/instance_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:crowds-files-0.9.0@sha256:13bfa90338ba745a992c4933000e8765e68f4f5574736b2e24bda22f585b78ec /scenarios.json /srv/scenarios.json
COPY --from=ghcr.io/mll-lab-nu/efe:crowds-files-0.9.0@sha256:13bfa90338ba745a992c4933000e8765e68f4f5574736b2e24bda22f585b78ec /native_game.py /srv/native_game.py
COPY --from=ghcr.io/mll-lab-nu/efe:crowds-files-0.9.0@sha256:13bfa90338ba745a992c4933000e8765e68f4f5574736b2e24bda22f585b78ec /spectator.py /srv/spectator.py
RUN apt-get update && apt-get install -y --no-install-recommends nodejs && rm -rf /var/lib/apt/lists/*
ENV CROWDS_ENGINE_DIR=/srv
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
