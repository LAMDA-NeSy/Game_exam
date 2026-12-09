FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:97983fa8cc88343512862c62307159a82261c3528dc025f79e5a3f7af43e50b4
ENV MPLBACKEND=Agg MPLCONFIGDIR=/tmp/matplotlib PYTHONUNBUFFERED=1 SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy DOTNET_PROCESSOR_COUNT=3 LP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
COPY --from=ghcr.io/mll-lab-nu/efe:stardojo-files-0.2.3@sha256:53c4d6c040d68d8d6beac0319896b0a8f6dda60f51dcf093ad2476fe240b7b6d /requirements.txt /srv/requirements.txt
RUN apt-get update && apt-get install -y --no-install-recommends xvfb xauth libgl1 libgl1-mesa-dri libglib2.0-0 libopenal1 libasound2 libx11-6 libxcursor1 libxi6 libxrandr2 libsdl2-2.0-0 libicu72 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir --no-deps -r /srv/requirements.txt
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.1@sha256:8b46066c0a360d346721edd6d920754ca1bdb6b9812c53736f32bcecc46cf4e0 /server.py /srv/server.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.1@sha256:8b46066c0a360d346721edd6d920754ca1bdb6b9812c53736f32bcecc46cf4e0 /reducers.py /srv/reducers.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.1@sha256:8b46066c0a360d346721edd6d920754ca1bdb6b9812c53736f32bcecc46cf4e0 /config_schema.py /srv/config_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.1@sha256:8b46066c0a360d346721edd6d920754ca1bdb6b9812c53736f32bcecc46cf4e0 /contracts.py /srv/contracts.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.1@sha256:8b46066c0a360d346721edd6d920754ca1bdb6b9812c53736f32bcecc46cf4e0 /encoding.py /srv/encoding.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.1@sha256:8b46066c0a360d346721edd6d920754ca1bdb6b9812c53736f32bcecc46cf4e0 /recording.py /srv/recording.py
COPY --from=ghcr.io/mll-lab-nu/efe:stardojo-files-0.2.3@sha256:53c4d6c040d68d8d6beac0319896b0a8f6dda60f51dcf093ad2476fe240b7b6d /adapter.py /srv/adapter.py
COPY --from=ghcr.io/mll-lab-nu/efe:stardojo-files-0.2.3@sha256:53c4d6c040d68d8d6beac0319896b0a8f6dda60f51dcf093ad2476fe240b7b6d /vendor/ /srv/vendor/
COPY --from=ghcr.io/mll-lab-nu/efe:stardojo-files-0.2.3@sha256:53c4d6c040d68d8d6beac0319896b0a8f6dda60f51dcf093ad2476fe240b7b6d /instance_schema.py /srv/instance_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:stardojo-files-0.2.3@sha256:53c4d6c040d68d8d6beac0319896b0a8f6dda60f51dcf093ad2476fe240b7b6d /catalog.json /srv/catalog.json
COPY instance.json /srv/instance.json
WORKDIR /srv
CMD ["python3", "/srv/server.py"]
