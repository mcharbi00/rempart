# Machine d'administration : elle lance Ansible vers la cible, en SSH.
FROM debian:13

RUN apt-get update \
 && apt-get install -y --no-install-recommends ansible-core openssh-client python3 \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /projet
CMD ["sleep", "infinity"]
