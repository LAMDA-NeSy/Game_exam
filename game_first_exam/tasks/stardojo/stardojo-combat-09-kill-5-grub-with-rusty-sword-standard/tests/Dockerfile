FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:97983fa8cc88343512862c62307159a82261c3528dc025f79e5a3f7af43e50b4
COPY test.sh instance.json /tests/
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.1@sha256:8b46066c0a360d346721edd6d920754ca1bdb6b9812c53736f32bcecc46cf4e0 /grade.py /tests/grade.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.1@sha256:8b46066c0a360d346721edd6d920754ca1bdb6b9812c53736f32bcecc46cf4e0 /reducers.py /tests/reducers.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.1@sha256:8b46066c0a360d346721edd6d920754ca1bdb6b9812c53736f32bcecc46cf4e0 /config_schema.py /tests/config_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:stardojo-files-0.2.4@sha256:d4b8a5c2254009e3e6675cd7ece12b0bc60a1a330ba088363b652e5f76499007 /instance_schema.py /tests/instance_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:stardojo-files-0.2.4@sha256:d4b8a5c2254009e3e6675cd7ece12b0bc60a1a330ba088363b652e5f76499007 /metric_rules.py /tests/metric_rules.py
COPY --from=ghcr.io/mll-lab-nu/efe:stardojo-files-0.2.4@sha256:d4b8a5c2254009e3e6675cd7ece12b0bc60a1a330ba088363b652e5f76499007 /catalog.json /tests/catalog.json
RUN chmod +x /tests/test.sh
# resources (PROTOCOL §6) # rcb-monitor
COPY --from=ghcr.io/mll-lab-nu/efe:monitor-0.5.0@sha256:ecc5f24f1516ca11711d7c2d3ac07c89f79cd9220812c1244498ec71e352402a /opt/rcb_monitor/rcb_limits.py /tests/rcb_limits.py
COPY rcb_limits.json /tests/rcb_limits.json
