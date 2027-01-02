; Runs FFmpeg on the rendered frames (x86-64, NASM; Linux and Windows).
; The paths and the FPS are fixed, and output/ must already exist.
;
; Linux:
;     nasm -f elf64 src/make_video.asm -o make_video.o
;     gcc make_video.o -o make_video_asm
; Windows:
;     nasm -f win64 src/make_video.asm -o make_video.obj
;     gcc make_video.obj -o make_video_asm.exe

default rel
global main
extern system
extern puts

; The two systems use different calling conventions.
%ifidn __OUTPUT_FORMAT__, win64
    %define ARG1 rcx                ; 1st argument register
    %define STACK 40                ; 32 bytes shadow space + 8 bytes alignment
    %define CALL_C(name) call name
%else
    %define ARG1 rdi
    %define STACK 8                 ; 8 bytes alignment
    %define CALL_C(name) call name wrt ..plt
    section .note.GNU-stack noalloc noexec nowrite progbits
%endif

section .data
    cmd db "ffmpeg -y -framerate 24 -start_number 1 -i renders/frame_%04d.png "
        db "-c:v libx264 -pix_fmt yuv420p output/animation.mp4", 0
    err db "Xeta: video yaradilmadi.", 0

section .text
main:
    sub rsp, STACK
    lea ARG1, [cmd]
    CALL_C(system)
    test eax, eax
    jnz .fail
    xor eax, eax
    jmp .done
.fail:
    lea ARG1, [err]
    CALL_C(puts)
    mov eax, 1
.done:
    add rsp, STACK
    ret
