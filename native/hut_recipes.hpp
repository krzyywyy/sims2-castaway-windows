#pragma once

#include <array>
#include <cstdint>
#include <span>
#include <string_view>

namespace castaway::hut_recipes {

struct Part {
    std::string_view source;
    std::int8_t row;
    std::int8_t column;
};

struct Recipe {
    unsigned plan_id;
    std::span<const Part> parts;
};

// The PAL hut recipes in BINARIES.ARC, with simulation selectors from QUICKDAT.ARC.
// The first part is the reference roof. Coordinates are relative to that roof.
// Terrain coverage markers have no independent object and are omitted.
inline constexpr Part hut_recipe_01[]{
    {"roof_makeshift_1x3", 0, 0}, {"wall_makeshift", -2, -1}, {"wall_makeshift", -1, -1}, {"wall_makeshift", 0, -1},
};

inline constexpr Part hut_recipe_02[]{
    {"roof_makeshift_3x4", 0, 0}, {"wall_makeshift", -3, -1}, {"wall_makeshift", -3, 0}, {"wall_makeshift", -3, 1},
    {"wall_makeshift", -3, 2}, {"wall_makeshift", -2, -1}, {"wall_makeshift", 0, -1}, {"wall_makeshift", 1, 0},
    {"wall_makeshift", 1, 1}, {"wall_makeshift", 1, 2}, {"window_makeshift", -1, -1},
};

inline constexpr Part hut_recipe_03[]{
    {"roof_makeshift_3x4", 0, 0}, {"roof_makeshift_1x3", 0, 4}, {"door_makeshift", 1, 4}, {"wall_makeshift", -1, 1},
    {"wall_makeshift", -1, 2}, {"wall_makeshift", -1, 3}, {"wall_makeshift", 0, 0}, {"wall_makeshift", 0, 0},
    {"wall_makeshift", 1, 0}, {"wall_makeshift", 2, 0}, {"wall_makeshift", 2, 0}, {"wall_makeshift", 2, 1},
    {"wall_makeshift", 2, 2}, {"wall_makeshift", 2, 3}, {"window_makeshift", 0, 3}, {"window_makeshift", 2, 3},
};

inline constexpr Part hut_recipe_04[]{
    {"roof_makeshift_4x5", 0, 0}, {"door_makeshift", 3, 1}, {"wall_makeshift", -1, -3}, {"wall_makeshift", -1, -1},
    {"wall_makeshift", -1, 0}, {"wall_makeshift", 0, -4}, {"wall_makeshift", 0, 1}, {"wall_makeshift", 1, -4},
    {"wall_makeshift", 1, 1}, {"wall_makeshift", 2, -4}, {"wall_makeshift", 2, 1}, {"wall_makeshift", 3, -4},
    {"wall_makeshift", 4, 1}, {"wall_makeshift", 5, -3}, {"wall_makeshift", 5, -2}, {"wall_makeshift", 5, -1},
    {"wall_makeshift", 5, 0}, {"window_makeshift", 0, -2}, {"window_makeshift", 4, -4},
};

inline constexpr Part hut_recipe_05[]{
    {"roof_survival_1x3", 0, 0}, {"wall_survival", -2, -1}, {"wall_survival", -1, -1}, {"wall_survival", 0, -1},
};

inline constexpr Part hut_recipe_06[]{
    {"roof_survival_3x4", 0, 0}, {"wall_survival", -3, -1}, {"wall_survival", -3, 0}, {"wall_survival", -3, 1},
    {"wall_survival", -3, 2}, {"wall_survival", -2, -1}, {"wall_survival", 0, -1}, {"wall_survival", 1, 0},
    {"wall_survival", 1, 1}, {"wall_survival", 1, 2}, {"window_survival", -1, -1},
};

inline constexpr Part hut_recipe_07[]{
    {"roof_survival_1x3", 0, 0}, {"roof_survival_3x4", -2, -4}, {"door_survival", -1, -1},
    {"wall_survival", -2, -5}, {"wall_survival", -2, -4}, {"wall_survival", -2, -3}, {"wall_survival", -2, -2},
    {"wall_survival", -2, -1}, {"wall_survival", -1, -5}, {"wall_survival", 0, -5}, {"wall_survival", 1, -4},
    {"wall_survival", 1, -3}, {"wall_survival", 1, -2}, {"wall_survival", 1, -1},
    {"window_survival_shutter", -2, -1}, {"window_survival_shutter", 0, -1},
};

inline constexpr Part hut_recipe_08[]{
    {"roof_survival_4x5", 0, 0}, {"door_survival", -1, 3}, {"wall_survival", -4, -1}, {"wall_survival", -4, 0},
    {"wall_survival", -4, 2}, {"wall_survival", -4, 3}, {"wall_survival", -4, 4}, {"wall_survival", -3, -1},
    {"wall_survival", -3, 4}, {"wall_survival", -2, -1}, {"wall_survival", -2, 4}, {"wall_survival", -1, -1},
    {"wall_survival", 0, 4}, {"wall_survival", 1, 0}, {"wall_survival", 1, 1}, {"wall_survival", 1, 2},
    {"wall_survival", 1, 3}, {"window_survival_shutter", -4, 1}, {"window_survival_shutter", 0, 0},
};

inline constexpr Part hut_recipe_09[]{
    {"roof_survival_2x2", 0, 0}, {"roof_survival_1x3", -1, 0}, {"roof_survival_4x5", 1, -4},
    {"door_survival", -2, -1}, {"wall_survival", -4, -4}, {"wall_survival", -4, -3}, {"wall_survival", -4, -1},
    {"wall_survival", -3, -5}, {"wall_survival", -3, 0}, {"wall_survival", -2, -5}, {"wall_survival", -1, -5},
    {"wall_survival", -1, 0}, {"wall_survival", 0, -5}, {"wall_survival", 0, 0}, {"wall_survival", 1, -5},
    {"wall_survival", 1, 0}, {"wall_survival", 2, -4}, {"wall_survival", 2, -2}, {"wall_survival", 2, -1},
    {"window_survival_shutter", -3, -2}, {"window_survival_shutter", 1, -3},
};

inline constexpr Part hut_recipe_10[]{
    {"roof_survival_5x7", 0, 0}, {"door_survival", -2, 0}, {"door_survival", -2, 4}, {"wall_survival", -7, 0},
    {"wall_survival", -7, 1}, {"wall_survival", -7, 3}, {"wall_survival", -7, 4}, {"wall_survival", -6, -1},
    {"wall_survival", -6, 5}, {"wall_survival", -5, -1}, {"wall_survival", -4, -1}, {"wall_survival", -4, 5},
    {"wall_survival", -3, -1}, {"wall_survival", -3, 5}, {"wall_survival", -1, -1}, {"wall_survival", -1, 5},
    {"wall_survival", 0, -1}, {"wall_survival", 0, 5}, {"wall_survival", 1, 0}, {"wall_survival", 1, 2},
    {"wall_survival", 1, 3}, {"wall_survival", 1, 4}, {"window_survival_shutter", -6, 2},
    {"window_survival_shutter", -5, 4}, {"window_survival_shutter", 0, 1},
};

inline constexpr Part hut_recipe_11[]{
    {"roof_survival_5x7", 0, 0}, {"door_survival", -2, 3}, {"door_survival", -1, 4}, {"wall_survival", -6, -1},
    {"wall_survival", -6, 0}, {"wall_survival", -6, 2}, {"wall_survival", -6, 3}, {"wall_survival", -6, 4},
    {"wall_survival", -6, 5}, {"wall_survival", -5, -1}, {"wall_survival", -5, 5}, {"wall_survival", -4, -1},
    {"wall_survival", -3, -1}, {"wall_survival", -3, 5}, {"wall_survival", -2, -1}, {"wall_survival", -2, 0},
    {"wall_survival", -2, 1}, {"wall_survival", -2, 2}, {"wall_survival", -2, 4}, {"wall_survival", -2, 5},
    {"wall_survival", -1, -1}, {"wall_survival", 0, -1}, {"wall_survival", 0, 0}, {"wall_survival", 0, 1},
    {"wall_survival", 0, 2}, {"wall_survival", 0, 3}, {"wall_survival", 0, 4}, {"wall_survival", 0, 5},
    {"window_survival_shutter", -6, 1}, {"window_survival_shutter", -4, 4},
};

inline constexpr Part hut_recipe_12[]{
    {"roof_survival_5x7", 0, 0}, {"roof_survival_1x3", 3, -3}, {"roof_survival_1x3", 4, -3},
    {"roof_survival_2x2", 3, -5}, {"roof_survival_3x4", 8, 0}, {"roof_survival_4x5", 2, -1},
    {"roof_survival_4x5", 9, -4}, {"door_survival", 2, 5}, {"door_survival", 3, -2}, {"door_survival", 4, -4},
    {"door_survival", 5, 1}, {"wall_survival", -1, -6}, {"wall_survival", -1, -5}, {"wall_survival", -1, -4},
    {"wall_survival", -1, -2}, {"wall_survival", -1, -1}, {"wall_survival", -1, 0}, {"wall_survival", -1, 0},
    {"wall_survival", -1, 1}, {"wall_survival", -1, 4}, {"wall_survival", -1, 5}, {"wall_survival", 0, 0},
    {"wall_survival", 0, 5}, {"wall_survival", 1, 0}, {"wall_survival", 2, -6}, {"wall_survival", 2, 0},
    {"wall_survival", 3, -5}, {"wall_survival", 3, -4}, {"wall_survival", 3, -3}, {"wall_survival", 3, -3},
    {"wall_survival", 3, -1}, {"wall_survival", 3, 5}, {"wall_survival", 4, 5}, {"wall_survival", 5, -5},
    {"wall_survival", 5, -4}, {"wall_survival", 5, 0}, {"wall_survival", 5, 0}, {"wall_survival", 5, 3},
    {"wall_survival", 5, 4}, {"wall_survival", 5, 5}, {"wall_survival", 8, -5}, {"wall_survival", 8, 0},
    {"wall_survival", 9, -5}, {"wall_survival", 9, -4}, {"wall_survival", 9, -3}, {"wall_survival", 9, -2},
    {"wall_survival", 9, -1}, {"wall_survival", 9, 0}, {"window_survival_shutter", -1, -3},
    {"window_survival_shutter", 0, -5}, {"window_survival_shutter", 0, 2}, {"window_survival_shutter", 0, 3},
    {"window_survival_shutter", 1, -5}, {"window_survival_shutter", 1, 5}, {"window_survival_shutter", 4, 2},
    {"window_survival_shutter", 6, -4}, {"window_survival_shutter", 6, -1}, {"window_survival_shutter", 7, -4},
    {"window_survival_shutter", 7, -1},
};

inline constexpr Part hut_recipe_13[]{
    {"roof_survival_3x4", 0, 0}, {"roof_survival_3x4", -2, 4}, {"roof_survival_3x4", 2, 4},
    {"roof_survival_4x5", -1, 0}, {"door_survival", -2, 6}, {"door_survival", -1, 2},
    {"door_survival_frame", -1, 5}, {"wall_survival", -6, 0}, {"wall_survival", -6, 3}, {"wall_survival", -6, 4},
    {"wall_survival", -6, 6}, {"wall_survival", -5, -1}, {"wall_survival", -5, 6}, {"wall_survival", -3, -1},
    {"wall_survival", -1, -1}, {"wall_survival", -1, 4}, {"wall_survival", -1, 4}, {"wall_survival", -1, 6},
    {"wall_survival", -1, 6}, {"wall_survival", 0, 0}, {"wall_survival", 0, 3}, {"wall_survival", 0, 4},
    {"wall_survival", 2, 4}, {"wall_survival", 2, 6}, {"wall_survival", 3, 4}, {"wall_survival", 3, 6},
    {"window_survival_shutter", -5, 1}, {"window_survival_shutter", -5, 2}, {"window_survival_shutter", -5, 5},
    {"window_survival_shutter", -4, 0}, {"window_survival_shutter", -4, 6}, {"window_survival_shutter", -3, 6},
    {"window_survival_shutter", -2, 0}, {"window_survival_shutter", -1, 1}, {"window_survival_shutter", 0, 6},
    {"window_survival_shutter", 1, 4}, {"window_survival_shutter", 1, 6}, {"window_survival_shutter", 2, 5},
};

inline constexpr Part hut_recipe_14[]{
    {"roof_survival_5x7", 0, 0}, {"roof_survival_4x5", -10, 0}, {"door_survival", -7, 0}, {"door_survival", -3, 4},
    {"wall_survival", -10, -1}, {"wall_survival", -10, 0}, {"wall_survival", -10, 2}, {"wall_survival", -10, 4},
    {"wall_survival", -10, 5}, {"wall_survival", -9, 5}, {"wall_survival", -8, 5}, {"wall_survival", -7, -1},
    {"wall_survival", -7, 1}, {"wall_survival", -7, 2}, {"wall_survival", -7, 3}, {"wall_survival", -7, 4},
    {"wall_survival", -7, 5}, {"wall_survival", -6, -1}, {"wall_survival", -6, 5}, {"wall_survival", -5, -1},
    {"wall_survival", -4, 5}, {"wall_survival", -3, -1}, {"wall_survival", -2, 5}, {"wall_survival", -1, -1},
    {"wall_survival", 0, -1}, {"wall_survival", 0, 5}, {"wall_survival", 1, 0}, {"wall_survival", 1, 3},
    {"wall_survival", 1, 4}, {"window_survival_shutter", -10, 1}, {"window_survival_shutter", -10, 3},
    {"window_survival_shutter", -9, 0}, {"window_survival_shutter", -8, 0}, {"window_survival_shutter", -5, 4},
    {"window_survival_shutter", -4, 0}, {"window_survival_shutter", -2, 0}, {"window_survival_shutter", -1, 4},
    {"window_survival_shutter", 0, 1}, {"window_survival_shutter", 0, 2},
};

inline constexpr Part hut_recipe_15[]{
    {"roof_durable_3x4", 0, 0}, {"roof_durable_1x3", -6, 3}, {"roof_durable_3x4", -8, 4},
    {"roof_durable_3x4", -4, 0}, {"roof_durable_3x4", 2, 3}, {"roof_durable_4x5", -5, 3}, {"door_durable_1", -3, 2},
    {"door_durable_1", -1, 4}, {"wall_durable", -8, 3}, {"wall_durable", -8, 4}, {"wall_durable", -8, 7},
    {"wall_durable", -8, 8}, {"wall_durable", -6, 4}, {"wall_durable", -6, 7}, {"wall_durable", -6, 8},
    {"wall_durable", -5, 3}, {"wall_durable", -4, 0}, {"wall_durable", -4, 1}, {"wall_durable", -4, 2},
    {"wall_durable", -3, 0}, {"wall_durable", -2, 3}, {"wall_durable", -2, 6}, {"wall_durable", -1, 3},
    {"wall_durable", -1, 3}, {"wall_durable", -1, 5}, {"wall_durable", -1, 5}, {"wall_durable", -1, 6},
    {"wall_durable", 0, 0}, {"wall_durable", 0, 3}, {"wall_durable", 1, 0}, {"wall_durable", 1, 1},
    {"wall_durable", 1, 2}, {"wall_durable", 1, 3}, {"wall_durable", 1, 5}, {"wall_durable", 2, 3},
    {"wall_durable", 2, 5}, {"wall_durable", 3, 3}, {"wall_durable", 3, 5}, {"window_durable_shutter", -8, 5},
    {"window_durable_shutter", -8, 6}, {"window_durable_shutter", -7, 4}, {"window_durable_shutter", -7, 7},
    {"window_durable_shutter", -5, 6}, {"window_durable_shutter", -4, 3}, {"window_durable_shutter", -4, 6},
    {"window_durable_shutter", -2, 0}, {"window_durable_shutter", -1, 0}, {"window_durable_shutter", 0, 5},
    {"window_durable_shutter", 2, 4},
};

inline constexpr Part hut_recipe_16[]{
    {"roof_durable_3x4", 0, 0}, {"roof_durable_3x4", -5, -8}, {"roof_durable_3x4", 1, -8},
    {"roof_durable_3x4", 1, -4}, {"roof_durable_4x5", -8, -5}, {"roof_durable_5x7", -4, -7},
    {"door_durable_1", -2, 2}, {"door_durable_1", -1, -5}, {"door_durable_1", 2, -5}, {"wall_durable", -9, -4},
    {"wall_durable", -9, -3}, {"wall_durable", -9, -2}, {"wall_durable", -7, -6}, {"wall_durable", -7, 0},
    {"wall_durable", -6, -6}, {"wall_durable", -6, 0}, {"wall_durable", -5, -6}, {"wall_durable", -5, 0},
    {"wall_durable", -4, -5}, {"wall_durable", -4, -4}, {"wall_durable", -4, -3}, {"wall_durable", -4, -2},
    {"wall_durable", -4, 0}, {"wall_durable", -4, 0}, {"wall_durable", -4, 1}, {"wall_durable", -1, -4},
    {"wall_durable", -1, -3}, {"wall_durable", -1, 2}, {"wall_durable", 0, -4}, {"wall_durable", 0, -2},
    {"wall_durable", 0, -1}, {"wall_durable", 1, -4}, {"wall_durable", 1, -1}, {"wall_durable", 2, -1},
    {"wall_durable", 4, -3}, {"wall_durable", 4, -2}, {"window_durable_shutter", -8, -5},
    {"window_durable_shutter", -8, -5}, {"window_durable_shutter", -8, -1}, {"window_durable_shutter", -8, -1},
    {"window_durable_shutter", -4, -6}, {"window_durable_shutter", -4, -6}, {"window_durable_shutter", -3, -6},
    {"window_durable_shutter", -3, 2}, {"window_durable_shutter", -3, 2}, {"window_durable_shutter", -2, -6},
    {"window_durable_shutter", -1, -6}, {"window_durable_shutter", -1, -6}, {"window_durable_shutter", 0, 0},
    {"window_durable_shutter", 0, 1}, {"window_durable_shutter", 0, 2}, {"window_durable_shutter", 0, 2},
    {"window_durable_shutter", 3, -4}, {"window_durable_shutter", 3, -4}, {"window_durable_shutter", 3, -1},
    {"window_durable_shutter", 3, -1},
};

inline constexpr Part hut_recipe_17[]{
    {"roof_durable_5x7", 0, 0}, {"roof_durable_1x3", 11, 4}, {"roof_durable_3x4", 8, 1}, {"roof_durable_3x4", 9, 0},
    {"roof_durable_3x4", 9, 5}, {"roof_durable_4x5", 4, 7}, {"roof_durable_4x5", 5, 4}, {"door_durable_1", 6, 3},
    {"door_durable_1", 6, 7}, {"door_durable_1", 7, 2}, {"door_durable_1", 7, 6}, {"door_durable_frame", 9, 4},
    {"wall_durable", 0, 1}, {"wall_durable", 0, 2}, {"wall_durable", 0, 4}, {"wall_durable", 0, 5},
    {"wall_durable", 0, 6}, {"wall_durable", 0, 8}, {"wall_durable", 0, 9}, {"wall_durable", 0, 10},
    {"wall_durable", 0, 11}, {"wall_durable", 1, 6}, {"wall_durable", 2, 11}, {"wall_durable", 3, 6},
    {"wall_durable", 4, 1}, {"wall_durable", 4, 6}, {"wall_durable", 4, 7}, {"wall_durable", 4, 8},
    {"wall_durable", 4, 9}, {"wall_durable", 4, 10}, {"wall_durable", 4, 11}, {"wall_durable", 5, 2},
    {"wall_durable", 5, 3}, {"wall_durable", 8, 0}, {"wall_durable", 8, 1}, {"wall_durable", 8, 2},
    {"wall_durable", 8, 3}, {"wall_durable", 8, 3}, {"wall_durable", 9, -1}, {"wall_durable", 9, 4},
    {"wall_durable", 9, 5}, {"wall_durable", 9, 5}, {"wall_durable", 9, 6}, {"wall_durable", 9, 7},
    {"wall_durable", 9, 8}, {"wall_durable", 9, 8}, {"wall_durable", 11, -1}, {"wall_durable", 11, 4},
    {"wall_durable", 11, 4}, {"wall_durable", 11, 5}, {"wall_durable", 11, 5}, {"wall_durable", 11, 6},
    {"wall_durable", 11, 8}, {"wall_durable", 11, 8}, {"wall_durable", 12, 0}, {"wall_durable", 12, 2},
    {"wall_durable", 12, 3}, {"window_durable", 0, 3}, {"window_durable", 1, 1}, {"window_durable", 2, 1},
    {"window_durable", 3, 1}, {"window_durable_shutter", 0, 6}, {"window_durable_shutter", 0, 7},
    {"window_durable_shutter", 1, 10}, {"window_durable_shutter", 3, 10}, {"window_durable_shutter", 5, 6},
    {"window_durable_shutter", 8, 6}, {"window_durable_shutter", 10, 0}, {"window_durable_shutter", 10, 8},
    {"window_durable_shutter", 11, 1}, {"window_durable_shutter", 11, 7},
};

inline constexpr Part hut_recipe_18[]{
    {"roof_durable_5x7", 0, 0}, {"roof_durable_1x3", -3, 5}, {"roof_durable_1x3", -2, 7},
    {"roof_durable_3x4", -4, 8}, {"roof_durable_3x4", 2, 5}, {"roof_durable_3x4", 5, 1}, {"roof_durable_4x5", 3, 5},
    {"roof_durable_4x5", 4, 4}, {"door_durable_1", 3, 4}, {"door_durable_1", 4, 7}, {"door_durable_frame", -3, 5},
    {"door_durable_frame", -1, 5}, {"door_durable_frame", 3, 6}, {"wall_durable", -6, 0}, {"wall_durable", -6, 1},
    {"wall_durable", -6, 4}, {"wall_durable", -6, 5}, {"wall_durable", -6, 5}, {"wall_durable", -6, 8},
    {"wall_durable", -6, 9}, {"wall_durable", -5, 5}, {"wall_durable", -4, 5}, {"wall_durable", -4, 7},
    {"wall_durable", -4, 8}, {"wall_durable", -4, 9}, {"wall_durable", -3, 0}, {"wall_durable", -1, 4},
    {"wall_durable", -1, 7}, {"wall_durable", -1, 7}, {"wall_durable", 0, 0}, {"wall_durable", 0, 0},
    {"wall_durable", 0, 1}, {"wall_durable", 0, 2}, {"wall_durable", 0, 3}, {"wall_durable", 0, 5},
    {"wall_durable", 1, 0}, {"wall_durable", 1, 3}, {"wall_durable", 1, 4}, {"wall_durable", 2, 3},
    {"wall_durable", 2, 4}, {"wall_durable", 2, 7}, {"wall_durable", 3, 5}, {"wall_durable", 3, 7},
    {"wall_durable", 3, 8}, {"wall_durable", 3, 8}, {"wall_durable", 3, 9}, {"wall_durable", 3, 9},
    {"wall_durable", 4, 0}, {"wall_durable", 4, 0}, {"wall_durable", 4, 1}, {"wall_durable", 4, 3},
    {"wall_durable", 4, 5}, {"wall_durable", 4, 5}, {"wall_durable", 4, 6}, {"wall_durable", 5, 4},
    {"wall_durable", 6, 4}, {"wall_durable", 6, 5}, {"wall_durable", 6, 6}, {"wall_durable", 6, 7},
    {"wall_durable", 6, 9}, {"wall_durable", 6, 10}, {"window_durable", 5, 2}, {"window_durable", 5, 3},
    {"window_durable", 5, 4}, {"window_durable", 5, 5}, {"window_durable_shutter", -6, 0},
    {"window_durable_shutter", -6, 2}, {"window_durable_shutter", -6, 3}, {"window_durable_shutter", -6, 6},
    {"window_durable_shutter", -6, 7}, {"window_durable_shutter", -5, 8}, {"window_durable_shutter", -4, 0},
    {"window_durable_shutter", -2, 0}, {"window_durable_shutter", -1, 0}, {"window_durable_shutter", 0, 7},
    {"window_durable_shutter", 1, 7}, {"window_durable_shutter", 2, 0}, {"window_durable_shutter", 3, 0},
    {"window_durable_shutter", 4, 9}, {"window_durable_shutter", 5, 9}, {"window_durable_shutter", 6, 8},
};

inline constexpr Part hut_recipe_19[]{
    {"roof_durable_5x7", 0, 0}, {"roof_durable_1x3", -1, -2}, {"roof_durable_1x3", -1, 1},
    {"roof_durable_1x3", 0, 1}, {"roof_durable_1x3", 4, -6}, {"roof_durable_1x3", 4, -5},
    {"roof_durable_3x4", 1, -5}, {"roof_durable_3x4", 3, 3}, {"roof_durable_3x4", 4, -7},
    {"roof_durable_3x4", 7, -5}, {"door_durable_1", 1, 1}, {"door_durable2", 1, -5}, {"door_durable2", 3, -6},
    {"door_durable2", 4, -5}, {"wall_durable", -2, -8}, {"wall_durable", -2, -5}, {"wall_durable", -1, -8},
    {"wall_durable", -1, -4}, {"wall_durable", -1, -4}, {"wall_durable", -1, -2}, {"wall_durable", -1, 0},
    {"wall_durable", 0, -8}, {"wall_durable", 0, -4}, {"wall_durable", 0, 1}, {"wall_durable", 1, -10},
    {"wall_durable", 1, -9}, {"wall_durable", 1, -8}, {"wall_durable", 1, -8}, {"wall_durable", 1, -7},
    {"wall_durable", 1, -6}, {"wall_durable", 1, -4}, {"wall_durable", 2, -6}, {"wall_durable", 2, 1},
    {"wall_durable", 2, 2}, {"wall_durable", 2, 3}, {"wall_durable", 3, 4}, {"wall_durable", 4, -10},
    {"wall_durable", 4, -9}, {"wall_durable", 4, -8}, {"wall_durable", 4, -7}, {"wall_durable", 4, -7},
    {"wall_durable", 4, -6}, {"wall_durable", 5, -8}, {"wall_durable", 5, -4}, {"wall_durable", 6, -8},
    {"wall_durable", 6, -4}, {"wall_durable", 6, -4}, {"wall_durable", 6, -2}, {"wall_durable", 6, 1},
    {"wall_durable", 6, 3}, {"wall_durable", 6, 4}, {"wall_durable", 7, -8}, {"wall_durable", 7, -5},
    {"wall_durable", 8, -8}, {"wall_durable", 8, -5}, {"window_durable", -1, -3}, {"window_durable", -1, -1},
    {"window_durable_shutter", -1, -7}, {"window_durable_shutter", -1, -6}, {"window_durable_shutter", 2, -10},
    {"window_durable_shutter", 2, 0}, {"window_durable_shutter", 3, -10}, {"window_durable_shutter", 4, -10},
    {"window_durable_shutter", 4, 3}, {"window_durable_shutter", 5, 3}, {"window_durable_shutter", 6, -3},
    {"window_durable_shutter", 6, -1}, {"window_durable_shutter", 6, 0}, {"window_durable_shutter", 6, 2},
    {"window_durable_shutter", 7, -7}, {"window_durable_shutter", 7, -6},
};

inline constexpr Part hut_recipe_20[]{
    {"roof_durable_5x7", 0, 0}, {"roof_durable_1x3", -7, 4}, {"roof_durable_3x4", -9, 0},
    {"roof_durable_3x4", -9, 5}, {"roof_durable_3x4", -3, 5}, {"roof_durable_3x4", 1, 1},
    {"roof_durable_4x5", 2, 5}, {"door_stylish1", -5, 0}, {"door_stylish1", -5, 6}, {"door_stylish1", -4, 7},
    {"door_stylish2", -8, 4}, {"door_stylish2", -6, 2}, {"door_stylish2", -2, 4}, {"door_stylish_frame", 1, 1},
    {"door_stylish_frame", 1, 4}, {"wall_stylish_indoor", -9, 3}, {"wall_stylish_indoor", -9, 4},
    {"wall_stylish_indoor", -8, 4}, {"wall_stylish_indoor", -7, 3}, {"wall_stylish_indoor", -7, 4},
    {"wall_stylish_indoor", -6, 0}, {"wall_stylish_indoor", -6, 1}, {"wall_stylish_indoor", -6, 3},
    {"wall_stylish_indoor", -6, 5}, {"wall_stylish_indoor", -2, 5}, {"wall_stylish_indoor", -1, 4},
    {"wall_stylish_indoor", 0, 4}, {"wall_stylish_indoor", 1, 2}, {"wall_stylish_indoor", 1, 3},
    {"wall_stylish_indoor", 1, 4}, {"wall_stylish_indoor", 2, 4}, {"wall_stylish_outdoor", -9, -1},
    {"wall_stylish_outdoor", -9, 0}, {"wall_stylish_outdoor", -9, 3}, {"wall_stylish_outdoor", -9, 4},
    {"wall_stylish_outdoor", -9, 5}, {"wall_stylish_outdoor", -9, 8}, {"wall_stylish_outdoor", -9, 9},
    {"wall_stylish_outdoor", -7, 0}, {"wall_stylish_outdoor", -7, 6}, {"wall_stylish_outdoor", -7, 7},
    {"wall_stylish_outdoor", -7, 8}, {"wall_stylish_outdoor", -7, 9}, {"wall_stylish_outdoor", -6, 0},
    {"wall_stylish_outdoor", -4, -1}, {"wall_stylish_outdoor", -3, 6}, {"wall_stylish_outdoor", -3, 7},
    {"wall_stylish_outdoor", -3, 8}, {"wall_stylish_outdoor", -2, 9}, {"wall_stylish_outdoor", 0, -1},
    {"wall_stylish_outdoor", 0, 9}, {"wall_stylish_outdoor", 1, 0}, {"wall_stylish_outdoor", 1, 1},
    {"wall_stylish_outdoor", 2, 5}, {"wall_stylish_outdoor", 2, 9}, {"wall_stylish_outdoor", 3, 1},
    {"wall_stylish_outdoor", 3, 1}, {"wall_stylish_outdoor", 3, 2}, {"wall_stylish_outdoor", 3, 3},
    {"wall_stylish_outdoor", 3, 4}, {"wall_stylish_outdoor", 3, 4}, {"wall_stylish_outdoor", 3, 7},
    {"wall_stylish_outdoor", 3, 8}, {"window_stylish", -6, 7}, {"window_stylish", -3, -1},
    {"window_stylish", -3, 7}, {"window_stylish", -2, -1}, {"window_stylish", -1, -1},
    {"window_stylish_shutter", -9, 1}, {"window_stylish_shutter", -9, 2}, {"window_stylish_shutter", -9, 6},
    {"window_stylish_shutter", -9, 7}, {"window_stylish_shutter", -8, 0}, {"window_stylish_shutter", -8, 8},
    {"window_stylish_shutter", -1, 8}, {"window_stylish_shutter", 1, 8}, {"window_stylish_shutter", 2, 1},
    {"window_stylish_shutter", 2, 6},
};

inline constexpr Part hut_recipe_21[]{
    {"roof_stylish_4x5", 0, 0}, {"roof_stylish_1x3", 6, 7}, {"roof_stylish_3x4", 3, 5},
    {"roof_stylish_3x4", 10, -1}, {"roof_stylish_5x7", 10, 2}, {"door_stylish1", 5, 2}, {"door_stylish1", 8, 7},
    {"door_stylish2", 3, 3}, {"door_stylish2", 3, 5}, {"wall_stylish_indoor", 0, 5},
    {"wall_stylish_indoor", 1, 5}, {"wall_stylish_indoor", 2, 5}, {"wall_stylish_indoor", 3, 5},
    {"wall_stylish_indoor", 4, 2}, {"wall_stylish_indoor", 4, 4}, {"wall_stylish_indoor", 4, 6},
    {"wall_stylish_outdoor", 0, -1}, {"wall_stylish_outdoor", 0, 0}, {"wall_stylish_outdoor", 0, 1},
    {"wall_stylish_outdoor", 0, 3}, {"wall_stylish_outdoor", 0, 4}, {"wall_stylish_outdoor", 0, 5},
    {"wall_stylish_outdoor", 0, 7}, {"wall_stylish_outdoor", 0, 8}, {"wall_stylish_outdoor", 3, -1},
    {"wall_stylish_outdoor", 3, 7}, {"wall_stylish_outdoor", 3, 8}, {"wall_stylish_outdoor", 4, 0},
    {"wall_stylish_outdoor", 4, 1}, {"wall_stylish_outdoor", 4, 2}, {"wall_stylish_outdoor", 5, 6},
    {"wall_stylish_outdoor", 6, 0}, {"wall_stylish_outdoor", 6, 1}, {"wall_stylish_outdoor", 6, 2},
    {"wall_stylish_outdoor", 6, 7}, {"wall_stylish_outdoor", 8, 7}, {"wall_stylish_outdoor", 9, 6},
    {"wall_stylish_outdoor", 11, 0}, {"wall_stylish_outdoor", 11, 1}, {"wall_stylish_outdoor", 11, 2},
    {"wall_stylish_outdoor", 11, 5}, {"window_stylish", 7, -1}, {"window_stylish", 7, -1},
    {"window_stylish", 8, -1}, {"window_stylish", 9, -1}, {"window_stylish", 10, -1}, {"window_stylish", 10, -1},
    {"window_stylish_shutter", 0, 2}, {"window_stylish_shutter", 0, 6}, {"window_stylish_shutter", 1, 0},
    {"window_stylish_shutter", 1, 7}, {"window_stylish_shutter", 2, 0}, {"window_stylish_shutter", 2, 7},
    {"window_stylish_shutter", 4, 6}, {"window_stylish_shutter", 6, 7}, {"window_stylish_shutter", 7, 7},
    {"window_stylish_shutter", 10, 3}, {"window_stylish_shutter", 10, 4}, {"window_stylish_shutter", 10, 6},
    {"window_stylish_shutter", 10, 6},
};

inline constexpr Part hut_recipe_22[]{
    {"roof_stylish_3x4", 0, 0}, {"roof_stylish_1x3", -10, 1}, {"roof_stylish_1x3", -10, 2},
    {"roof_stylish_1x3", -6, 4}, {"roof_stylish_3x4", -12, -3}, {"roof_stylish_4x5", -5, -7},
    {"roof_stylish_4x5", -4, -3}, {"roof_stylish_4x5", 0, -5}, {"roof_stylish_5x7", -17, -3},
    {"roof_stylish_5x7", -9, -3}, {"roof_survival_2x2", -17, -5}, {"roof_survival_2x2", -15, -5},
    {"roof_survival_2x2", -13, -5}, {"roof_survival_2x2", -11, -5}, {"roof_survival_2x2", -4, -5},
    {"roof_survival_2x2", -2, -5}, {"door_stylish1", -12, -1}, {"door_stylish1", 0, 0}, {"door_stylish1", 1, -2},
    {"door_stylish2", -7, -3}, {"door_stylish2", -7, 3}, {"wall_stylish_indoor", -12, -3},
    {"wall_stylish_indoor", -12, -2}, {"wall_stylish_indoor", -12, 0}, {"wall_stylish_indoor", -1, 1},
    {"wall_stylish_indoor", 0, -3}, {"wall_stylish_indoor", 0, -2}, {"wall_stylish_indoor", 0, -1},
    {"wall_stylish_indoor", 0, 0}, {"wall_stylish_indoor", 1, -1}, {"wall_stylish_indoor", 1, -1},
    {"wall_stylish_indoor", 2, 0}, {"wall_stylish_outdoor", -17, -4}, {"wall_stylish_outdoor", -17, -3},
    {"wall_stylish_outdoor", -17, -1}, {"wall_stylish_outdoor", -17, 0}, {"wall_stylish_outdoor", -17, 1},
    {"wall_stylish_outdoor", -17, 3}, {"wall_stylish_outdoor", -17, 4}, {"wall_stylish_outdoor", -16, -4},
    {"wall_stylish_outdoor", -16, 4}, {"wall_stylish_outdoor", -15, -4}, {"wall_stylish_outdoor", -14, -4},
    {"wall_stylish_outdoor", -14, 4}, {"wall_stylish_outdoor", -13, -4}, {"wall_stylish_outdoor", -13, 1},
    {"wall_stylish_outdoor", -13, 2}, {"wall_stylish_outdoor", -13, 3}, {"wall_stylish_outdoor", -13, 4},
    {"wall_stylish_outdoor", -12, -4}, {"wall_stylish_outdoor", -12, 0}, {"wall_stylish_outdoor", -10, -4},
    {"wall_stylish_outdoor", -10, 0}, {"wall_stylish_outdoor", -9, 1}, {"wall_stylish_outdoor", -9, 2},
    {"wall_stylish_outdoor", -9, 3}, {"wall_stylish_outdoor", -9, 4}, {"wall_stylish_outdoor", -5, 2},
    {"wall_stylish_outdoor", -5, 3}, {"wall_stylish_outdoor", -5, 4}, {"wall_stylish_outdoor", -4, -4},
    {"wall_stylish_outdoor", -4, 1}, {"wall_stylish_outdoor", -1, -5}, {"wall_stylish_outdoor", -1, -4},
    {"wall_stylish_outdoor", -1, -4}, {"wall_stylish_outdoor", -1, 1}, {"wall_stylish_outdoor", 0, -5},
    {"wall_stylish_outdoor", 0, 2}, {"wall_stylish_outdoor", 0, 3}, {"wall_stylish_outdoor", 0, 4},
    {"wall_stylish_outdoor", 2, 0}, {"wall_stylish_outdoor", 2, 2}, {"wall_stylish_outdoor", 2, 3},
    {"wall_stylish_outdoor", 2, 4}, {"wall_stylish_outdoor", 3, -5}, {"wall_stylish_outdoor", 3, -1},
    {"wall_stylish_outdoor", 4, -5}, {"wall_stylish_outdoor", 4, -4}, {"wall_stylish_outdoor", 4, -2},
    {"wall_stylish_outdoor", 4, -1}, {"window_stylish_shutter", -17, -2}, {"window_stylish_shutter", -17, 2},
    {"window_stylish_shutter", -15, 3}, {"window_stylish_shutter", -11, -3}, {"window_stylish_shutter", -11, 0},
    {"window_stylish_shutter", -9, -3}, {"window_stylish_shutter", -8, -3}, {"window_stylish_shutter", -8, 3},
    {"window_stylish_shutter", -6, -3}, {"window_stylish_shutter", -6, 3}, {"window_stylish_shutter", -5, -3},
    {"window_stylish_shutter", -3, -3}, {"window_stylish_shutter", -3, 1}, {"window_stylish_shutter", -2, -3},
    {"window_stylish_shutter", -2, 1}, {"window_stylish_shutter", 1, -5}, {"window_stylish_shutter", 1, 3},
    {"window_stylish_shutter", 2, -5}, {"window_stylish_shutter", 2, 1}, {"window_stylish_shutter", 3, -3},
};

inline constexpr Part hut_recipe_23[]{
    {"roof_survival_4x5", 0, 0}, {"roof_survival_1x3", -1, 7}, {"roof_survival_1x3", 1, 2},
    {"roof_survival_3x4", 0, 4}, {"roof_survival_3x4", 5, 0}, {"roof_survival_4x5", 5, 3}, {"door_survival", -2, 4},
    {"door_survival", -1, 6}, {"door_survival", 1, 1}, {"door_survival", 2, 2}, {"wall_survival", -4, -1},
    {"wall_survival", -4, 0}, {"wall_survival", -4, 3}, {"wall_survival", -4, 4}, {"wall_survival", -3, 4},
    {"wall_survival", -3, 4}, {"wall_survival", -3, 6}, {"wall_survival", -2, 0}, {"wall_survival", -2, 6},
    {"wall_survival", -1, 0}, {"wall_survival", -1, 3}, {"wall_survival", 0, 0}, {"wall_survival", 0, 0},
    {"wall_survival", 0, 3}, {"wall_survival", 1, 1}, {"wall_survival", 1, 2}, {"wall_survival", 1, 3},
    {"wall_survival", 1, 6}, {"wall_survival", 2, 0}, {"wall_survival", 2, 0}, {"wall_survival", 2, 1},
    {"wall_survival", 2, 3}, {"wall_survival", 2, 6}, {"wall_survival", 3, 3}, {"wall_survival", 4, 3},
    {"wall_survival", 5, 0}, {"wall_survival", 5, 0}, {"wall_survival", 5, 3}, {"wall_survival", 5, 6},
    {"wall_survival", 6, 2}, {"wall_survival", 6, 3}, {"wall_survival", 6, 6}, {"window_survival", 0, 7},
    {"window_survival", 3, 7}, {"window_survival", 4, 7}, {"window_survival", 6, 4}, {"window_survival", 6, 5},
    {"window_survival_shutter", -4, 1}, {"window_survival_shutter", -4, 2}, {"window_survival_shutter", -3, 0},
    {"window_survival_shutter", -2, 5}, {"window_survival_shutter", 3, 0}, {"window_survival_shutter", 4, 0},
    {"window_survival_shutter", 5, 1},
};

inline constexpr Part hut_recipe_24[]{
    {"roof_stylish_3x4", 0, 0}, {"roof_stylish_1x3", 3, 5}, {"roof_stylish_1x3", 3, 6}, {"roof_stylish_3x4", 0, 3},
    {"roof_stylish_3x4", 1, 1}, {"roof_stylish_3x4", 3, 0}, {"roof_stylish_3x4", 6, 0}, {"roof_stylish_3x4", 7, 0},
    {"roof_stylish_5x7", 10, 1}, {"door_stylish1", 6, 3}, {"door_stylish1", 7, 0}, {"door_stylish1", 7, 3},
    {"door_stylish2", 2, 5}, {"door_stylish2", 4, -1}, {"wall_stylish_indoor", 4, 3},
    {"wall_stylish_indoor", 4, 3}, {"wall_stylish_indoor", 4, 4}, {"wall_stylish_indoor", 4, 5},
    {"wall_stylish_indoor", 5, 3}, {"wall_stylish_indoor", 6, 3}, {"wall_stylish_indoor", 6, 4},
    {"wall_stylish_indoor", 6, 5}, {"wall_stylish_indoor", 7, -1}, {"wall_stylish_indoor", 7, 0},
    {"wall_stylish_indoor", 8, 1}, {"wall_stylish_indoor", 8, 1}, {"wall_stylish_indoor", 8, 2},
    {"wall_stylish_indoor", 9, 1}, {"wall_stylish_indoor", 10, 1}, {"wall_stylish_outdoor", -3, -1},
    {"wall_stylish_outdoor", -3, 0}, {"wall_stylish_outdoor", -3, 2}, {"wall_stylish_outdoor", -3, 3},
    {"wall_stylish_outdoor", -3, 4}, {"wall_stylish_outdoor", -3, 5}, {"wall_stylish_outdoor", -3, 6},
    {"wall_stylish_outdoor", -1, -1}, {"wall_stylish_outdoor", -1, 6}, {"wall_stylish_outdoor", 0, -1},
    {"wall_stylish_outdoor", 1, -1}, {"wall_stylish_outdoor", 1, -1}, {"wall_stylish_outdoor", 1, 6},
    {"wall_stylish_outdoor", 3, 6}, {"wall_stylish_outdoor", 4, 6}, {"wall_stylish_outdoor", 6, -2},
    {"wall_stylish_outdoor", 6, -1}, {"wall_stylish_outdoor", 6, 6}, {"wall_stylish_outdoor", 7, -3},
    {"wall_stylish_outdoor", 7, 6}, {"wall_stylish_outdoor", 10, -3}, {"wall_stylish_outdoor", 10, -2},
    {"wall_stylish_outdoor", 10, -1}, {"wall_stylish_outdoor", 10, 0}, {"wall_stylish_outdoor", 10, 1},
    {"wall_stylish_outdoor", 10, 2}, {"wall_stylish_outdoor", 10, 3}, {"wall_stylish_outdoor", 10, 4},
    {"wall_stylish_outdoor", 10, 5}, {"wall_stylish_outdoor", 10, 6}, {"window_stylish_glass", -4, 1},
    {"window_stylish_glass", -2, 0}, {"window_stylish_glass", -2, 5}, {"window_stylish_glass", 0, 5},
    {"window_stylish_glass", 2, -1}, {"window_stylish_glass", 3, -1}, {"window_stylish_glass", 5, -1},
    {"window_stylish_glass", 5, 5}, {"window_stylish_glass", 8, -2}, {"window_stylish_glass", 8, 5},
    {"window_stylish_glass", 9, -2}, {"window_stylish_glass", 9, 5},
};

inline constexpr std::array recipes{
    Recipe{0x0f4, hut_recipe_01}, Recipe{0x0f5, hut_recipe_02}, Recipe{0x0f6, hut_recipe_03},
    Recipe{0x0f7, hut_recipe_04}, Recipe{0x0f8, hut_recipe_05}, Recipe{0x0f9, hut_recipe_06},
    Recipe{0x0fa, hut_recipe_07}, Recipe{0x0fb, hut_recipe_08}, Recipe{0x0fc, hut_recipe_09},
    Recipe{0x0fd, hut_recipe_10}, Recipe{0x0fe, hut_recipe_11}, Recipe{0x0ff, hut_recipe_12},
    Recipe{0x100, hut_recipe_13}, Recipe{0x101, hut_recipe_14}, Recipe{0x102, hut_recipe_15},
    Recipe{0x103, hut_recipe_16}, Recipe{0x104, hut_recipe_17}, Recipe{0x105, hut_recipe_18},
    Recipe{0x106, hut_recipe_19}, Recipe{0x107, hut_recipe_20}, Recipe{0x108, hut_recipe_21},
    Recipe{0x109, hut_recipe_22}, Recipe{0x10a, hut_recipe_23}, Recipe{0x10b, hut_recipe_24},
};

} // namespace castaway::hut_recipes
