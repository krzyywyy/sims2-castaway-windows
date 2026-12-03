#pragma once

#include <string>
#include <string_view>

namespace castaway::locale {

void initialize();
void observe_game();
const char *language();
std::string_view window_title();
std::string focus_intro();
std::string_view language_name(unsigned position);
const char *tr(const char *source);
std::string_view tr(std::string_view source);
std::string format(const char *source, std::string_view value);

}
