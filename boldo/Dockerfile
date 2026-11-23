# produit answer_boldo.pdf et answer_repl_boldo.pdf (partie 7)
# à construire depuis la racine du dépôt : docker build -f boldo/Dockerfile -t rep-boldo .
# images épinglées par digest : gcc 16.2.0, python 3.14.10 (x86-64 : options x87 et fma)

# compilation des programmes c, avec plusieurs jeux d'options
FROM docker.io/library/gcc:16@sha256:9af8c7003ad451f09496c7182f320c58554e10ec080e7038e0aa5e41146c916b AS c
WORKDIR /src
COPY c/banking.c c/
COPY boldo/ boldo/
RUN boldo/build.sh

# image finale : python, numpy et matplotlib pour faire les pdf
FROM docker.io/library/python:3.14-slim@sha256:9aaa474097d094040649f2162a627c0049b408f52138d980916788d80f04802f
WORKDIR /app
COPY boldo/requirements.txt boldo/
RUN pip install --no-cache-dir --root-user-action=ignore -r boldo/requirements.txt
COPY boldo/ boldo/
COPY --from=c /src/boldo/build/ boldo/build/
ENV OUTPUT_DIR=/out NO_BUILD=1 MPLCONFIGDIR=/tmp/matplotlib
CMD ["boldo/run.sh"]
