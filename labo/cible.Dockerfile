# Serveur de test VOLONTAIREMENT mal configuré. Ne jamais l'exposer sur un réseau.
FROM debian:13

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      systemd systemd-sysv openssh-server sudo python3 procps inetutils-telnetd \
 && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home --shell /bin/bash etudiant \
 && echo "etudiant ALL=(ALL) NOPASSWD: ALL" > /etc/sudoers.d/etudiant \
 && printf '%s\n' "PermitRootLogin yes" "PasswordAuthentication yes" "X11Forwarding yes" \
      > /etc/ssh/sshd_config.d/50-faible.conf \
 && chmod 644 /etc/shadow

# Le conteneur partage le noyau de l'hôte : on retire les réglages noyau par défaut
# de Debian. Il ne restera que ceux de Rempart, limités au réseau du conteneur.
RUN rm -f /usr/lib/sysctl.d/*.conf /etc/sysctl.d/*.conf

CMD ["/sbin/init"]
