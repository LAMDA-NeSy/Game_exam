FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
ENV PYTHONUNBUFFERED=1
COPY --from=ghcr.io/mll-lab-nu/efe:ale-files-0.7.1@sha256:c52741393046399f1a86de964b4251822d6a80159d01eaddd7faf51b463267c7 /ale/requirements.txt /srv/requirements.txt
RUN pip install --no-cache-dir --only-binary=:all: --no-deps -r /srv/requirements.txt && pip check
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /server.py /contracts.py /config_schema.py /reducers.py /encoding.py /recording.py /srv/
COPY --from=ghcr.io/mll-lab-nu/efe:ale-files-0.7.1@sha256:c52741393046399f1a86de964b4251822d6a80159d01eaddd7faf51b463267c7 /ale/ale_adapter.py /ale/ale_schema.py /seaquest/adapter.py /seaquest/instance_schema.py /srv/
COPY instance.json /srv/instance.json
WORKDIR /srv
CMD ["python3", "/srv/server.py"]
COPY --from=ghcr.io/mll-lab-nu/efe:ale-files-0.7.1@sha256:c52741393046399f1a86de964b4251822d6a80159d01eaddd7faf51b463267c7 /ale/attempt_relay.py /ale/submit.py /srv/
