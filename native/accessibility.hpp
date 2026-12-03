#pragma once

#include <string_view>

struct SDL_Window;

namespace castaway::access {

void open(SDL_Window *window);
void close();
bool is_enabled();
void speak(std::string_view text, bool repeat = false);
void repeat();
void poll();

}  // namespace castaway::access
