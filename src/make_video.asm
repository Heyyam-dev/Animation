; Runs FFmpeg on the rendered frames (x86-64 Windows, NASM).
; The paths, the FPS and the preset are fixed. Before FFmpeg starts, frames
; 1..9999 are probed with fopen: there must be at least one frame and the
; numbering must have no gaps. output/ is created if it is missing.
;
;     nasm -f win64 src/make_video.asm -o make_video.obj
;     gcc make_video.obj -o make_video.exe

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
    err    db "Error: video was not created.", 0

section .bss
    path   resb 64

section .text
main:
    push rbx
    push rsi
    push rdi                ; 3 pushes keep RSP 16-byte aligned
    sub rsp, 32             ; shadow space
    mov ebx, 1              ; current frame number
    xor esi, esi            ; number of frames found
    xor edi, edi            ; number of the last frame found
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

    test esi, esi           ; no frames
    jz .fail
    cmp esi, edi            ; gap in the numbering
    jne .fail

    lea rcx, [outdir]
    call _mkdir             ; error (folder exists) is ignored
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
