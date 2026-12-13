# check=skip=InvalidBaseImagePlatform
FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
COPY --from=ghcr.io/mll-lab-nu/efe:inklinetown-files-0.1.0@sha256:781df543dedc286668cfff4f3fe37134b2cbcc93cc5692c899357af67445fc3c /requirements.txt /srv/requirements.txt
RUN pip install --timeout 90 --no-cache-dir -r /srv/requirements.txt
COPY --from=docker.io/library/node:24-bookworm-slim@sha256:115c0283a4266dd3efe6c0cd3841738842d8fd66fb8b4fd2eebbaee2ff7d27b8 /usr/local/bin/node /usr/local/bin/node
COPY --from=ghcr.io/mll-lab-nu/efe:inklinetown-files-0.1.0@sha256:781df543dedc286668cfff4f3fe37134b2cbcc93cc5692c899357af67445fc3c /runtime_files.py /srv/runtime_files.py
RUN python /srv/runtime_files.py /opt/inklinetown
COPY --from=ghcr.io/mll-lab-nu/efe:inklinetown-files-0.1.0@sha256:781df543dedc286668cfff4f3fe37134b2cbcc93cc5692c899357af67445fc3c /adapter.py /srv/adapter.py
COPY --from=ghcr.io/mll-lab-nu/efe:inklinetown-files-0.1.0@sha256:781df543dedc286668cfff4f3fe37134b2cbcc93cc5692c899357af67445fc3c /commands.py /srv/commands.py
COPY --from=ghcr.io/mll-lab-nu/efe:inklinetown-files-0.1.0@sha256:781df543dedc286668cfff4f3fe37134b2cbcc93cc5692c899357af67445fc3c /instance_schema.py /srv/instance_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:inklinetown-files-0.1.0@sha256:781df543dedc286668cfff4f3fe37134b2cbcc93cc5692c899357af67445fc3c /metric_rules.py /srv/metric_rules.py
COPY --from=ghcr.io/mll-lab-nu/efe:inklinetown-files-0.1.0@sha256:781df543dedc286668cfff4f3fe37134b2cbcc93cc5692c899357af67445fc3c /spectator.py /srv/spectator.py
COPY --from=ghcr.io/mll-lab-nu/efe:inklinetown-files-0.1.0@sha256:781df543dedc286668cfff4f3fe37134b2cbcc93cc5692c899357af67445fc3c /town.mjs /srv/town.mjs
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
