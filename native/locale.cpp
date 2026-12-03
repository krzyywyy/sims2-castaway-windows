#include "locale.hpp"
#include "pal_memory.hpp"

#include "ps2/os.hpp"

#include <algorithm>
#include <array>
#include <atomic>
#include <cstdio>

namespace castaway::locale {
namespace {

struct Language {
    unsigned game_id;
    const char *tag;
};

// SLES-54903's language picker stores this ID in its resource manager.
// Match the game setting even after loading a state from another language.
constexpr pal::Address game_language = 0x00590270;
constexpr std::array languages{
    Language{1, "en"}, Language{3, "de"}, Language{2, "fr"}, Language{4, "it"},
    Language{5, "es"}, Language{6, "nl"}, Language{7, "da"}, Language{10, "fi"},
    Language{9, "nb"}, Language{8, "sv"}, Language{15, "pl"}, Language{13, "pt"},
    Language{20, "el"},
};
constexpr std::size_t english = 0;
constexpr std::size_t polish = 10;
constexpr char game_name_source[] = "The Sims 2: Bezludna Wyspa";
constexpr char title_shortcuts_source[] = "F6 ekran | Shift+F1 skróty | F1 ustawienia";
constexpr char focus_intro_source[] = "F6 odczytuje ekran, a Shift z F1 podaje skróty. Page Down przegląda okolicę Sima.";
std::atomic<std::size_t> selected{english};
std::atomic<std::size_t> window_language{english};
std::size_t system_language = english;
bool trace = false;

struct Message {
    std::string_view source;
    std::array<const char *, languages.size()> translations;
};

constexpr Message messages[]{
#include "castaway_messages.inc"
};

const char *translated(std::string_view source, std::size_t language) {
    if (language == polish) return nullptr;
    const auto hit = std::lower_bound(std::begin(messages), std::end(messages), source,
        [](const Message &message, std::string_view value) { return message.source < value; });
    return hit != std::end(messages) && hit->source == source ? hit->translations[language] : nullptr;
}

const char *translate_or_source(const char *source, std::size_t language) {
    if (const auto hit = translated(source, language)) return hit;
    return source;
}

}  // namespace

void initialize() {
    wchar_t name[LOCALE_NAME_MAX_LENGTH]{};
    if (GetUserDefaultUILanguage() &&
        LCIDToLocaleName(MAKELCID(GetUserDefaultUILanguage(), SORT_DEFAULT), name, LOCALE_NAME_MAX_LENGTH, 0)) {
        for (std::size_t index = 0; index < languages.size(); ++index)
            if (name[0] == languages[index].tag[0] && name[1] == languages[index].tag[1]) system_language = index;
    }
    selected.store(system_language, std::memory_order_relaxed);
    window_language.store(english, std::memory_order_relaxed);
    trace = ps2::os::env("CASTAWAY_UI_TRACE") == "1";
}

void observe_game() {
    const auto id = pal::load<unsigned>(game_language);
    std::size_t index = system_language;
    for (std::size_t current = 0; current < languages.size(); ++current)
        if (languages[current].game_id == id) {
            index = current;
            // Hold the window language when the resource manager has no valid ID during startup or a load.
            if (window_language.load(std::memory_order_relaxed) != index)
                window_language.store(index, std::memory_order_relaxed);
            break;
        }
    const auto previous = selected.exchange(index, std::memory_order_relaxed);
    if (trace && previous != index) std::fprintf(stderr, "[locale] %s (game language %u)\n", languages[index].tag, id);
}

const char *language() { return languages[selected.load(std::memory_order_relaxed)].tag; }

std::string_view window_title() {
    static const auto titles = [] {
        std::array<std::string, languages.size()> result;
        for (std::size_t index = 0; index < result.size(); ++index) {
            result[index] = translate_or_source(game_name_source, index);
            result[index] += " | ";
            result[index] += translate_or_source(title_shortcuts_source, index);
        }
        return result;
    }();
    return titles[window_language.load(std::memory_order_relaxed)];
}

std::string focus_intro() {
    const auto index = window_language.load(std::memory_order_relaxed);
    std::string message = translate_or_source(game_name_source, index);
    message += ". ";
    message += translate_or_source(focus_intro_source, index);
    return message;
}

std::string_view language_name(unsigned position) {
    constexpr std::array names{
        "English", "Deutsch", "Français", "Italiano", "Español",
        "Nederlands", "Dansk", "Suomi", "Norsk", "Svenska", "Polski", "Português", "Ελληνικά",
    };
    static_assert(names.size() == languages.size());
    return position < names.size() ? names[position] : std::string_view{};
}

const char *tr(const char *source) {
    return translate_or_source(source, selected.load(std::memory_order_relaxed));
}

std::string_view tr(std::string_view source) {
    if (const auto hit = translated(source, selected.load(std::memory_order_relaxed))) return hit;
    return source;
}

std::string format(const char *source, std::string_view value) {
    std::string text = tr(source);
    if (const auto position = text.find("{0}"); position != std::string::npos) text.replace(position, 3, value);
    return text;
}

}
