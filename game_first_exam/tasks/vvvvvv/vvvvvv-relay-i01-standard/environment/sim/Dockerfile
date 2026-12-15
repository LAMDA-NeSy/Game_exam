# check=skip=InvalidBaseImagePlatform
FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db AS pydeps
COPY --from=ghcr.io/mll-lab-nu/efe:vvvvvv-files-0.6.0@sha256:9bb4ffca5f671680ea475a9db35e5ccb8bf5406c75ba407f1f88b27a52ee6e5e /requirements.txt /srv/requirements.txt
RUN pip install --timeout 90 --no-cache-dir -r /srv/requirements.txt

# Keep native dependency and compilation layers reusable when only rooms or adapters change.
FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
RUN apt-get update && apt-get install -y --no-install-recommends cmake g++ make libsdl2-dev libsdl2-mixer-dev && rm -rf /var/lib/apt/lists/*
ADD --checksum=sha256:a3366aab9e8462d330044ab1ec63927e9f5c3801c0ed96b24f08c553dcb911e9 https://codeload.github.com/TerryCavanagh/VVVVVV/tar.gz/refs/tags/2.3.6 /tmp/vvv.tgz
COPY --from=ghcr.io/mll-lab-nu/efe:vvvvvv-files-0.6.0@sha256:9bb4ffca5f671680ea475a9db35e5ccb8bf5406c75ba407f1f88b27a52ee6e5e /input.inc /srv/input.inc
COPY --from=ghcr.io/mll-lab-nu/efe:vvvvvv-files-0.6.0@sha256:9bb4ffca5f671680ea475a9db35e5ccb8bf5406c75ba407f1f88b27a52ee6e5e /instrument.py /srv/instrument.py
RUN mkdir -p /opt/vvvvvv && tar xzf /tmp/vvv.tgz -C /opt/vvvvvv --strip-components=1 && python /srv/instrument.py /opt/vvvvvv && cmake -S /opt/vvvvvv/desktop_version -B /tmp/vbuild -DMAKEANDPLAY=ON -DENABLE_WARNINGS=OFF && cmake --build /tmp/vbuild -j2 && cp /tmp/vbuild/VVVVVV /opt/vvvvvv/VVVVVV && rm -rf /tmp/vbuild
COPY --from=pydeps /usr/local/ /usr/local/
COPY --from=pydeps /srv/requirements.txt /srv/requirements.txt
COPY --from=ghcr.io/mll-lab-nu/efe:vvvvvv-files-0.6.0@sha256:9bb4ffca5f671680ea475a9db35e5ccb8bf5406c75ba407f1f88b27a52ee6e5e /adapter.py /srv/adapter.py
COPY --from=ghcr.io/mll-lab-nu/efe:vvvvvv-files-0.6.0@sha256:9bb4ffca5f671680ea475a9db35e5ccb8bf5406c75ba407f1f88b27a52ee6e5e /instance_schema.py /srv/instance_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:vvvvvv-files-0.6.0@sha256:9bb4ffca5f671680ea475a9db35e5ccb8bf5406c75ba407f1f88b27a52ee6e5e /native_game.py /srv/native_game.py
COPY --from=ghcr.io/mll-lab-nu/efe:vvvvvv-files-0.6.0@sha256:9bb4ffca5f671680ea475a9db35e5ccb8bf5406c75ba407f1f88b27a52ee6e5e /pendulum.vvvvvv /srv/pendulum.vvvvvv
COPY --from=ghcr.io/mll-lab-nu/efe:vvvvvv-files-0.6.0@sha256:9bb4ffca5f671680ea475a9db35e5ccb8bf5406c75ba407f1f88b27a52ee6e5e /gauntlet.vvvvvv /srv/gauntlet.vvvvvv
COPY --from=ghcr.io/mll-lab-nu/efe:vvvvvv-files-0.6.0@sha256:9bb4ffca5f671680ea475a9db35e5ccb8bf5406c75ba407f1f88b27a52ee6e5e /relay.vvvvvv /srv/relay.vvvvvv
COPY --from=ghcr.io/mll-lab-nu/efe:vvvvvv-files-0.6.0@sha256:9bb4ffca5f671680ea475a9db35e5ccb8bf5406c75ba407f1f88b27a52ee6e5e /undertow.vvvvvv /srv/undertow.vvvvvv
COPY --from=ghcr.io/mll-lab-nu/efe:vvvvvv-files-0.6.0@sha256:9bb4ffca5f671680ea475a9db35e5ccb8bf5406c75ba407f1f88b27a52ee6e5e /needle.vvvvvv /srv/needle.vvvvvv
COPY --from=ghcr.io/mll-lab-nu/efe:vvvvvv-files-0.6.0@sha256:9bb4ffca5f671680ea475a9db35e5ccb8bf5406c75ba407f1f88b27a52ee6e5e /spectator.py /srv/spectator.py
COPY --from=ghcr.io/mll-lab-nu/efe:vvvvvv-files-0.6.0@sha256:9bb4ffca5f671680ea475a9db35e5ccb8bf5406c75ba407f1f88b27a52ee6e5e /switchback.vvvvvv /srv/switchback.vvvvvv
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
