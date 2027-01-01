FROM ubuntu:24.04
RUN apt-get update \
 && apt-get install -y --no-install-recommends cowsay fortune-mod fortunes-min netcat-openbsd \
 && rm -rf /var/lib/apt/lists/*
ENV PATH="/usr/games:${PATH}"
WORKDIR /app
COPY wisecow.sh .
RUN chmod 755 wisecow.sh && useradd --uid 10001 --create-home wisecow && chown wisecow /app
USER 10001
EXPOSE 4499
CMD ["./wisecow.sh"]
