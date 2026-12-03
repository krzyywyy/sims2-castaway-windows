import sys
from pal import PalElf

p = PalElf()
targets = {int(s, 16) for s in sys.argv[1:]}
for target in targets:
    print(f"{target:08x}")
    for i, w in enumerate(p.text):
        if w >> 26 in {2, 3} and w & 0x3ffffff == target // 4:
            current = p.start + i * 4
            print(f" {current:08x} fn {p.from_func(current):08x}")
