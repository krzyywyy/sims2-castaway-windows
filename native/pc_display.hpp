#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <string>
#include <string_view>

namespace castaway::display {

std::size_t columns(std::string_view text);
std::string fit(std::string_view text, std::size_t width);
void draw_text(std::uint32_t *pixels, int width, int height, int x, int y, int cell_width,
               int text_height, std::string_view text, std::uint32_t color);
void prepare_keycaps();
void update_keycaps(const std::array<std::string, 35> &keys, const std::array<std::string, 4> &arrows);

}
