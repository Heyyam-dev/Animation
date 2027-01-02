# Turning Rendered Frames into a Video

Four small programs that turn a numbered PNG sequence into an MP4 file, written in Python, C, C++ and x86-64 Assembly. None of them encodes video itself: each one runs FFmpeg.

## Contents

1. [Overview](#1-overview)
2. [Common rules](#2-common-rules)
3. [Comparison](#3-comparison)
4. [Python](#4-python)
5. [C](#5-c)
6. [C++](#6-c)
7. [Assembly](#7-assembly)
8. [Limitations](#8-limitations)
9. [Testing status](#9-testing-status)
10. [Running in a container](#10-running-in-a-container)

## 1. Overview

```mermaid
flowchart LR
    A([animation.py]) -->|Blender render| B["renders/frame_NNNN.png"]
    B --> P[Python]
    B --> C[C]
    B --> D[C++]
    B --> S[Assembly]
    P --> F[FFmpeg]
    C --> F
    D --> F
    S --> F
    F --> O([output/animation.mp4])

    classDef terminal fill:#1f6feb,stroke:#0b3d91,color:#ffffff
    classDef step fill:#eef2f7,stroke:#57606a,color:#1f2328
    class A,O terminal
    class B,P,C,D,S,F step
```

| Folder | Contents |
|--------|----------|
| `scripts/` | [`animation.py`](scripts/animation.py) (renders the frames), [`make_video.py`](scripts/make_video.py) |
| `src/` | [`make_video.c`](src/make_video.c), [`make_video.cpp`](src/make_video.cpp), [`make_video.asm`](src/make_video.asm) |
| `renders/` | Input frames (not tracked by Git) |
| `output/` | Finished video (not tracked by Git) |

## 2. Common rules

**Requirements**

| Version | Needs |
|---------|-------|
| All | FFmpeg, available on `PATH` |
| Python | Python 3 |
| C | GCC with C11 |
| C++ | G++ with C++17 |
| Assembly | NASM and GCC (Linux), or NASM and MinGW-w64 GCC (Windows) |

**Input frames**

- PNG files in `renders/`.
- Sequential four-digit names: `frame_0001.png`, `frame_0002.png`, ...
- No gaps in the numbering.
- One size for all frames, with an even width and height (for example, 720x720).

**Output**

- `output/animation.mp4`: MP4, `libx264` codec, `yuv420p` pixel format.
- 24 FPS by default (60 frames = 2.5 seconds).

With the default settings, all four versions run the same command:

```bash
ffmpeg -y -framerate 24 -start_number 1 -i renders/frame_%04d.png -c:v libx264 -pix_fmt yuv420p output/animation.mp4
```

Run every command in this file from the repository root.

## 3. Comparison

All flowcharts below use the same step numbers.

| Step | Python | C | C++ | Assembly |
|------|--------|---|-----|----------|
| 1. Arguments | `argparse` | `argv` loop | `argv` loop | none (fixed values) |
| 2. Settings check | FPS, FFmpeg present | FPS, safe paths | FPS, safe paths | none |
| 3. Frame check | gaps, PNG header, size | gaps | gaps | none |
| 4. Preparation | folder, argument list | command string, folder | folder, command string | command in `.data` |
| 5. Run FFmpeg | `subprocess.run` | `system` | `std::system` | `system` |
| 6. Result | exit code | exit code | exit code | exit code |

Legend for the flowcharts: blue is start or success, grey is an action, yellow is a check, red is an error.

## 4. Python

**File:** [`scripts/make_video.py`](scripts/make_video.py)

```mermaid
flowchart TD
    A([Start]) --> S1["1 · Read arguments<br/>argparse"]
    S1 --> S2{"2 · FPS positive and<br/>FFmpeg found?"}
    S2 -- Yes --> S3{"3 · Frames sequential,<br/>same even size?"}
    S3 -- Yes --> S4["4 · Create the output folder<br/>and build the argument list"]
    S4 --> S5["5 · subprocess.run"]
    S5 --> S6{"6 · Return code 0?"}
    S6 -- Yes --> OK([Video is ready])
    S2 -- No --> X([Print error and exit])
    S3 -- No --> X
    S6 -- No --> X

    classDef terminal fill:#1f6feb,stroke:#0b3d91,color:#ffffff
    classDef step fill:#eef2f7,stroke:#57606a,color:#1f2328
    classDef check fill:#fff3c4,stroke:#9a6700,color:#1f2328
    classDef fail fill:#cf222e,stroke:#82071e,color:#ffffff
    class A,OK terminal
    class S1,S4,S5 step
    class S2,S3,S6 check
    class X fail
```

**Run**

```bash
python scripts/make_video.py --in renders --fps 24 --out output/animation.mp4
```

**Notes**

- FFmpeg is started with a list of arguments, without a shell.
- The frame size is read from the PNG header, so the image is not decoded.

## 5. C

**File:** [`src/make_video.c`](src/make_video.c)

```mermaid
flowchart TD
    A([Start]) --> S1["1 · Read arguments<br/>argv loop"]
    S1 --> S2{"2 · FPS positive and<br/>paths safe?"}
    S2 -- Yes --> S3{"3 · Frames present,<br/>no gaps?"}
    S3 -- Yes --> S4["4 · Build the command with snprintf<br/>and create the output folder"]
    S4 --> S5["5 · system"]
    S5 --> S6{"6 · Result 0?"}
    S6 -- Yes --> OK([return 0])
    S1 -- Bad argument --> X([Print to stderr, return 1])
    S2 -- No --> X
    S3 -- No --> X
    S4 -- Command too long --> X
    S6 -- No --> X

    classDef terminal fill:#1f6feb,stroke:#0b3d91,color:#ffffff
    classDef step fill:#eef2f7,stroke:#57606a,color:#1f2328
    classDef check fill:#fff3c4,stroke:#9a6700,color:#1f2328
    classDef fail fill:#cf222e,stroke:#82071e,color:#ffffff
    class A,OK terminal
    class S1,S4,S5 step
    class S2,S3,S6 check
    class X fail
```

**Build and run**

```bash
gcc -std=c11 -Wall -Wextra src/make_video.c -o make_video_c
./make_video_c --in renders --fps 24 --out output/animation.mp4
```

**Notes**

- Strings are built with `snprintf`, not `sprintf`.
- Every opened file is closed with `fclose`.
- Paths are quoted in the command. Because `system` goes through the shell, paths containing `"`, `%`, `$` or a backtick are rejected.

## 6. C++

**File:** [`src/make_video.cpp`](src/make_video.cpp)

**Classes**

```mermaid
classDiagram
    direction LR
    class main {
        +main(argc, argv) int
    }
    class FrameCollector {
        -path directory
        +collect() vector~path~
        +isSequential(frames)$ bool
    }
    class VideoEncoder {
        -path frames
        -int fps
        -path output
        +buildCommand() string
        +encode() bool
    }
    main --> FrameCollector : checks the frames
    main --> VideoEncoder : creates the video
```

**Flow**

```mermaid
flowchart TD
    A([Start]) --> S1["1 · Read arguments<br/>argv loop"]
    S1 --> S2{"2 · FPS positive and<br/>paths safe?"}
    S2 -- Yes --> S3{"3 · FrameCollector:<br/>frames present, no gaps?"}
    S3 -- Yes --> S4["4 · VideoEncoder: create the folder<br/>and build the command"]
    S4 --> S5["5 · std::system"]
    S5 --> S6{"6 · Result 0?"}
    S6 -- Yes --> OK([Video is ready])
    S1 -- Bad argument --> X([Print to std::cerr, return 1])
    S2 -- No --> X
    S3 -- No --> X
    S4 -- Folder error --> X
    S6 -- No --> X

    classDef terminal fill:#1f6feb,stroke:#0b3d91,color:#ffffff
    classDef step fill:#eef2f7,stroke:#57606a,color:#1f2328
    classDef check fill:#fff3c4,stroke:#9a6700,color:#1f2328
    classDef fail fill:#cf222e,stroke:#82071e,color:#ffffff
    class A,OK terminal
    class S1,S4,S5 step
    class S2,S3,S6 check
    class X fail
```

**Build and run**

```bash
g++ -std=c++17 -Wall -Wextra src/make_video.cpp -o make_video_cpp
./make_video_cpp --in renders --fps 24 --out output/animation.mp4
```

**Notes**

- C++17 is required for `std::filesystem`.
- Paths use `std::filesystem::path` and lists use `std::vector`.
- Standard containers are used instead of `new` / `delete`.

## 7. Assembly

**File:** [`src/make_video.asm`](src/make_video.asm) (x86-64, Linux and Windows, NASM syntax)

```mermaid
flowchart TD
    A([main]) --> S4["4 · Prepare the call<br/>align the stack<br/>load the address of cmd"]
    S4 --> S5["5 · call system"]
    S5 --> S6{"6 · test eax, eax<br/>Result 0?"}
    S6 -- Yes --> OK([EAX = 0, return])
    S6 -- No --> X([puts error, EAX = 1, return])

    classDef terminal fill:#1f6feb,stroke:#0b3d91,color:#ffffff
    classDef step fill:#eef2f7,stroke:#57606a,color:#1f2328
    classDef check fill:#fff3c4,stroke:#9a6700,color:#1f2328
    classDef fail fill:#cf222e,stroke:#82071e,color:#ffffff
    class A,OK terminal
    class S4,S5 step
    class S6 check
    class X fail
```

| Section | Contents |
|---------|----------|
| `.data` | The FFmpeg command and the error message (zero-terminated strings) |
| `.text` | The `main` function |

**Build and run** (create the `output/` folder first if it does not exist)

Linux:

```bash
nasm -f elf64 src/make_video.asm -o make_video.o
gcc make_video.o -o make_video_asm
./make_video_asm
```

Windows:

```bash
nasm -f win64 src/make_video.asm -o make_video.obj
gcc make_video.obj -o make_video_asm
./make_video_asm
```

**Notes**

- The calling convention is chosen at build time from the output format.
- Linux x86-64 passes the first argument in `RDI`; before a call, 8 bytes are reserved so that `RSP` is aligned to 16 bytes.
- Windows x64 passes the first argument in `RCX`; before a call, 32 bytes of shadow space plus 8 alignment bytes are reserved.
- Both return paths release the reserved stack space.

## 8. Limitations

- The Assembly version has fixed paths and FPS, takes no arguments, and needs `output/` to exist.
- The Assembly version does not check the frames. With a gap in the numbering, it can produce a shortened video without reporting an error.
- Only the Python version checks the frame sizes before running FFmpeg.

## 9. Testing status

All four versions were tested on Windows with 60 generated 720x720 test frames. Each produced an H.264, `yuv420p`, 24 FPS video with 60 frames. On Linux, all four versions were also built and run. The Python version was tested with frames rendered by Blender 4.0.2.

## 10. Running in a container

The [`Dockerfile`](Dockerfile) installs Blender, FFmpeg, Python and GCC. Running the image renders the frames and creates the video.

```bash
docker build -t animation .
```

```bash
docker run --rm -v "$PWD/output:/app/output" animation
```

The video appears in `output/animation.mp4`. For a quicker, smaller render, set the number of frames and the size:

```bash
docker run --rm -e FRAMES=24 -e RES=240 -v "$PWD/output:/app/output" animation
```

- Rendering runs on the CPU. `EGL Error` messages in the log did not affect the result.
- The C, C++ and Assembly versions are built into the image as `make_video_c`, `make_video_cpp` and `make_video_asm`.
