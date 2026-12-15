# check=skip=InvalidBaseImagePlatform
FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
COPY game_first_exam/benchmarks/crowds/requirements.txt /srv/requirements.txt
RUN pip install --timeout 90 --no-cache-dir -r /srv/requirements.txt
COPY game_first_exam/benchmarks/crowds/Connection.js /srv/Connection.js
COPY game_first_exam/benchmarks/crowds/Peep.js /srv/Peep.js
COPY game_first_exam/benchmarks/crowds/Simulations.js /srv/Simulations.js
COPY game_first_exam/benchmarks/crowds/UPSTREAM-LICENSE /srv/UPSTREAM-LICENSE
COPY game_first_exam/benchmarks/crowds/adapter.py /srv/adapter.py
COPY game_first_exam/benchmarks/crowds/engine.cjs /srv/engine.cjs
COPY game_first_exam/benchmarks/crowds/headless.cjs /srv/headless.cjs
COPY game_first_exam/benchmarks/crowds/instance_schema.py /srv/instance_schema.py
COPY game_first_exam/benchmarks/crowds/scenarios.json /srv/scenarios.json
COPY game_first_exam/benchmarks/crowds/native_game.py /srv/native_game.py
COPY game_first_exam/benchmarks/crowds/spectator.py /srv/spectator.py
RUN apt-get update && apt-get install -y --no-install-recommends nodejs && rm -rf /var/lib/apt/lists/*
ENV CROWDS_ENGINE_DIR=/srv
ENV PYTHONHASHSEED=0 PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=1
ENV PYTHONPATH=/srv
WORKDIR /repo
