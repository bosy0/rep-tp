# environnement d'exécution du tp3 : python, numpy, jinja2, gcc et go
# la version de python est un facteur de variabilité, choisie au build, par exemple :
#   docker build -f tp3/Dockerfile --build-arg PYTHON_IMAGE=docker.io/library/python:3.12-slim@sha256:5b5f... .
# digests des index multi-arch : la même ligne marche sur x86_64 et sur arm64
ARG PYTHON_IMAGE=docker.io/library/python:3.14-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604

FROM docker.io/library/golang:1.26@sha256:dd1390438221f8eeb6ac8d2c298a22a55a7212a09d2e66bee100f6103e036d62 AS go

FROM ${PYTHON_IMAGE}
# gcc vient de debian, pas épinglé : sa version est écrite dans chaque ligne du csv
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends gcc libc6-dev \
    && rm -rf /var/lib/apt/lists/*
COPY --from=go /usr/local/go /usr/local/go
# le conteneur tourne avec l'uid du runner : home et caches go dans /tmp, pas dans le dépôt monté
ENV PATH=/usr/local/go/bin:$PATH HOME=/tmp GOCACHE=/tmp/go-cache GOPATH=/tmp/go GOTOOLCHAIN=local
COPY tp3/requirements.txt /tmp/
RUN pip install --no-cache-dir --root-user-action=ignore -r /tmp/requirements.txt
WORKDIR /work
