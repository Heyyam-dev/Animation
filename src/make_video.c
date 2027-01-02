/* Turns the PNG frames rendered by animation.py into an MP4 video.
 *
 *     make_video [--in renders] [--fps 24] [--out output/animation.mp4]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <direct.h>
#define make_dir(path) _mkdir(path)
#else
#include <sys/stat.h>
#define make_dir(path) mkdir(path, 0755)
#endif

#define MAX_FRAMES 9999
#define BUFFER_SIZE 1024

static int fail(const char *message)
{
    fprintf(stderr, "Xeta: %s\n", message);
    return 1;
}

/* The path goes into a shell command, so reject characters that stay
 * special inside double quotes. */
static int is_safe(const char *path)
{
    return strpbrk(path, "\"%$`") == NULL;
}

/* Returns the number of frames, or 0 if there are none or the numbering has a gap. */
static int count_frames(const char *dir)
{
    char path[BUFFER_SIZE];
    int count = 0;
    int last = 0;

    for (int i = 1; i <= MAX_FRAMES; i++) {
        int length = snprintf(path, sizeof path, "%s/frame_%04d.png", dir, i);
        if (length < 0 || (size_t)length >= sizeof path)
            return 0;

        FILE *file = fopen(path, "rb");
        if (file != NULL) {
            fclose(file);
            count++;
            last = i;
        }
    }
    return count == last ? count : 0;
}

/* Creates every missing folder in front of the file name. */
static void create_parent_dirs(const char *file_path)
{
    char path[BUFFER_SIZE];
    snprintf(path, sizeof path, "%s", file_path);

    for (char *p = path + 1; *p != '\0'; p++) {
        if (*p == '/' || *p == '\\') {
            char separator = *p;
            *p = '\0';
            make_dir(path); /* fails harmlessly if the folder exists */
            *p = separator;
        }
    }
}

int main(int argc, char *argv[])
{
    const char *dir = "renders";
    const char *out = "output/animation.mp4";
    int fps = 24;

    for (int i = 1; i < argc; i += 2) {
        if (i + 1 >= argc)
            return fail("arqumentin deyeri yoxdur.");
        if (strcmp(argv[i], "--in") == 0)
            dir = argv[i + 1];
        else if (strcmp(argv[i], "--out") == 0)
            out = argv[i + 1];
        else if (strcmp(argv[i], "--fps") == 0)
            fps = atoi(argv[i + 1]);
        else
            return fail("namelum arqument.");
    }

    if (fps <= 0)
        return fail("FPS musbet eded olmalidir.");
    if (!is_safe(dir) || !is_safe(out))
        return fail("yolda icaze verilmeyen simvol var.");

    int frames = count_frames(dir);
    if (frames == 0)
        return fail("kadr tapilmadi ve ya nomrelerde bosluq var.");

    char cmd[BUFFER_SIZE];
    int length = snprintf(cmd, sizeof cmd,
        "ffmpeg -y -framerate %d -start_number 1 -i \"%s/frame_%%04d.png\" "
        "-c:v libx264 -pix_fmt yuv420p \"%s\"",
        fps, dir, out);
    if (length < 0 || (size_t)length >= sizeof cmd)
        return fail("emr cox uzundur.");

    create_parent_dirs(out);
    if (system(cmd) != 0)
        return fail("video yaradilmadi.");

    printf("Video hazirdir: %s (%d kadr, %d FPS)\n", out, frames, fps);
    return 0;
}
