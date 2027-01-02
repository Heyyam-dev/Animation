# Style guide

Short rules for this repository. Tool settings live in [`.editorconfig`](../.editorconfig),
[`.clang-format`](../.clang-format) and [`pyproject.toml`](../pyproject.toml); this file explains
the choices that tools cannot enforce.

## 1. Language

- Code, comments, documentation and commit messages are written in English.
- Every message a program prints (errors, usage, progress) is in English, so the four converters
  behave the same way.
- `Plan/plan.md` is a private working note and may stay in Azerbaijani.

## 2. Formatting

| Item | Rule |
|------|------|
| Encoding | UTF-8, LF line endings |
| Indentation | 4 spaces, never tabs (Makefiles excepted) |
| Line length | 100 columns for code; Markdown is not wrapped |
| Whitespace | No trailing spaces, one newline at the end of a file |
| Python | Format with `black` |
| C / C++ | Format with `clang-format` |
| Assembly | Lowercase instructions, operands aligned by hand, one comment per logical block |

## 3. Naming

| Thing | Rule | Example |
|-------|------|---------|
| Files and folders | lowercase, words joined with `_` | `make_video.py` |
| Python functions and variables | `snake_case` | `find_frames` |
| Python constants | `UPPER_CASE` | `PNG_SIGNATURE` |
| C functions and variables | `snake_case` | `check_png_size` |
| C macros and constants | `UPPER_CASE` | `MAX_FRAMES` |
| C++ | same as C; types in `PascalCase` | `FrameList` |
| Assembly labels | `snake_case` | `build_command` |
| Command-line options | lowercase, words joined with `-` | `--preset` |

All four converters share the same options: `--in`, `--fps`, `--out`, and `--preset` where
supported. A new option must be added to every converter or documented as missing in the README.

## 4. Frame files

- Name: `frame_NNNN.png`, four digits, starting at `0001` (`frame_0001.png`).
- Numbers are consecutive; a gap is an error.
- All frames have the same size, and width and height are even (H.264 requirement).
- Default frame rate is 24 FPS.

## 5. Folders

| Folder | Contents | In Git |
|--------|----------|--------|
| `scripts/` | Python scripts (`animation.py`, `make_video.py`) | yes |
| `src/` | C, C++ and Assembly sources | yes |
| `docs/` | Documentation such as this file | yes |
| `images/` | Hand-made images: references and pictures used in docs | yes |
| `renders/` | Frames written by `animation.py` | no |
| `output/` | Finished videos | no |
| `build/` | Compiled programs | no |

`images/` and `renders/` are different on purpose: `images/` is input made by a person,
`renders/` is generated and can be deleted at any time.

## 6. Code habits

- Check input before starting FFmpeg and print a clear error with a non-zero exit code.
- Start FFmpeg with an argument list, never through a shell string.
- Keep functions short and do one thing; comment why, not what.
- No dead code or commented-out code in commits.

## 7. Commits

- One logical change per commit.
- Subject line in the imperative, at most 72 characters: `Add PNG size check to C converter`.
- Do not commit generated files (`renders/`, `output/`, `build/`, executables).
