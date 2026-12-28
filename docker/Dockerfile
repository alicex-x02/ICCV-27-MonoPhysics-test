FROM ubuntu:24.04

RUN apt-get update && \
    DEBIAN_FRONTEND=noninteractive apt-get install -y \
    --no-install-recommends \
    libx11-6 libxi6 libxxf86vm1 \
    libxfixes3 libxrender1 libxkbcommon0 \
    libsm6 libice6 libgl1 libegl1 libglx-mesa0 \
    && rm -rf /var/lib/apt/lists/*
