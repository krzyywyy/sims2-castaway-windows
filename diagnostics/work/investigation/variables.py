from pathlib import Path
from struct import unpack_from, unpack, pack
import sys

def show(m, a, n):
    for offset in range(0, n, 0x10):
        word = unpack_from("<4I", m, a+offset)
        nums = unpack_from("<4f", m, a+offset)
        print(f" {offset:04x} " + " ".join(f"{w:08x}" for w in word) +
              "   " + " ".join(f"{f:10.5f}" for f in nums))

for case in sys.argv[2:] or ["idle", "forward", "left", "right"]:
    memory = (Path(__file__).parent / case / "memory.bin").read_bytes()
    r = lambda a: unpack_from("<I",memory,a)[0]
    d = 0x1aec238
    p = r(d+0x7c)
    c = r(d+0x84)
    m = r(p+0x5f0)
    print(case)
    key, offset, size = (sys.argv[1].split(":") + ["0", "100"])[:3]
    addr = dict(d=d, p=p, c=c, m=m, cp=r(c+0x164), lot=r(0x50c220), s=r(p+0xec)).get(key,0)
    if not addr: addr = int(key,16)
    start = addr + int(offset,16)
    print(f" {start:08x}")
    show(memory, start, int(size,16))
