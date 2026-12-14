FROM docker.io/library/python:3.12-slim@sha256:d764629ce0ddd8c71fd371e9901efb324a95789d2315a47db7e4d27e78f1b0e9 AS toolchain
RUN apt-get update && apt-get install -y --no-install-recommends g++ bash curl git ca-certificates nodejs npm \
    && rm -rf /var/lib/apt/lists/*

FROM toolchain AS baseline
WORKDIR /srv
COPY vendor/core.py vendor/engine.py vendor/tank.hpp vendor/tank_main.cpp /srv/kit/
COPY vendor/judge/referee.cpp vendor/judge/cycles.hpp /srv/kit/judge/
COPY vendor/baseline.cpp /tmp/baseline.cpp
COPY baseline_service.py baseline_protocol.py /srv/
RUN g++ -std=c++20 -O2 -I/srv/kit /tmp/baseline.cpp /srv/kit/tank_main.cpp -o /srv/baseline \
    && rm /tmp/baseline.cpp \
    && PYTHONPATH=/srv/kit python3 -c "from pathlib import Path; import core; core.build_tool('referee', Path('/tmp/tank-build')).rename('/srv/referee')" \
    && rm -rf /tmp/tank-build
USER 65534:65534
CMD ["python3", "/srv/baseline_service.py"]

FROM toolchain AS development
COPY vendor/arena.py vendor/core.py vendor/engine.py vendor/LICENSE vendor/RULES_en.md vendor/tank.hpp vendor/tank_main.cpp vendor/viewer.html /opt/tank/
COPY vendor/judge/ /opt/tank/judge/
COPY practice.py collect.py restrict_practice.py baseline_client.py baseline_protocol.py /opt/tank-tools/
COPY starter.cpp /opt/tank/starter.cpp
RUN python3 /opt/tank-tools/restrict_practice.py /opt/tank/tank.hpp \
    && useradd --uid 10001 --create-home --shell /bin/bash tank \
    && chmod -R a-w /opt/tank /opt/tank-tools \
    && install -d -o tank -g tank /app/kit /app/output/submission \
    && install -d -m 0755 /sealed \
    && cp -R /opt/tank/. /app/kit/ \
    && chown -R tank:tank /app/kit /app/output \
    && chmod -R u+w /app/kit \
    && ln -s /opt/tank-tools/practice.py /usr/local/bin/tank-practice
WORKDIR /app
