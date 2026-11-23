# calcule les deux réponses en python, c et rust
# images épinglées par digest : gcc 16.2.0, rust 1.97.1, go 1.26.10, python 3.14.10

# compilation du c
FROM docker.io/library/gcc:16@sha256:9af8c7003ad451f09496c7182f320c58554e10ec080e7038e0aa5e41146c916b AS c
WORKDIR /src
COPY build.sh .
COPY c/ c/
RUN ./build.sh c

# compilation du rust
FROM docker.io/library/rust:1.97-slim@sha256:8e8cf8f7fd54a2d23d5a743b3a03f56e26b6c774276c33fa0595111704ebb15c AS rust
WORKDIR /src
COPY build.sh .
COPY rust/ rust/
RUN ./build.sh rust

# compilation du go (programmes de la partie 4)
FROM docker.io/library/golang:1.26@sha256:cfa27959837144bf4649802ba38e59daffd0dd2a7994aa83daaf113285b0f551 AS go
WORKDIR /src
COPY build.sh .
COPY go/ go/
RUN ./build.sh go

# image finale : python et numpy, plus les binaires compilés au-dessus
FROM docker.io/library/python:3.14-slim@sha256:9aaa474097d094040649f2162a627c0049b408f52138d980916788d80f04802f
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --root-user-action=ignore -r requirements.txt
COPY run.sh build.sh ./
COPY python/ python/
COPY --from=c /src/build/ build/
COPY --from=rust /src/build/ build/
COPY --from=go /src/build/ build/
ENV OUTPUT_DIR=/out NO_BUILD=1
CMD ["./run.sh"]
