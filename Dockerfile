# Renders the animation with Blender and turns the frames into output/animation.mp4.
FROM ubuntu:24.04

RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        blender ffmpeg python3 gcc g++ libc6-dev nasm libegl1 libgl1-mesa-dri \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY scripts/ scripts/
COPY src/ src/

RUN gcc -std=c11 -Wall -Wextra src/make_video.c -o /usr/local/bin/make_video_c \
    && g++ -std=c++17 -Wall -Wextra src/make_video.cpp -o /usr/local/bin/make_video_cpp \
    && nasm -f elf64 src/make_video.asm -o /tmp/make_video.o \
    && gcc /tmp/make_video.o -o /usr/local/bin/make_video_asm

ENV FRAMES=60 RES=720

CMD ["sh", "-c", "blender -b --python-exit-code 1 --python scripts/animation.py -- --frames \"$FRAMES\" --res \"$RES\" --out renders && python3 scripts/make_video.py"]
