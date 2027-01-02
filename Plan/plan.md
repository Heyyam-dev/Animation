# Blender şəkillərini videoya çevirmək planı

## Ümumi qaydalar

1. Kadrlar PNG formatında `renders/` qovluğuna yazılır (`scripts/animation.py`).
2. Kadr adları ardıcıl və 4 rəqəmli olur: `frame_0001.png`, `frame_0002.png`, ...
3. Kadrlar arasında nömrə buraxılmır, əks halda video yarımçıq qalır.
4. Bütün kadrların ölçüsü eynidir. H.264 üçün en və hündürlük cüt ədəd olmalıdır (məsələn, 720x720).
5. Kadr sürəti: 24 FPS (60 kadr = 2.5 saniyə).
6. Video formatı: MP4, kodek `libx264`, piksel formatı `yuv420p`.
7. Çevirmə üçün FFmpeg quraşdırılmalı və `PATH`-ə əlavə edilməlidir.
8. Nəticə `output/animation.mp4` faylına yazılır. `renders/` və `output/` Git-ə əlavə edilmir.

## Ümumi sxem

```mermaid
flowchart LR
    A[animation.py] -->|Blender render| B[renders/frame_0001.png ...]
    B --> C{Çevirici}
    C --> P[Python]
    C --> D[C]
    C --> E[C++]
    C --> S[Assembly]
    S --> F
    P --> F[FFmpeg]
    D --> F
    E --> F
    F --> G[output/animation.mp4]
```

Bütün dillər eyni FFmpeg əmrini işə salır:

```bash
ffmpeg -y -framerate 24 -start_number 1 -i renders/frame_%04d.png -c:v libx264 -pix_fmt yuv420p output/animation.mp4
```

## Python sxemi

Fayl: `scripts/make_video.py`

```mermaid
flowchart TD
    A[Başla] --> B[Arqumentləri oxu: qovluq, FPS, çıxış faylı]
    B --> C{FFmpeg var?<br/>shutil.which}
    C -- Xeyr --> X[Xəta mesajı və çıxış]
    C -- Bəli --> D[Kadrları tap: pathlib.glob]
    D --> E{Kadrlar var və ardıcıldır?}
    E -- Xeyr --> X
    E -- Bəli --> F[output qovluğunu yarat]
    F --> G[subprocess.run ilə FFmpeg-i işə sal]
    G --> H{Qaytarılan kod 0-dır?}
    H -- Xeyr --> X
    H -- Bəli --> I[Video hazırdır]
```

İşə salmaq:

```bash
python scripts/make_video.py --in renders --fps 24 --out output/animation.mp4
```

## C sxemi

Fayl: `src/make_video.c`

```mermaid
flowchart TD
    A["main(argc, argv)"] --> B[Arqumentləri yoxla]
    B --> C["Kadrları yoxla: snprintf + fopen"]
    C --> D{Ən azı 1 kadr var?}
    D -- Xeyr --> X["fprintf(stderr) və return 1"]
    D -- Bəli --> E["snprintf ilə FFmpeg əmrini qur"]
    E --> F{Əmr buferə sığdı?}
    F -- Xeyr --> X
    F -- Bəli --> G["system(cmd)"]
    G --> H{Nəticə 0-dır?}
    H -- Xeyr --> X
    H -- Bəli --> I[return 0]
```

C qaydaları:

- Sətirlər üçün `sprintf` yox, `snprintf` istifadə olunur.
- Açılan hər fayl `fclose` ilə bağlanır.
- Fayl yolları əmrdə dırnaq içinə alınır.
- `system()` əmri shell vasitəsilə işləyir, ona görə kənardan gələn yoxlanılmamış yol ötürülmür.

Kompilyasiya:

```bash
gcc -std=c11 -Wall -Wextra src/make_video.c -o make_video
```

## C++ sxemi

Fayl: `src/make_video.cpp`

```mermaid
classDiagram
    class FrameCollector {
        -path directory
        +collect() vector~path~
        +isSequential() bool
    }
    class VideoEncoder {
        -int fps
        -path output
        +buildCommand() string
        +encode() bool
    }
    class Main {
        +main(argc, argv) int
    }
    Main --> FrameCollector : kadrları yoxlayır
    Main --> VideoEncoder : videonu yaradır
```

```mermaid
flowchart TD
    A[Başla] --> B[Arqumentləri oxu]
    B --> C["FrameCollector: std::filesystem ilə kadrları tap"]
    C --> D{Kadrlar ardıcıldır?}
    D -- Xeyr --> X[std::cerr və çıxış]
    D -- Bəli --> E["VideoEncoder: əmri qur"]
    E --> F["std::system"]
    F --> G{Uğurludur?}
    G -- Xeyr --> X
    G -- Bəli --> H[Video hazırdır]
```

C++ qaydaları:

- Standart: C++17 (`std::filesystem` üçün).
- Yollar üçün `std::filesystem::path`, siyahılar üçün `std::vector` istifadə olunur.
- `new` / `delete` əvəzinə standart konteynerlər işlədilir.

Kompilyasiya:

```bash
g++ -std=c++17 -Wall -Wextra src/make_video.cpp -o make_video
```

## Assembly sxemi

Fayl: `src/make_video.asm` (x86-64, Linux və Windows, NASM sintaksisi). Aşağıdakı sxem və skelet Windows variantını göstərir; Linux-da arqument `RDI`-də ötürülür və `sub rsp, 8` istifadə olunur.

Assembly videonu özü kodlaşdırmır: C kitabxanasının `system` funksiyası ilə FFmpeg əmrini işə salır.

```mermaid
flowchart TD
    A[main] --> B["Stack hazırla: sub rsp, 40"]
    B --> C["RCX = əmr sətrinin ünvanı (lea)"]
    C --> D[call system]
    D --> E{"EAX = 0?<br/>test eax, eax"}
    E -- Xeyr --> X["RCX = xəta mesajı, call puts, EAX = 1"]
    E -- Bəli --> F["EAX = 0 (xor eax, eax)"]
    X --> G["add rsp, 40 və ret"]
    F --> G
```

Yaddaş bölmələri:

| Bölmə | Məzmun |
|-------|--------|
| `.data` | FFmpeg əmri və xəta mesajı (0 ilə bitən sətirlər) |
| `.text` | `main` funksiyası |

Kod skeleti:

```nasm
default rel
global main
extern system
extern puts

section .data
    cmd db "ffmpeg -y -framerate 24 -start_number 1 -i renders/frame_%04d.png "
        db "-c:v libx264 -pix_fmt yuv420p output/animation.mp4", 0
    err db "Video yaradilmadi", 0

section .text
main:
    sub rsp, 40             ; 32 bayt shadow space + 8 bayt hizalama
    lea rcx, [cmd]          ; 1-ci arqument
    call system
    test eax, eax
    jnz .fail
    xor eax, eax
    jmp .done
.fail:
    lea rcx, [err]
    call puts
    mov eax, 1
.done:
    add rsp, 40
    ret
```

Assembly qaydaları:

- Windows x64 çağırış qaydası: arqumentlər `RCX`, `RDX`, `R8`, `R9` registrlərində ötürülür.
- Funksiya çağırmazdan əvvəl 32 bayt shadow space ayrılır və `RSP` 16 bayta hizalanır.
- Sətirlər `0` baytı ilə bitir.
- `output/` qovluğu əvvəlcədən yaradılmalıdır.
- Bu skelet yalnız Windows üçündür. Hər iki sistemi dəstəkləyən kod `src/make_video.asm` faylındadır.

Kompilyasiya (NASM və MinGW-w64 gcc lazımdır):

```bash
nasm -f win64 src/make_video.asm -o make_video.obj
gcc make_video.obj -o make_video.exe
```

## Görüləcək işlər

- [x] `scripts/make_video.py` yazmaq
- [x] `src/make_video.c` yazmaq
- [x] `src/make_video.cpp` yazmaq
- [x] `src/make_video.asm` yazmaq
- [x] `.gitignore`-a `renders/` və `output/` əlavə etmək
- [ ] Videonu yoxlamaq
