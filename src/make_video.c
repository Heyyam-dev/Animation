/* Turns the PNG frames rendered by animation.py into an MP4 video.
 *
 *     make_video [--in renders] [--fps 24] [--out output/animation.mp4]
 *                [--preset veryfast]
 *
 * FFmpeg is started with an argument array (no shell): _spawnvp on Windows,
 * posix_spawnp elsewhere.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <direct.h>
#include <process.h>
#define make_dir(path) _mkdir(path)
#else
#include <spawn.h>
#include <sys/stat.h>
#include <sys/wait.h>
extern char **environ;
#define make_dir(path) mkdir(path, 0755)
#endif

#define MAX_FRAMES 9999
#define BUFFER_SIZE 1024
#define PNG_HEADER_SIZE 24

static const char *const PRESETS[] = {"ultrafast",
                                      "superfast",
                                      "veryfast",
                                      "faster",
                                      "fast",
                                      "medium",
                                      "slow",
                                      "slower",
                                      "veryslow",
                                      NULL};

static int fail(const char *message) {
    fprintf(stderr, "Error: %s\n", message);
    return 1;
}

static int is_valid_preset(const char *preset) {
    for (int i = 0; PRESETS[i] != NULL; i++) {
        if (strcmp(preset, PRESETS[i]) == 0)
            return 1;
    }
    return 0;
}

/* Reads the size of a PNG from its first 24 bytes (signature + IHDR).
 * Returns 1 on success, 0 if the file is missing or is not a PNG. */
static int read_png_size(const char *path, uint32_t *width, uint32_t *height) {
    static const unsigned char signature[8] = {0x89, 'P', 'N', 'G', 0x0D, 0x0A, 0x1A, 0x0A};
    unsigned char header[PNG_HEADER_SIZE];

    FILE *file = fopen(path, "rb");
    if (file == NULL)
        return 0;

    size_t got = fread(header, 1, sizeof header, file);
    fclose(file);

    if (got != sizeof header || memcmp(header, signature, sizeof signature) != 0)
        return 0;
    if (memcmp(header + 12, "IHDR", 4) != 0)
        return 0;

    *width = ((uint32_t)header[16] << 24) | ((uint32_t)header[17] << 16) |
             ((uint32_t)header[18] << 8) | (uint32_t)header[19];
    *height = ((uint32_t)header[20] << 24) | ((uint32_t)header[21] << 16) |
              ((uint32_t)header[22] << 8) | (uint32_t)header[23];
    return 1;
}

/* Checks the numbering and the frame sizes.
 * Returns the number of frames, or 0 after printing the reason. */
static int check_frames(const char *dir) {
    char path[BUFFER_SIZE];
    int count = 0;
    int last = 0;
    uint32_t first_width = 0, first_height = 0;

    for (int i = 1; i <= MAX_FRAMES; i++) {
        int length = snprintf(path, sizeof path, "%s/frame_%04d.png", dir, i);
        if (length < 0 || (size_t)length >= sizeof path) {
            fail("frame path is too long.");
            return 0;
        }

        FILE *file = fopen(path, "rb");
        if (file == NULL)
            continue;
        fclose(file);

        uint32_t width, height;
        if (!read_png_size(path, &width, &height)) {
            fprintf(stderr, "Error: %s is not a PNG file.\n", path);
            return 0;
        }
        if (count == 0) {
            first_width = width;
            first_height = height;
            if (width % 2 != 0 || height % 2 != 0) {
                fprintf(stderr,
                        "Error: width and height must be even, got %ux%u.\n",
                        (unsigned)width,
                        (unsigned)height);
                return 0;
            }
        } else if (width != first_width || height != first_height) {
            fprintf(stderr,
                    "Error: %s is %ux%u, expected %ux%u.\n",
                    path,
                    (unsigned)width,
                    (unsigned)height,
                    (unsigned)first_width,
                    (unsigned)first_height);
            return 0;
        }
        count++;
        last = i;
    }

    if (count == 0) {
        fail("no frames found.");
        return 0;
    }
    if (count != last) {
        fail("frame numbers have a gap.");
        return 0;
    }
    return count;
}

/* Creates every missing folder in front of the file name. */
static void create_parent_dirs(const char *file_path) {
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

/* Starts ffmpeg without a shell and waits for it. Returns its exit code. */
static int run_ffmpeg(char *const args[]) {
#ifdef _WIN32
    intptr_t result = _spawnvp(_P_WAIT, "ffmpeg", (const char *const *)args);
    return result == -1 ? -1 : (int)result;
#else
    pid_t pid;
    if (posix_spawnp(&pid, "ffmpeg", NULL, NULL, args, environ) != 0)
        return -1;
    int status;
    if (waitpid(pid, &status, 0) < 0)
        return -1;
    return WIFEXITED(status) ? WEXITSTATUS(status) : -1;
#endif
}

int main(int argc, char *argv[]) {
    const char *dir = "renders";
    const char *out = "output/animation.mp4";
    const char *preset = "veryfast";
    int fps = 24;

    for (int i = 1; i < argc; i += 2) {
        if (i + 1 >= argc)
            return fail("missing value for option.");
        if (strcmp(argv[i], "--in") == 0)
            dir = argv[i + 1];
        else if (strcmp(argv[i], "--out") == 0)
            out = argv[i + 1];
        else if (strcmp(argv[i], "--fps") == 0)
            fps = atoi(argv[i + 1]);
        else if (strcmp(argv[i], "--preset") == 0)
            preset = argv[i + 1];
        else
            return fail("unknown option.");
    }

    if (fps <= 0)
        return fail("FPS must be a positive number.");
    if (!is_valid_preset(preset))
        return fail("unknown preset.");

    int frames = check_frames(dir);
    if (frames == 0)
        return 1;

    char fps_text[16];
    char input_arg[BUFFER_SIZE];
    char output_arg[BUFFER_SIZE];
    int length;

    snprintf(fps_text, sizeof fps_text, "%d", fps);

    /* _spawnvp joins the arguments with spaces, so on Windows the paths
     * need their own quotes. posix_spawnp passes them as they are. */
#ifdef _WIN32
    length = snprintf(input_arg, sizeof input_arg, "\"%s/frame_%%04d.png\"", dir);
#else
    length = snprintf(input_arg, sizeof input_arg, "%s/frame_%%04d.png", dir);
#endif
    if (length < 0 || (size_t)length >= sizeof input_arg)
        return fail("input path is too long.");

#ifdef _WIN32
    length = snprintf(output_arg, sizeof output_arg, "\"%s\"", out);
#else
    length = snprintf(output_arg, sizeof output_arg, "%s", out);
#endif
    if (length < 0 || (size_t)length >= sizeof output_arg)
        return fail("output path is too long.");

    char *args[] = {"ffmpeg",
                    "-y",
                    "-framerate",
                    fps_text,
                    "-start_number",
                    "1",
                    "-i",
                    input_arg,
                    "-c:v",
                    "libx264",
                    "-preset",
                    (char *)preset,
                    "-pix_fmt",
                    "yuv420p",
                    output_arg,
                    NULL};

    create_parent_dirs(out);
    if (run_ffmpeg(args) != 0)
        return fail("video was not created.");

    printf("Video ready: %s (%d frames, %d FPS, preset %s)\n", out, frames, fps, preset);
    return 0;
}
