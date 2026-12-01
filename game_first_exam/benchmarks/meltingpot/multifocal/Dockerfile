FROM docker.io/library/python:3.9.25-slim-bookworm@sha256:03dee9ce00747bb5390e7b4ad00307b4dbc7790f7da77cc3581f93cfa99a6363 AS upstream
ADD --checksum=sha256:4b8cf47977306edde7f226b18027809668476778da47369f0bc9999a41b28e83 https://codeload.github.com/google-deepmind/meltingpot/tar.gz/700f646626c46b34292ae72b7007305afc85e8c0 /tmp/source.tar.gz
ADD --checksum=sha256:12b366231efa2f5f27876e823aaaa105d71a4febe6e1e1592a6b4c9ba4162b77 https://storage.googleapis.com/dm-meltingpot/meltingpot-assets-2.0.0.tar.gz /tmp/assets.tar.gz
RUN mkdir /upstream \
    && tar -xzf /tmp/source.tar.gz --strip-components=1 -C /upstream \
    && tar -xzf /tmp/assets.tar.gz -C /upstream/meltingpot --wildcards \
       'assets/saved_models/clean_up/cleaner_0/*' \
       'assets/saved_models/clean_up/cleaner_1/*' \
       'assets/saved_models/clean_up/consumer_0/*' \
       'assets/saved_models/clean_up/consumer_1/*' \
       'assets/saved_models/clean_up/puppet_0/*'

FROM docker.io/library/python:3.9.25-slim-bookworm@sha256:03dee9ce00747bb5390e7b4ad00307b4dbc7790f7da77cc3581f93cfa99a6363 AS native
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 PYTHONPATH=/opt/meltingpot \
    CUDA_VISIBLE_DEVICES=-1 TF_ENABLE_ONEDNN_OPTS=0 TF_CPP_MIN_LOG_LEVEL=2 \
    TF_NUM_INTRAOP_THREADS=1 TF_NUM_INTEROP_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
COPY requirements.txt /srv/requirements.txt
RUN pip install --no-cache-dir --no-build-isolation --no-deps -r /srv/requirements.txt && pip check
COPY --from=upstream /upstream/meltingpot /opt/meltingpot/meltingpot
COPY --from=upstream /upstream/LICENSE /opt/meltingpot/LICENSE

FROM native AS sim
COPY adapter.py multifocal/match_profile.py multifocal/wire.py multifocal/match.py multifocal/online.py /srv/
ENTRYPOINT ["python", "/srv/match.py"]

FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db AS controller
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
COPY multifocal/wire.py multifocal/worker.py /srv/
USER 65534:65534
ENTRYPOINT ["python", "/srv/worker.py"]
