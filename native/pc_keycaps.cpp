#include "pc_display.hpp"

#include "ps2/disc.hpp"

#include <algorithm>
#include <atomic>
#include <cstring>
#include <memory>
#include <span>
#include <vector>

namespace castaway::display {
namespace {

struct Icon {
    std::uint32_t hash;
    unsigned key;
    unsigned size = 32;
};

// PAL material IDs used by the Flash and font frontends. The extra direction
// entries are the individual arrows used in the HUD and the help scenes.
constexpr std::array icons{
    Icon{0xc1d9c5ed, 0}, Icon{0x2ccf500a, 1}, Icon{0x0bec386f, 2}, Icon{0x5e25434d, 2},
    Icon{0x5aff4d3a, 3}, Icon{0xbb2a18c3, 4}, Icon{0xfef0711c, 4}, Icon{0xec60db36, 5, 64},
    Icon{0x8b8cc935, 6}, Icon{0xc45a417b, 7}, Icon{0xad8c0aee, 8, 64}, Icon{0xd5c24376, 9},
    Icon{0x01837ca9, 10}, Icon{0x4ccb12cc, 11}, Icon{0x988a2d13, 12},
    Icon{0xe68e09f4, 35}, Icon{0xe9e124dc, 36}, Icon{0xb42b5674, 37}, Icon{0x87adda75, 38},
};

struct Location {
    Icon icon;
    std::uint64_t pixels;
};

struct Replacement {
    std::uint64_t offset;
    std::vector<std::uint8_t> bytes;
};

struct Atlas {
    std::uint64_t first = 0, last = 0;
    std::vector<Replacement> patches;
};

std::vector<Location> locations;
std::shared_ptr<const Atlas> atlas;
std::array<std::string, 35> last_keys;
std::array<std::string, 4> last_arrows;

std::uint32_t word(std::span<const std::uint8_t> data, std::size_t offset) {
    if (offset > data.size() || data.size() - offset < 4) return 0;
    std::uint32_t result;
    std::memcpy(&result, data.data() + offset, sizeof result);
    return result;
}

std::span<const std::uint8_t> texture_index(std::span<const std::uint8_t> index) {
    const auto count = word(index, 0);
    if (!count || count > 128 || count % 2 || index.size() < (count + 2) * 4) return {};
    for (unsigned i = 0; i < count; i += 2) {
        const auto name = word(index, 4 + i * 4);
        const auto start = word(index, 8 + i * 4);
        const auto end = word(index, 12 + i * 4);
        if (name > start || start > end || end > index.size()) return {};
        if (start - name >= 9 && std::memcmp(index.data() + name, "Textures", 9) == 0)
            return index.subspan(start, end - start);
    }
    return {};
}

std::vector<std::uint8_t> keycap(unsigned size, std::string label) {
    const std::size_t count = size * size;
    std::vector<std::uint32_t> rgba(count);
    constexpr std::uint32_t edge = 0xff98b6c5, face = 0xff263740, light = 0xfff7fcff;
    const auto border = static_cast<int>(size / 16);
    const auto margin = static_cast<int>(size / 12);
    const auto side = static_cast<int>(size);
    const bool split = label.size() > 6 && std::count(label.begin(), label.end(), '/') == 3;
    const int y0 = split ? margin : side / 5;
    const int y1 = side - y0;
    for (int y = y0; y < y1; ++y)
        for (int x = margin; x < side - margin; ++x)
            rgba[y * side + x] = x < margin + border || x >= side - margin - border ||
                                  y < y0 + border || y >= y1 - border ? edge : face;
    const auto line = [&](std::string_view text, int top, int height) {
        const int chars = static_cast<int>(columns(text));
        if (!chars) return;
        const int cell = std::max(2, std::min(height * 2 / 3, (side - 2 * (margin + border + 1)) / chars));
        draw_text(rgba.data(), side, side, (side - cell * chars) / 2, top, cell, height, text, light);
    };
    if (split) {
        const auto middle = label.find('/', label.find('/') + 1);
        line(std::string_view(label).substr(0, middle), margin + border, side / 3);
        line(std::string_view(label).substr(middle + 1), side / 2, side / 3);
    } else {
        line(fit(label, size <= 32 ? 6 : 12), side / 3, side * 3 / 8);
    }

    // The source is an uncompressed 8-bit texture, bottom row first, with
    // its palette after the pixels. Its alpha channel is stored on 0..128.
    std::vector<std::uint8_t> bytes(count + 1024);
    for (unsigned index = 1; index < 256; ++index) {
        const auto gray = static_cast<std::uint8_t>(index - 1 + (index == 255 ? 1 : 0));
        bytes[count + index * 4] = gray;
        bytes[count + index * 4 + 1] = std::min(255, gray + 8);
        bytes[count + index * 4 + 2] = std::min(255, gray + 13);
        bytes[count + index * 4 + 3] = 128;
    }
    for (unsigned y = 0; y < size; ++y)
        for (unsigned x = 0; x < size; ++x) {
            const auto color = rgba[y * size + x];
            if (color >> 24) bytes[(size - y - 1) * size + x] = std::min(255u, 1 + (color & 255u));
        }
    return bytes;
}

void patch(std::uint64_t offset, std::span<std::uint8_t> data) {
    const auto current = std::atomic_load(&atlas);
    if (!current || offset >= current->last || offset + data.size() <= current->first) return;
    for (const auto &item : current->patches) {
        const auto start = std::max(offset, item.offset);
        const auto end = std::min(offset + data.size(), item.offset + item.bytes.size());
        if (start < end) std::memcpy(data.data() + (start - offset), item.bytes.data() + (start - item.offset), end - start);
    }
}

std::string short_key(std::string label) {
    if (label == "Up") return "↑";
    if (label == "Left") return "←";
    if (label == "Down") return "↓";
    if (label == "Right") return "→";
    if (label == "Backspace") return "Bksp";
    if (label == "Unknown") return "";
    return label;
}

}  // namespace

void prepare_keycaps() {
    using namespace ps2::disc;
    const auto index_file = find("DATA/INDEX.IND");
    const auto textures = find("DATA/TEXTURES.ARC");
    if (!index_file || !textures || index_file->size > 2 * 1024 * 1024) return;
    std::vector<std::uint8_t> index((index_file->size + kSector - 1) / kSector * kSector);
    if (!read(index_file->sector, static_cast<unsigned>(index.size() / kSector), index.data())) return;
    const auto entries = texture_index(index);
    const auto count = word(entries, 4);
    if (!count || entries.size() < 20 || count > (entries.size() - 20) / 12) return;
    for (const auto &icon : icons) {
        for (unsigned i = 0; i < count; ++i) {
            if (word(entries, 20 + i * 4) != icon.hash) continue;
            const auto offset = word(entries, 20 + count * 4 + i * 8);
            const auto length = word(entries, 24 + count * 4 + i * 8);
            if (offset >= textures->size || length > textures->size - offset || length < icon.size * icon.size + 1072) break;
            const auto base = textures->sector + offset / kSector;
            std::array<std::uint8_t, 2 * kSector> header{};
            if (!read(base, 2, header.data())) break;
            const auto record = std::span(header).subspan(offset % kSector);
            const auto name_bytes = word(record, 12);
            if (name_bytes > 128 || std::memcmp(record.data() + 4, "LFXT", 4) != 0) break;
            const auto payload = 20 + name_bytes;
            if (word(record, payload + 16) != icon.size * 65537 || record[payload + 26] != 8 ||
                length < payload + 32 + icon.size * icon.size + 1024) break;
            locations.push_back({icon, static_cast<std::uint64_t>(textures->sector) * kSector + offset + payload + 32});
            break;
        }
    }
    update_keycaps({"Enter", "T", "W/A/S/D", "Strzałki", "U/J/K/L", "Esc", "Z", "I", "Bksp", "Q", "R", "[", "F"},
                   {"Up", "Left", "Down", "Right"});
    patch_reads(patch);
}

void update_keycaps(const std::array<std::string, 35> &keys, const std::array<std::string, 4> &arrows) {
    if (locations.empty() || (keys == last_keys && arrows == last_arrows)) return;
    last_keys = keys;
    last_arrows = arrows;
    auto next = std::make_shared<Atlas>();
    for (const auto &[icon, offset] : locations) {
        auto label = icon.key == 3
            ? short_key(arrows[0]) + "/" + short_key(arrows[1]) + "/" + short_key(arrows[2]) + "/" + short_key(arrows[3])
            : short_key(icon.key >= keys.size() ? arrows[icon.key - keys.size()] : keys[icon.key]);
        next->patches.push_back({offset, keycap(icon.size, std::move(label))});
    }
    std::ranges::sort(next->patches, {}, &Replacement::offset);
    next->first = next->patches.front().offset;
    const auto &last = next->patches.back();
    next->last = last.offset + last.bytes.size();
    std::atomic_store(&atlas, std::shared_ptr<const Atlas>(std::move(next)));
}

}
