from pathlib import Path
from struct import unpack_from
import sys


class Sample:
    def __init__(self, path):
        self.path = path
        self.data = path.read_bytes()

    def at(self, address, fmt='I'):
        if not 0x10000 <= address < 0x1fffff0:
            return 0
        return unpack_from('<' + fmt, self.data, 0x5c4 + address)[0]

    def small(self, address, fmt='I'):
        return [self.at(address + i, fmt) for i in range(0, 12, 4)]

    def object_instance(self, obj):
        bridge = self.at(obj + 0x10)
        vt = self.at(bridge)
        if self.at(vt + 0x2c) == 0x344890:
            return bridge + self.at(vt + 0x28, 'h')
        return 0

    def floor_objects(self):
        lot = self.at(0x50c220)
        grid = self.at(lot + 0x28)
        storage = self.at(grid + 8)
        rows, columns = self.small(grid)[:2]
        objects = set()
        for i in range(rows * columns):
            begin, end, _ = self.small(storage + i * 16)
            if 0x10000 <= begin < end < 0x2000000 and end - begin <= 4096:
                objects.update(self.at(slot) for slot in range(begin, end, 4))
        return objects


if __name__ == '__main__':
    series = Path(sys.argv[1])
    snapshots = [Sample(p) for p in sorted(series.glob('*.state'))]
    obj = int(sys.argv[2], 16)
    root = snapshots[0]
    addresses = [('object', obj, 0x270), ('visual', root.object_instance(obj), 0x3d0)]
    for offset in (0x90, 0xb4, 0xfc, 0xf0, 0x100, 0xe8):
        addresses.append((f'field_{offset:x}', root.at(obj + offset), 0x80))
    for name, start, size in addresses:
        if not start:
            continue
        print(name, f'{start:08x}')
        for off in range(0, size, 4):
            times = [snapshot.at(start + off) for snapshot in snapshots]
            if len(set(times)) > 1:
                print(hex(off), ' '.join(f'{value:08x}' for value in times))
