FROM kalilinux/kali-rolling

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    john \
    hashcat \
    hashid \
    wordlists \
    pocl-opencl-icd \
    ocl-icd-libopencl1 \
    python3 \
    python3-bcrypt \
    python3-matplotlib \
    python3-pandas \
    whois \
    openssl \
    time \
    procps \
    && gunzip -f /usr/share/wordlists/rockyou.txt.gz \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /lab

CMD ["/bin/bash"]
