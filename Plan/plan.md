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

Bütün dillər eyni FFmpeg əmrini işə salır (C versiyası əlavə olaraq `-preset` ötürür):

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
    A["main(argc, argv)"] --> B["1. Arqumentləri oxu: --in, --fps, --out, --preset"]
    B --> C{"2. FPS müsbət və<br/>preset siyahıdadır?"}
    C -- Xeyr --> X["fprintf(stderr) və return 1"]
    C -- Bəli --> D["3. Kadrları yoxla: snprintf + fopen"]
    D --> E{"Kadr var və<br/>boşluq yoxdur?"}
    E -- Xeyr --> X
    E -- Bəli --> F["4. Hər kadrın PNG başlığını oxu: fread, 24 bayt"]
    F --> G{"PNG-dir, ölçülər eynidir,<br/>en və hündürlük cütdür?"}
    G -- Xeyr --> X
    G -- Bəli --> H["5. output qovluğunu yarat<br/>və argv massivini qur"]
    H --> I["6. _spawnvp(_P_WAIT, &quot;ffmpeg&quot;, argv)"]
    I --> J{"Nəticə 0-dır?"}
    J -- Xeyr --> X
    J -- Bəli --> K[return 0]
```

### `--preset` arqumenti

- Standart dəyər: `veryfast`.
- İcazə verilən dəyərlər: `ultrafast`, `superfast`, `veryfast`, `faster`, `fast`, `medium`, `slow`, `slower`, `veryslow`.
- FFmpeg-ə `-preset <dəyər>` kimi ötürülür.
- 60 test kadrında (720x720) `veryfast` təxminən 0.7 s, `medium` isə 1.2–1.3 s çəkib.

### Kadr ölçüsünün yoxlanması

PNG faylının ilk 24 baytı oxunur, şəkil açılmır:

| Bayt | Məzmun |
|------|--------|
| 0–7 | PNG imzası: `89 50 4E 47 0D 0A 1A 0A` |
| 8–15 | `IHDR` blokunun uzunluğu və adı |
| 16–19 | En (big-endian) |
| 20–23 | Hündürlük (big-endian) |

- İlk kadrın ölçüsü nümunə götürülür, qalan kadrlar onunla müqayisə edilir.
- En və hündürlük cüt ədəd olmalıdır.

### FFmpeg-in işə salınması

`system()` əvəzinə `_spawnvp` (`<process.h>`) istifadə olunur: əmr shell-dən keçmir.

```c
const char *args[] = {
    "ffmpeg", "-y", "-framerate", fps_text, "-start_number", "1",
    "-i", input_arg, "-c:v", "libx264", "-preset", preset,
    "-pix_fmt", "yuv420p", output_arg, NULL
};
intptr_t result = _spawnvp(_P_WAIT, "ffmpeg", args);
```

- Windows-da `_spawnvp` arqumentləri boşluqla birləşdirir, ona görə yollar (`input_arg`, `output_arg`) dırnaq içinə alınmalıdır.
- `_spawnvp` yalnız Windows üçündür. Linux-da `posix_spawnp` istifadə olunur (orada dırnaq əlavə edilmir).

C qaydaları:

- Sətirlər üçün `sprintf` yox, `snprintf` istifadə olunur.
- Açılan hər fayl `fclose` ilə bağlanır.
- FFmpeg `system()` ilə deyil, arqument massivi ilə işə salınır.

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

Fayl: `src/make_video.asm` (x86-64, Windows, NASM sintaksisi)

Assembly videonu özü kodlaşdırmır: C kitabxanasının `system` funksiyası ilə FFmpeg əmrini işə salır.

```mermaid
flowchart TD
    A[main] --> B["1. Stack hazırla:<br/>push rbx, rsi, rdi və sub rsp, 32"]
    B --> C["2. EBX = 1 (kadr nömrəsi)<br/>ESI = 0 (say), EDI = 0 (sonuncu)"]
    C --> D["3. snprintf ilə kadr yolunu qur"]
    D --> E{"fopen uğurludur?"}
    E -- Bəli --> F["fclose, ESI = ESI + 1, EDI = EBX"]
    E -- Xeyr --> G["EBX = EBX + 1"]
    F --> G
    G --> H{"EBX <= 9999?"}
    H -- Bəli --> D
    H -- Xeyr --> I{"4. ESI > 0 və<br/>ESI = EDI?"}
    I -- Xeyr --> X["puts(xəta mesajı), EAX = 1"]
    I -- Bəli --> J["5. _mkdir(&quot;output&quot;)"]
    J --> K["6. system(cmd)"]
    K --> L{"EAX = 0?"}
    L -- Xeyr --> X
    L -- Bəli --> M["EAX = 0"]
    X --> N["add rsp, 32, pop rdi, rsi, rbx, ret"]
    M --> N
```

### `-preset veryfast`

`cmd` sətrinə `-c:v libx264`-dən sonra `-preset veryfast` əlavə olunur. Dəyər sabitdir, çünki Assembly versiyası arqument qəbul etmir.

### `output/` qovluğu

`system`-dən əvvəl `_mkdir("output")` çağırılır. Qovluq artıq varsa, funksiya xəta qaytarır, bu xəta nəzərə alınmır.

### Kadr yoxlaması

1-dən 9999-a qədər hər nömrə `fopen` ilə yoxlanılır:

| Registr | Məzmun |
|---------|--------|
| `EBX` | Cari kadr nömrəsi |
| `ESI` | Tapılan kadrların sayı |
| `EDI` | Tapılan sonuncu kadrın nömrəsi |

`ESI = 0` olarsa, kadr yoxdur. `ESI != EDI` olarsa, nömrələrdə boşluq var. Hər iki halda FFmpeg işə salınmır.

Yaddaş bölmələri:

| Bölmə | Məzmun |
|-------|--------|
| `.data` | FFmpeg əmri, yol formatı, qovluq adı və xəta mesajı (0 ilə bitən sətirlər) |
| `.bss` | Kadr yolu üçün 64 baytlıq bufer |
| `.text` | `main` funksiyası |

Kod skeleti:

```nasm
default rel
global main
extern snprintf
extern fopen
extern fclose
extern _mkdir
extern system
extern puts

section .data
    cmd    db "ffmpeg -y -framerate 24 -start_number 1 -i renders/frame_%04d.png "
           db "-c:v libx264 -preset veryfast -pix_fmt yuv420p output/animation.mp4", 0
    format db "renders/frame_%04d.png", 0
    mode   db "rb", 0
    outdir db "output", 0
    err    db "Xeta: video yaradilmadi.", 0

section .bss
    path   resb 64

section .text
main:
    push rbx
    push rsi
    push rdi                ; 3 push RSP-ni 16 bayta hizalayir
    sub rsp, 32             ; shadow space
    mov ebx, 1
    xor esi, esi
    xor edi, edi
.next:
    lea rcx, [path]
    mov edx, 64
    lea r8, [format]
    mov r9d, ebx
    call snprintf
    lea rcx, [path]
    lea rdx, [mode]
    call fopen
    test rax, rax
    jz .skip
    mov rcx, rax
    call fclose
    inc esi
    mov edi, ebx
.skip:
    inc ebx
    cmp ebx, 9999
    jle .next

    test esi, esi
    jz .fail
    cmp esi, edi
    jne .fail

    lea rcx, [outdir]
    call _mkdir
    lea rcx, [cmd]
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
    add rsp, 32
    pop rdi
    pop rsi
    pop rbx
    ret
```

Assembly qaydaları:

- Windows x64 çağırış qaydası: arqumentlər `RCX`, `RDX`, `R8`, `R9` registrlərində ötürülür.
- Funksiya çağırmazdan əvvəl 32 bayt shadow space ayrılır və `RSP` 16 bayta hizalanır.
- `RBX`, `RSI`, `RDI` funksiyanın sonunda əvvəlki qiymətinə qaytarılır.
- Sətirlər `0` baytı ilə bitir.
- Bu skelet yalnız Windows üçündür (Linux-da registrlər fərqlidir).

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
- [x] C: `--preset` arqumentini əlavə etmək (standart: `veryfast`)
- [x] C: kadr ölçülərini PNG başlığından yoxlamaq
- [x] C: `system()` əvəzinə `_spawnvp` istifadə etmək
- [x] Assembly: `cmd` sətrinə `-preset veryfast` əlavə etmək
- [x] Assembly: `system`-dən əvvəl `_mkdir("output")` çağırmaq
- [x] Assembly: kadrları `fopen` dövrü ilə yoxlamaq
- [ ] Videonu yoxlamaq
