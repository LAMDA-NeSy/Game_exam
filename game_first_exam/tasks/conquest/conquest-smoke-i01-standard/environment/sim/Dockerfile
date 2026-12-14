FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
RUN python -c "import urllib.request, hashlib, tarfile; p='/tmp/node.tar.xz'; urllib.request.urlretrieve('https://nodejs.org/dist/v22.23.4/node-v22.23.4-linux-x64.tar.xz',p); assert hashlib.file_digest(open(p,'rb'),'sha256').hexdigest() == '1805bcd35e6815559bd2eb97db438d3fdb0eb3a5e6a977b7c1badca76337e9ce'; tarfile.open(p).extractall('/opt',filter='data')" && rm /tmp/node.tar.xz
ENV PATH=/opt/node-v22.23.4-linux-x64/bin:$PATH
RUN apt-get update && apt-get install -y --no-install-recommends openjdk-17-jdk-headless && rm -rf /var/lib/apt/lists/*
WORKDIR /srv
COPY --from=ghcr.io/mll-lab-nu/efe:conquest-files-2.0.0@sha256:04527c1708d29a76f375fb5ea2eef8dcf7f4a3fd78256729d8b5304beb789782 /package.json /package-lock.json /srv/
RUN npm ci --ignore-scripts --no-audit --no-fund
COPY --from=ghcr.io/mll-lab-nu/efe:conquest-files-2.0.0@sha256:04527c1708d29a76f375fb5ea2eef8dcf7f4a3fd78256729d8b5304beb789782 /native/ /srv/native/
RUN mkdir classes && javac -encoding UTF-8 -d classes $(find native -name '*.java')
COPY --from=ghcr.io/mll-lab-nu/efe:conquest-files-2.0.0@sha256:04527c1708d29a76f375fb5ea2eef8dcf7f4a3fd78256729d8b5304beb789782 /kit/starter.js /srv/kit/
COPY --from=ghcr.io/mll-lab-nu/efe:conquest-files-2.0.0@sha256:04527c1708d29a76f375fb5ea2eef8dcf7f4a3fd78256729d8b5304beb789782 /SOURCE.json /adapter.py /instance_schema.py /practice.py /practice_bot.js /srv/
COPY instance.json /srv/instance.json
RUN mkdir -p /data
