# check=skip=InvalidBaseImagePlatform
FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /requirements.txt /srv/requirements.txt
RUN pip install --timeout 90 --no-cache-dir -r /srv/requirements.txt
RUN apt-get update && apt-get install -y --no-install-recommends nodejs && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /UPSTREAM-LICENSE /srv/UPSTREAM-LICENSE
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /adapter.py /srv/adapter.py
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /boards.json /srv/boards.json
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /collections.mjs /srv/collections.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /const.mjs /srv/const.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /direction.mjs /srv/direction.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /engine.mjs /srv/engine.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /full.mjs /srv/full.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /instance_schema.py /srv/instance_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /metric_rules.py /srv/metric_rules.py
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /polarization.mjs /srv/polarization.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /print.mjs /srv/print.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /simulation.mjs /srv/simulation.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /spectator.py /srv/spectator.py
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /tensor.mjs /srv/tensor.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:quantum-files-0.1.0@sha256:95d65e534e773315dd0e64a5c211a133875ae539b63479eee5b704a81e40cdd1 /winning_status.mjs /srv/winning_status.mjs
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
