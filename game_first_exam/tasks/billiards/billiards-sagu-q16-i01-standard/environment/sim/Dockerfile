FROM docker.io/library/node:22.23.4-bookworm-slim@sha256:5ec23b7c622b00547753bc6ffd78085dd868a68aeb41c8e0a1418f033e13d96d AS native
WORKDIR /build
COPY --from=ghcr.io/mll-lab-nu/efe:billiards-files-0.2.0@sha256:ee1cabc3b0e3f93f5c73a960519a79c120353a4834e1687747076db68a8617b1 /native/ /build/
RUN npm ci --ignore-scripts --no-audit --no-fund
RUN /bin/sh /build/source.sh
FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
ENV PYTHONUNBUFFERED=1 BILLIARDS_RECORD=/data
COPY --from=native /usr/local/bin/node /usr/local/bin/node
COPY --from=native /build/engine.mjs /opt/billiards/engine.mjs
COPY --from=ghcr.io/mll-lab-nu/efe:billiards-files-0.2.0@sha256:ee1cabc3b0e3f93f5c73a960519a79c120353a4834e1687747076db68a8617b1 /native/LICENSE /opt/billiards/LICENSE
COPY --from=ghcr.io/mll-lab-nu/efe:billiards-files-0.2.0@sha256:ee1cabc3b0e3f93f5c73a960519a79c120353a4834e1687747076db68a8617b1 /native/requirements.txt /srv/requirements.txt
RUN pip install --no-cache-dir --no-deps -r /srv/requirements.txt
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /server.py /srv/server.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /reducers.py /srv/reducers.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /config_schema.py /srv/config_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /contracts.py /srv/contracts.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /encoding.py /srv/encoding.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /recording.py /srv/recording.py
COPY --from=ghcr.io/mll-lab-nu/efe:billiards-files-0.2.0@sha256:ee1cabc3b0e3f93f5c73a960519a79c120353a4834e1687747076db68a8617b1 /adapter.py /srv/adapter.py
COPY --from=ghcr.io/mll-lab-nu/efe:billiards-files-0.2.0@sha256:ee1cabc3b0e3f93f5c73a960519a79c120353a4834e1687747076db68a8617b1 /instance_schema.py /srv/instance_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:billiards-files-0.2.0@sha256:ee1cabc3b0e3f93f5c73a960519a79c120353a4834e1687747076db68a8617b1 /metric_rules.py /srv/metric_rules.py
COPY instance.json /srv/instance.json
WORKDIR /srv
CMD ["python3", "/srv/server.py"]
