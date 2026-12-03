bool test_native_walk(ps2::Cpu &cpu, Address actor, Tile tile) {
    constexpr Address go_to_cursor = 0x00325330;
    constexpr Address cursor = 0x00493960;
    const auto menu = load<Address>(pie_menu);
    const auto cursor_position = load<Address>(cursor) + 0xd0;
    if (!in_ram(menu, 0x20) || !in_ram(cursor_position, sizeof(Point))) return false;
    const auto initial = load<Point>(cursor_position);
    const auto proposed = center_of(tile);
    const Point target{proposed.x - 0.5f + load<float>(0x00516a0c), proposed.y - 0.5f + load<float>(0x00516a10), 0};
    const auto prior = load<Address>(actor + 0x52c) - load<Address>(actor + 0x528);
    std::fprintf(stderr, "[native-walk-test] cursor tile %d,%d world %.2f,%.2f originally %.2f,%.2f,%.2f\n",
                 tile.row, tile.column, target.x, target.y, initial.x, initial.y, initial.z);
    store(cursor_position, target);
    game_call(cpu, go_to_cursor, {menu, 1});
    store(cursor_position, initial);
    const auto queued = load<Address>(actor + 0x52c) - load<Address>(actor + 0x528) > prior;
    std::fprintf(stderr, "[native-walk-test] cursor queued %d\n", queued);
    return queued;
}
