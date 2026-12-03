#include "accessibility.hpp"
#include "locale.hpp"

#define NOMINMAX
#define WIN32_LEAN_AND_MEAN
#include <SDL.h>
#include <SDL_syswm.h>
#include <windows.h>
#include <prism.h>

#include "ps2/os.hpp"

#include <cstdio>
#include <string>

namespace castaway::access {
namespace {

HWND game_window = nullptr;
PrismContext *speech_context = nullptr;
PrismBackend *nvda = nullptr;
PrismBackendId nvda_id = 0;
std::string last_message;
bool log_messages = false;
bool startup_announced = false;

bool on_game_desktop() {
    if (!game_window || GetForegroundWindow() != game_window) return false;
    const HDESK desktop = OpenInputDesktop(0, FALSE, DESKTOP_READOBJECTS);
    if (!desktop) return false;
    wchar_t name[64]{};
    DWORD needed = 0;
    const bool unlocked = GetUserObjectInformationW(desktop, UOI_NAME, name, sizeof name, &needed) &&
        _wcsicmp(name, L"Default") == 0;
    CloseDesktop(desktop);
    return unlocked;
}

bool have_nvda() {
    if (!nvda && speech_context && nvda_id) {
        PrismBackend *candidate = prism_registry_acquire(speech_context, nvda_id);
        if (candidate && prism_backend_initialize(candidate) == PRISM_OK) nvda = candidate;
        else if (candidate) prism_backend_free(candidate);
    }
    return nvda != nullptr;
}

}  // namespace

void open(SDL_Window *window) {
    if (ps2::os::env("CASTAWAY_ACCESSIBILITY") != "1") return;
    SDL_SysWMinfo info{};
    SDL_VERSION(&info.version);
    if (!SDL_GetWindowWMInfo(window, &info) || info.subsystem != SDL_SYSWM_WINDOWS) return;
    speech_context = prism_init(nullptr);
    if (speech_context) nvda_id = prism_registry_id(speech_context, "NVDA");
    if (!nvda_id) {
        std::fprintf(stderr, "[prism] Nie można przygotować obsługi NVDA.\n");
        close();
        return;
    }
    game_window = info.info.win.window;
    log_messages = ps2::os::env("CASTAWAY_ACCESSIBILITY_LOG") == "1";
}

void close() {
    if (nvda) prism_backend_free(nvda);
    nvda = nullptr;
    nvda_id = 0;
    if (speech_context) prism_shutdown(speech_context);
    speech_context = nullptr;
    game_window = nullptr;
}

bool is_enabled() { return game_window != nullptr; }

void speak(std::string_view text, bool repeat_message) {
    if (text.empty() || (!repeat_message && text == last_message) || !on_game_desktop()) return;
    if (text != last_message) last_message = text;
    if (!have_nvda()) return;
    const PrismError status = prism_backend_output(nvda, last_message.c_str(), true);
    if (log_messages) std::fprintf(stderr, "[prism] NVDA status=%d %s\n", static_cast<int>(status), last_message.c_str());
    if (status != PRISM_OK) {
        prism_backend_free(nvda);
        nvda = nullptr;
    }
}

void repeat() {
    if (last_message.empty())
        speak(locale::tr("F6 odczytuje ekran. F1 otwiera menu ustawień gry."));
    else
        speak(last_message, true);
}

void poll() {
    if (!startup_announced && on_game_desktop()) {
        startup_announced = true;
        if (last_message.empty()) speak(locale::focus_intro());
    }
}

}  // namespace castaway::access
