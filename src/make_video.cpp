// Turns the PNG frames rendered by animation.py into an MP4 video.
//
//     make_video [--in renders] [--fps 24] [--out output/animation.mp4]
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <iostream>
#include <regex>
#include <string>
#include <system_error>
#include <utility>
#include <vector>

namespace fs = std::filesystem;

class FrameCollector {
  public:
    explicit FrameCollector(fs::path directory) : directory_(std::move(directory)) {
    }

    // Returns the frame files sorted by name; empty if the folder is missing.
    std::vector<fs::path> collect() const {
        static const std::regex name("frame_[0-9]{4}\\.png");
        std::vector<fs::path> frames;
        std::error_code error;

        for (const auto &entry : fs::directory_iterator(directory_, error)) {
            if (std::regex_match(entry.path().filename().string(), name))
                frames.push_back(entry.path());
        }
        std::sort(frames.begin(), frames.end());
        return frames;
    }

    // True if the frames are numbered 1..N without gaps.
    static bool isSequential(const std::vector<fs::path> &frames) {
        for (std::size_t i = 0; i < frames.size(); ++i) {
            char expected[32];
            std::snprintf(expected, sizeof expected, "frame_%04zu.png", i + 1);
            if (frames[i].filename() != expected)
                return false;
        }
        return true;
    }

  private:
    fs::path directory_;
};

class VideoEncoder {
  public:
    VideoEncoder(fs::path frames, int fps, fs::path output)
        : frames_(std::move(frames)), fps_(fps), output_(std::move(output)) {
    }

    std::string buildCommand() const {
        return "ffmpeg -y -framerate " + std::to_string(fps_) + " -start_number 1 -i \"" +
               (frames_ / "frame_%04d.png").string() + "\" -c:v libx264 -pix_fmt yuv420p \"" +
               output_.string() + "\"";
    }

    bool encode() const {
        if (output_.has_parent_path()) {
            std::error_code error;
            fs::create_directories(output_.parent_path(), error);
            if (error)
                return false;
        }
        return std::system(buildCommand().c_str()) == 0;
    }

  private:
    fs::path frames_;
    int fps_;
    fs::path output_;
};

namespace {

int fail(const std::string &message) {
    std::cerr << "Error: " << message << '\n';
    return 1;
}

// The path goes into a shell command, so reject characters that stay
// special inside double quotes.
bool isSafe(const std::string &path) {
    return path.find_first_of("\"%$`") == std::string::npos;
}

} // namespace

int main(int argc, char *argv[]) {
    std::string directory = "renders";
    std::string output = "output/animation.mp4";
    int fps = 24;

    for (int i = 1; i < argc; i += 2) {
        if (i + 1 >= argc)
            return fail("missing value for option.");
        const std::string option = argv[i];
        if (option == "--in")
            directory = argv[i + 1];
        else if (option == "--out")
            output = argv[i + 1];
        else if (option == "--fps")
            fps = std::atoi(argv[i + 1]);
        else
            return fail("unknown option.");
    }

    if (fps <= 0)
        return fail("FPS must be a positive number.");
    if (!isSafe(directory) || !isSafe(output))
        return fail("path contains a character that is not allowed.");

    const auto frames = FrameCollector(directory).collect();
    if (frames.empty())
        return fail("no frames found.");
    if (!FrameCollector::isSequential(frames))
        return fail("frame numbers have a gap.");

    if (!VideoEncoder(directory, fps, output).encode())
        return fail("video was not created.");

    std::cout << "Video ready: " << output << " (" << frames.size() << " frames, " << fps
              << " FPS)\n";
    return 0;
}
