FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
ENV PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends build-essential ca-certificates && rm -rf /var/lib/apt/lists/*
COPY game_first_exam/benchmarks/jericho/requirements.txt /requirements.txt
RUN pip install --no-cache-dir --no-deps setuptools==84.2.1 \
    && pip install --no-cache-dir --no-build-isolation --no-deps -r /requirements.txt \
    && pip check
ADD --checksum=sha256:0f41ff7811668e236060b399ced1cd0481c1bb624a8876fc7e16dc58816f1ecb https://www.ifarchive.org/if-archive/games/zcode/905.z5 /roms/905.z5
ADD --checksum=sha256:7bffe25e933aa22a2b1e9bfc8073bee5687d79a70394da19e50bfed5755368c4 https://www.ifarchive.org/if-archive/games/zcode/LostPig.z8 /roms/lostpig.z8
ADD --checksum=sha256:7b13c904bf7608fa0de902ce7ecd5fcd0e026f293fc67baa87b99a35a3190c9e https://www.ifarchive.org/if-archive/games/zcode/acorncourt.z5 /roms/acorncourt.z5
ADD --checksum=sha256:0d50527323fabb6485abeb1043f2b2786c66b215936c79ca187cb662850ff9d1 https://www.ifarchive.org/if-archive/games/zcode/awaken.z5 /roms/awaken.z5
ADD --checksum=sha256:10e717578f85200c6aadc8149d95e43f7b6c09fb473770d309a0d6afe3b29538 https://www.ifarchive.org/if-archive/games/zcode/Balances.z5 /roms/balances.z5
ADD --checksum=sha256:4ff9a6206302fb775fae477e8e4c2f37d983cd771df9c3c92b80f12dbe397cfc https://www.ifarchive.org/if-archive/games/zcode/enter.z5 /roms/enter.z5
ADD --checksum=sha256:a28b241778534c4d84749fb2192ba635269daaff7c20e8ed0fd30d85cfe4da96 https://www.ifarchive.org/if-archive/games/zcode/loose.z5 /roms/loose.z5
ADD --checksum=sha256:0dd018b9714356253cdf1c0e0a0269132a1c44d49a26c083a0964362fff87000 https://www.ifarchive.org/if-archive/games/zcode/Murdac.z5 /roms/murdac.z5
ADD --checksum=sha256:134081ad18cf4c0fd643af8e7cd9a620955e45104ea4e1a96f70bb79745617d4 https://www.ifarchive.org/if-archive/games/zcode/night.z5 /roms/night.z5
ADD --checksum=sha256:1c905ffce496afe702c04453c4abd0ab01e272afd138b87c7e0ebaed4d8accd0 https://www.ifarchive.org/if-archive/games/zcode/omniquest.z5 /roms/omniquest.z5
ADD --checksum=sha256:bbc8b30fa17089166698ed22740ab15be179babebec5252d07eb5260f1aa1316 https://www.ifarchive.org/if-archive/games/zcode/pentari.z5 /roms/pentari.z5
ADD --checksum=sha256:258199e5fb7b494d3c6e60cc4fbe466b08f729e90a06753db49f4af7bfdca2d5 https://www.ifarchive.org/if-archive/games/zcode/spirit.z5 /roms/spirit.z5
ADD --checksum=sha256:7378f6ce08153beb2f75b05054b70c4c4589a34c4f6f6295349115359dfb326f https://www.ifarchive.org/if-archive/games/zcode/temple.z5 /roms/temple.z5
ADD --checksum=sha256:cebb8710f287c9ae70cdbda0e04eb7b81f1740f041de0a0964cd8e28996ad439 https://www.ifarchive.org/if-archive/games/zcode/zenon.z5 /roms/zenon.z5
ADD --checksum=sha256:6179b5d5b17d692ec83fe64101ff8e4092390166c2b05063e7310eb976b93ea0 https://raw.githubusercontent.com/BYU-PCCL/z-machine-games/bfd7544aa1f50549fc327bd4eb3bc8144bfd80ea/jericho-game-suite/advent.z5 /roms/advent.z5
ADD --checksum=sha256:ca19b493a8190382a95b15c7645480ef467207ecaa0b446525f0328b89996777 https://raw.githubusercontent.com/BYU-PCCL/z-machine-games/bfd7544aa1f50549fc327bd4eb3bc8144bfd80ea/jericho-game-suite/adventureland.z5 /roms/adventureland.z5
ADD --checksum=sha256:f6b0b9b5f4ff8890ab481b11e63ea18350b43640c88a9b8c23d6a2b269f9a040 https://raw.githubusercontent.com/BYU-PCCL/z-machine-games/bfd7544aa1f50549fc327bd4eb3bc8144bfd80ea/jericho-game-suite/detective.z5 /roms/detective.z5
ADD --checksum=sha256:6197d094b3dff1118a1e130bb59deacb30c644610980881f8e66b854d6e2ccef https://raw.githubusercontent.com/BYU-PCCL/z-machine-games/bfd7544aa1f50549fc327bd4eb3bc8144bfd80ea/jericho-game-suite/huntdark.z5 /roms/huntdark.z5
ADD --checksum=sha256:367a95f056ac7ae00e0f73230c9c3e0e4ab24a06ff775b66cc42765d42491bc0 https://raw.githubusercontent.com/BYU-PCCL/z-machine-games/bfd7544aa1f50549fc327bd4eb3bc8144bfd80ea/jericho-game-suite/trinity.z4 /roms/trinity.z4
WORKDIR /repo
