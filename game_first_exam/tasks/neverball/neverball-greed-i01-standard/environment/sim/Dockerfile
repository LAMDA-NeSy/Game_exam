# check=skip=InvalidBaseImagePlatform
FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
COPY --from=ghcr.io/mll-lab-nu/efe:neverball-files-0.1.0@sha256:45e53b9552dfbcff3f2c49dea2269d648478c694a4a14caaf1edf27f4b53189a /requirements.txt /srv/requirements.txt
RUN pip install --timeout 90 --no-cache-dir -r /srv/requirements.txt
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/mll-lab-nu/efe:neverball-files-0.1.0@sha256:45e53b9552dfbcff3f2c49dea2269d648478c694a4a14caaf1edf27f4b53189a /GPL-2.0.txt /srv/GPL-2.0.txt
COPY --from=ghcr.io/mll-lab-nu/efe:neverball-files-0.1.0@sha256:45e53b9552dfbcff3f2c49dea2269d648478c694a4a14caaf1edf27f4b53189a /GPL-3.0.txt /srv/GPL-3.0.txt
COPY --from=ghcr.io/mll-lab-nu/efe:neverball-files-0.1.0@sha256:45e53b9552dfbcff3f2c49dea2269d648478c694a4a14caaf1edf27f4b53189a /adapter.py /srv/adapter.py
COPY --from=ghcr.io/mll-lab-nu/efe:neverball-files-0.1.0@sha256:45e53b9552dfbcff3f2c49dea2269d648478c694a4a14caaf1edf27f4b53189a /build.py /srv/build.py
COPY --from=ghcr.io/mll-lab-nu/efe:neverball-files-0.1.0@sha256:45e53b9552dfbcff3f2c49dea2269d648478c694a4a14caaf1edf27f4b53189a /dimensions.json /srv/dimensions.json
COPY --from=ghcr.io/mll-lab-nu/efe:neverball-files-0.1.0@sha256:45e53b9552dfbcff3f2c49dea2269d648478c694a4a14caaf1edf27f4b53189a /driver.c /srv/driver.c
COPY --from=ghcr.io/mll-lab-nu/efe:neverball-files-0.1.0@sha256:45e53b9552dfbcff3f2c49dea2269d648478c694a4a14caaf1edf27f4b53189a /instance_schema.py /srv/instance_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:neverball-files-0.1.0@sha256:45e53b9552dfbcff3f2c49dea2269d648478c694a4a14caaf1edf27f4b53189a /metric_rules.py /srv/metric_rules.py
COPY --from=ghcr.io/mll-lab-nu/efe:neverball-files-0.1.0@sha256:45e53b9552dfbcff3f2c49dea2269d648478c694a4a14caaf1edf27f4b53189a /source.tar.gz /srv/source.tar.gz
COPY --from=ghcr.io/mll-lab-nu/efe:neverball-files-0.1.0@sha256:45e53b9552dfbcff3f2c49dea2269d648478c694a4a14caaf1edf27f4b53189a /spectator.py /srv/spectator.py
RUN python /srv/build.py /opt/neverball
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
