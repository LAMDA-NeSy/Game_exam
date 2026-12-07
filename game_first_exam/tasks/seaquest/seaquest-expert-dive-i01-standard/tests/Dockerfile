FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
COPY test.sh instance.json /tests/
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /grade.py /reducers.py /config_schema.py /tests/
COPY --from=ghcr.io/mll-lab-nu/efe:ale-files-0.7.1@sha256:c52741393046399f1a86de964b4251822d6a80159d01eaddd7faf51b463267c7 /seaquest/instance_schema.py /seaquest/metric_rules.py /ale/ale_metrics.py /ale/ale_schema.py /tests/
RUN chmod +x /tests/test.sh
COPY --from=ghcr.io/mll-lab-nu/efe:ale-files-0.7.1@sha256:c52741393046399f1a86de964b4251822d6a80159d01eaddd7faf51b463267c7 /ale/attempt_grade.py /ale/submit.py /tests/
# resources (PROTOCOL §6) # rcb-monitor
COPY --from=ghcr.io/mll-lab-nu/efe:monitor-0.5.0@sha256:ecc5f24f1516ca11711d7c2d3ac07c89f79cd9220812c1244498ec71e352402a /opt/rcb_monitor/rcb_limits.py /tests/rcb_limits.py
COPY rcb_limits.json /tests/rcb_limits.json
