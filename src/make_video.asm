; Runs FFmpeg on the rendered frames (x86-64 Windows, NASM).
; The paths and the FPS are fixed, and output/ must already exist.
;
;     nasm -f win64 src/make_video.asm -o make_video.obj
;     gcc make_video.obj -o make_video.exe

default rel
global main
extern system
extern puts

section .data
    cmd db "ffmpeg -y -framerate 24 -start_number 1 -i renders/frame_%04d.png "
        db "-c:v libx264 -pix_fmt yuv420p output/animation.mp4", 0
    err db "Xeta: video yaradilmadi.", 0

section .text
main:
    sub rsp, 40             ; 32 bytes shadow space + 8 bytes alignment
    lea rcx, [cmd]          ; 1st argument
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
