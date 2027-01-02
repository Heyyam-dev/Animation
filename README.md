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
| `docs/` | [`STYLE.md`](docs/STYLE.md): formatting, naming and language rules |

## 2. Common rules

**Requirements**

| Version | Needs |
|---------|-------|
| All | FFmpeg, available on `PATH` |
| Python | Python 3 |
| C | GCC with C11 |
| C++ | G++ with C++17 |
| Assembly | NASM and MinGW-w64 GCC (Windows only) |

**Input frames**

- PNG files in `renders/`, written by `scripts/animation.py`.
- Sequential four-digit names: `frame_0001.png`, `frame_0002.png`, ...
- No gaps in the numbering. A gap would cut the video short.
- One size for all frames, with an even width and height (H.264 requires it), for example 720x720.

**Output**

- `output/animation.mp4`: MP4, `libx264` codec, `yuv420p` pixel format.
- 24 FPS by default (60 frames = 2.5 seconds).

**FFmpeg command**

Python and C++ run this command:

```bash
ffmpeg -y -framerate 24 -start_number 1 -i renders/frame_%04d.png -c:v libx264 -pix_fmt yuv420p output/animation.mp4
```

C and Assembly add `-preset` after `-c:v libx264`. C takes the value from `--preset` (default `veryfast`). Assembly always uses `veryfast`.

Run every command in this file from the repository root.

## 3. Comparison

All flowcharts below use the same step numbers.

| Step | Python | C | C++ | Assembly |
|------|--------|---|-----|----------|
| 1. Arguments | `argparse` | `argv` loop | `argv` loop | none (fixed values) |
| 2. Settings check | FPS, FFmpeg present | FPS, preset | FPS, safe paths | none |
| 3. Frame check | gaps, PNG header, size | gaps, PNG header, size | gaps | gaps (`fopen` loop) |
| 4. Preparation | folder, argument list | folder, argument array | folder, command string | `_mkdir`, command in `.data` |
| 5. Run FFmpeg | `subprocess.run` | `_spawnvp` / `posix_spawnp` | `std::system` | `system` |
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
    A([Start]) --> S1["1 · Read arguments<br/>--in, --fps, --out, --preset"]
    S1 --> S2{"2 · FPS positive and<br/>preset in the list?"}
    S2 -- Yes --> S3{"3 · Frames present,<br/>no gaps?"}
    S3 -- Yes --> S3b{"3 · PNG header valid,<br/>same even size?"}
    S3b -- Yes --> S4["4 · Create the output folder<br/>and build the argv array"]
    S4 --> S5["5 · _spawnvp(_P_WAIT, ffmpeg, argv)"]
    S5 --> S6{"6 · Result 0?"}
    S6 -- Yes --> OK([return 0])
    S1 -- Bad argument --> X([Print to stderr, return 1])
    S2 -- No --> X
    S3 -- No --> X
    S3b -- No --> X
    S4 -- Path too long --> X
    S6 -- No --> X

    classDef terminal fill:#1f6feb,stroke:#0b3d91,color:#ffffff
    classDef step fill:#eef2f7,stroke:#57606a,color:#1f2328
    classDef check fill:#fff3c4,stroke:#9a6700,color:#1f2328
    classDef fail fill:#cf222e,stroke:#82071e,color:#ffffff
    class A,OK terminal
    class S1,S4,S5 step
    class S2,S3,S3b,S6 check
    class X fail
```

**Build and run**

```bash
gcc -std=c11 -Wall -Wextra src/make_video.c -o make_video_c
./make_video_c --in renders --fps 24 --out output/animation.mp4 --preset veryfast
```

**The `--preset` argument**

- Default: `veryfast`.
- Allowed values: `ultrafast`, `superfast`, `veryfast`, `faster`, `fast`, `medium`, `slow`, `slower`, `veryslow`.
- Passed to FFmpeg as `-preset <value>`. Any other value is rejected.
- On 60 test frames (720x720), `veryfast` took about 0.7 s and `medium` 1.2–1.3 s.

**Frame size check**

The program reads only the first 24 bytes of each PNG file and does not open the image:

| Bytes | Contents |
|-------|----------|
| 0–7 | PNG signature: `89 50 4E 47 0D 0A 1A 0A` |
| 8–15 | Length and name of the `IHDR` chunk |
| 16–19 | Width (big-endian) |
| 20–23 | Height (big-endian) |

- The first frame's size is the reference. Every other frame must match it.
- The width and height must be even.

**Starting FFmpeg**

The command does not go through a shell: `system()` is replaced by an argument array.

```c
char *args[] = {
    "ffmpeg", "-y", "-framerate", fps_text, "-start_number", "1",
    "-i", input_arg, "-c:v", "libx264", "-preset", preset,
    "-pix_fmt", "yuv420p", output_arg, NULL
};
intptr_t result = _spawnvp(_P_WAIT, "ffmpeg", args);
```

- On Windows, `_spawnvp` (from `<process.h>`) joins the arguments with spaces, so `input_arg` and `output_arg` are wrapped in double quotes.
- On other systems, `posix_spawnp` is used and no quotes are added. This path has not been tested yet.

**Notes**

- Strings are built with `snprintf`, not `sprintf`.
- Every opened file is closed with `fclose`.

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
- `std::system` goes through the shell, so paths containing `"`, `%`, `$` or a backtick are rejected.

## 7. Assembly

**File:** [`src/make_video.asm`](src/make_video.asm) (x86-64, Windows, NASM syntax)

The program does not encode video. It probes the frames, then runs the FFmpeg command with the C library function `system`.

```mermaid
flowchart TD
    A([main]) --> P1["Prepare the stack<br/>push rbx, rsi, rdi<br/>sub rsp, 32"]
    P1 --> P2["EBX = 1, ESI = 0, EDI = 0"]
    P2 --> S3a["3 · snprintf builds the frame path"]
    S3a --> S3b{"fopen succeeds?"}
    S3b -- Yes --> S3c["fclose<br/>ESI = ESI + 1, EDI = EBX"]
    S3b -- No --> S3d["EBX = EBX + 1"]
    S3c --> S3d
    S3d --> S3e{"EBX <= 9999?"}
    S3e -- Yes --> S3a
    S3e -- No --> S3f{"ESI > 0 and<br/>ESI = EDI?"}
    S3f -- Yes --> S4["4 · _mkdir(output)"]
    S4 --> S5["5 · system(cmd)"]
    S5 --> S6{"6 · EAX = 0?"}
    S6 -- Yes --> OK([EAX = 0, return])
    S3f -- No --> X([puts error, EAX = 1, return])
    S6 -- No --> X

    classDef terminal fill:#1f6feb,stroke:#0b3d91,color:#ffffff
    classDef step fill:#eef2f7,stroke:#57606a,color:#1f2328
    classDef check fill:#fff3c4,stroke:#9a6700,color:#1f2328
    classDef fail fill:#cf222e,stroke:#82071e,color:#ffffff
    class A,OK terminal
    class P1,P2,S3a,S3c,S3d,S4,S5 step
    class S3b,S3e,S3f,S6 check
    class X fail
```

**Frame check**

Every number from 1 to 9999 is tried with `fopen`:

| Register | Contents |
|----------|----------|
| `EBX` | Current frame number |
| `ESI` | Number of frames found |
| `EDI` | Number of the last frame found |

- `ESI = 0` means there are no frames.
- `ESI != EDI` means the numbering has a gap.
- In both cases FFmpeg is not started.

**The `output/` folder**

`_mkdir("output")` is called before `system`. If the folder already exists, `_mkdir` returns an error, which is ignored.

**The `-preset veryfast` option**

It follows `-c:v libx264` in the `cmd` string. The value is fixed, because the Assembly version takes no arguments.

**Memory sections**

| Section | Contents |
|---------|----------|
| `.data` | The FFmpeg command, the path format, the folder name and the error message (zero-terminated strings) |
| `.bss` | A 64-byte buffer for the frame path |
| `.text` | The `main` function |

**Build and run**

```bash
nasm -f win64 src/make_video.asm -o make_video.obj
gcc make_video.obj -o make_video_asm
./make_video_asm
```

**Notes**

- Windows x64 passes arguments in `RCX`, `RDX`, `R8` and `R9`.
- Before a call, 32 bytes of shadow space are reserved and `RSP` is aligned to 16 bytes. The three `push` instructions do the alignment.
- `RBX`, `RSI` and `RDI` are restored before `ret`.
- The skeleton is Windows-only. Linux uses different registers.

## 8. Limitations

- The Assembly version has fixed paths, FPS and preset, and takes no arguments.
- The Assembly version checks only that the frames exist and are numbered without gaps. It does not check their size.
- The C++ version does not check the frame size.
- Only Python and C check the frame size before running FFmpeg.
- The `posix_spawnp` path in the C version has not been tested.

## 9. Testing status

All four versions were tested on Windows with 60 generated 720x720 test frames. Each produced an H.264, `yuv420p`, 24 FPS video with 60 frames.

The C and Assembly versions were tested again after the latest changes. The C version rejects a gap in the numbering, an odd size, frames of different sizes, an unknown preset and a missing folder. The Assembly version refuses to run on a gap or on missing frames, and creates `output/` when it does not exist.

None of the versions has been tested with frames rendered by Blender yet.
