FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
ENV PYTHONUNBUFFERED=1 MPLBACKEND=Agg
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates \
    && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/mll-lab-nu/efe:pyleste-files-0.1.0@sha256:5cb0c17300a5b053c31d8dc799c942d97e14bb7dac0b5964253791faf51c8441 /requirements.txt /srv/requirements.txt
RUN pip install --no-cache-dir -r /srv/requirements.txt
RUN git clone https://github.com/CelesteClassic/Pyleste /srv/pyleste \
    && git -C /srv/pyleste checkout db213e980908fb69c9ba7ddd3d4f215a450bc50f \
    && echo db213e980908fb69c9ba7ddd3d4f215a450bc50f > /srv/pyleste_commit.txt
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /server.py /srv/server.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /reducers.py /srv/reducers.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /config_schema.py /srv/config_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /contracts.py /srv/contracts.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /encoding.py /srv/encoding.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /recording.py /srv/recording.py
COPY --from=ghcr.io/mll-lab-nu/efe:pyleste-files-0.1.0@sha256:5cb0c17300a5b053c31d8dc799c942d97e14bb7dac0b5964253791faf51c8441 /adapter.py /srv/adapter.py
COPY --from=ghcr.io/mll-lab-nu/efe:pyleste-files-0.1.0@sha256:5cb0c17300a5b053c31d8dc799c942d97e14bb7dac0b5964253791faf51c8441 /instance_schema.py /srv/instance_schema.py
COPY instance.json /srv/instance.json
ENV PYLESTE_DIR=/srv/pyleste
WORKDIR /srv
CMD ["python3", "/srv/server.py"]
