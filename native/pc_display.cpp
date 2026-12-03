#include "pc_display.hpp"

#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

#include <algorithm>

namespace castaway::display {
namespace {

bool starts_character(char value) { return (static_cast<unsigned char>(value) & 0xc0) != 0x80; }

class FontMask {
public:
    FontMask() : dc_(CreateCompatibleDC(nullptr)) {}
    ~FontMask() {
        if (!dc_) return;
        if (previous_font_) SelectObject(dc_, previous_font_);
        if (previous_bitmap_) SelectObject(dc_, previous_bitmap_);
        if (font_) DeleteObject(font_);
        if (bitmap_) DeleteObject(bitmap_);
        DeleteDC(dc_);
    }

    bool render(const std::wstring &text, int width, int height, int cell_width, int text_height) {
        if (!dc_) return false;
        if (width > width_ || height > height_) {
            BITMAPINFO info{};
            info.bmiHeader.biSize = sizeof info.bmiHeader;
            info.bmiHeader.biWidth = std::max(width, width_);
            info.bmiHeader.biHeight = -std::max(height, height_);
            info.bmiHeader.biPlanes = 1;
            info.bmiHeader.biBitCount = 32;
            void *storage = nullptr;
            auto next = CreateDIBSection(dc_, &info, DIB_RGB_COLORS, &storage, nullptr, 0);
            if (!next) return false;
            const auto old = SelectObject(dc_, next);
            if (bitmap_) DeleteObject(bitmap_);
            else previous_bitmap_ = old;
            bitmap_ = next;
            pixels_ = static_cast<const std::uint32_t *>(storage);
            width_ = info.bmiHeader.biWidth;
            height_ = -info.bmiHeader.biHeight;
        }
        if (text_height != text_height_ || cell_width != cell_width_) {
            const auto next = CreateFontW(-text_height, cell_width, 0, 0, FW_NORMAL, FALSE, FALSE, FALSE,
                                          DEFAULT_CHARSET, OUT_DEFAULT_PRECIS, CLIP_DEFAULT_PRECIS,
                                          ANTIALIASED_QUALITY, FIXED_PITCH | FF_MODERN, L"Consolas");
            if (!next) return false;
            const auto old = SelectObject(dc_, next);
            if (font_) DeleteObject(font_);
            else previous_font_ = old;
            font_ = next;
            text_height_ = text_height;
            cell_width_ = cell_width;
        }
        SetTextColor(dc_, RGB(255, 255, 255));
        SetBkColor(dc_, RGB(0, 0, 0));
        SetBkMode(dc_, TRANSPARENT);
        const RECT bounds{0, 0, width, height};
        ExtTextOutW(dc_, 0, 0, ETO_OPAQUE | ETO_CLIPPED, &bounds, nullptr, 0, nullptr);
        TextOutW(dc_, 0, 0, text.data(), static_cast<int>(text.size()));
        GdiFlush();
        return true;
    }

    unsigned at(int x, int y) const { return pixels_[y * width_ + x] & 255; }

private:
    HDC dc_ = nullptr;
    HBITMAP bitmap_ = nullptr;
    HFONT font_ = nullptr;
    HGDIOBJ previous_bitmap_ = nullptr, previous_font_ = nullptr;
    const std::uint32_t *pixels_ = nullptr;
    int width_ = 0, height_ = 0, text_height_ = 0, cell_width_ = 0;
};

}  // namespace

std::size_t columns(std::string_view text) {
    return static_cast<std::size_t>(std::count_if(text.begin(), text.end(), starts_character));
}

std::string fit(std::string_view text, std::size_t width) {
    if (columns(text) <= width) return std::string(text);
    if (width <= 3) return std::string(width, '.');
    unsigned count = 0;
    for (std::size_t end = 0; end < text.size(); ++end)
        if (starts_character(text[end]) && ++count > width - 3) return std::string(text.substr(0, end)) + "...";
    return std::string(text);
}

void draw_text(std::uint32_t *pixels, int width, int height, int x, int y, int cell_width,
               int text_height, std::string_view text, std::uint32_t color) {
    if (text.empty() || x < 0 || y < 0 || x >= width || y >= height || cell_width <= 0 || text_height <= 0) return;
    const int n = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, text.data(), static_cast<int>(text.size()), nullptr, 0);
    if (!n) return;
    std::wstring buffer(n, L'\0');
    MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, text.data(), static_cast<int>(text.size()), buffer.data(), n);
    const auto area_width = std::min(width - x, cell_width * n + cell_width);
    const auto area_height = std::min(height - y, text_height + 3);
    thread_local FontMask mask;
    if (!mask.render(buffer, area_width, area_height, cell_width, text_height)) return;
    for (int row = 0; row < area_height; ++row) {
        for (int column = 0; column < area_width; ++column) {
            const auto coverage = mask.at(column, row);
            if (!coverage) continue;
            auto &pixel = pixels[(y + row) * width + x + column];
            auto mixed = std::uint32_t{0};
            for (unsigned shift = 0; shift < 32; shift += 8) {
                const auto old = (pixel >> shift) & 255;
                const auto ink = (color >> shift) & 255;
                mixed |= ((old * (255 - coverage) + ink * coverage + 127) / 255) << shift;
            }
            pixel = mixed;
        }
    }
}

}
