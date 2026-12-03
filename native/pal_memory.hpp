#pragma once

#include "ps2/memory.hpp"

#define NOMINMAX
#define WIN32_LEAN_AND_MEAN
#include <windows.h>

#include <cstddef>
#include <cstdint>
#include <cstring>
#include <string>

namespace castaway::pal {

using Address = std::uint32_t;

inline bool in_ram(Address address, std::size_t size) {
    return size <= ps2::kRamSize && address >= 0x10000 && address <= ps2::kRamSize - size;
}

template<class T>
T load(Address address) {
    T result{};
    if (in_ram(address, sizeof result))
        std::memcpy(&result, ps2::g_ram + address, sizeof result);
    return result;
}

template<class T>
void store(Address address, const T &value) {
    if (in_ram(address, sizeof value))
        std::memcpy(ps2::g_ram + address, &value, sizeof value);
}

inline std::string label(Address address, unsigned limit = 200) {
    if (address % 2 || !in_ram(address, 2)) return {};
    std::wstring wide;
    for (unsigned i = 0; i < limit; ++i) {
        const auto ch = load<wchar_t>(address + i * 2);
        if (!ch) break;
        if (ch < L' ' && ch != L'\t' && ch != L'\n' && ch != L'\r') return {};
        wide += ch < L' ' ? L' ' : ch;
    }
    if (wide.empty() || wide.size() == limit) return {};
    const int size = WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, wide.data(), static_cast<int>(wide.size()),
                                         nullptr, 0, nullptr, nullptr);
    if (!size) return {};
    std::string result(size, '\0');
    WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, wide.data(), static_cast<int>(wide.size()),
                        result.data(), size, nullptr, nullptr);
    const auto left = result.find_first_not_of(' ');
    return left == std::string::npos ? std::string{} : result.substr(left, result.find_last_not_of(' ') - left + 1);
}

inline std::string symbol(Address address, unsigned limit = 120) {
    if (!in_ram(address, 1)) return {};
    std::string name;
    for (unsigned i = 0; i < limit; ++i) {
        const auto ch = load<char>(address + i);
        if (!ch) return name;
        if (ch < ' ' || ch > '~') return {};
        name += ch;
    }
    return {};
}

}  // namespace castaway::pal
