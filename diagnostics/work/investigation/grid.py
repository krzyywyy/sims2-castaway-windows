import math
import struct
import sys
from pathlib import Path

base = Path(__file__).parent / (sys.argv[1] if len(sys.argv) > 1 else "left")
mem = (base / "memory.bin").read_bytes()[:0x2000000]

def u(a):
    return struct.unpack_from("<I", mem, a)[0] if 0 < a < len(mem) - 3 else 0

def s(a):
    return struct.unpack_from("<h", mem, a)[0] if 0 < a < len(mem) - 1 else 0

def f(a):
    return struct.unpack_from("<f", mem, a)[0] if 0 < a < len(mem) - 3 else 0

def ptr(a):
    return 0x10000 <= a < len(mem) - 0x900

ctl = u(0x50c220)
grid = u(ctl + 0x28)
nx, ny = u(grid), u(grid + 4)
storage = u(grid + 8)
direct = 0x1aec238
x, y, z = (f(direct + i) for i in range(8, 20, 4))
print(f"ctl {ctl:08x} grid {grid:08x} {nx}x{ny} storage {storage:08x} at {x:.3f},{y:.3f},{z:.3f}")

def member(obj):
    v = u(obj+0x50)
    offset = s(v+0xb0)
    fn = u(v+0xb4)
    d = u(obj+0x90)
    bridge = u(obj+0x10)
    bvt = u(bridge)
    bfn = u(bvt+0x2c)
    boff = s(bvt+0x28)
    selector = u(obj+0xec)
    def_ = u(selector+0x90)
    data_table = u(selector+0x38)
    data_files = u(data_table+0x1c)
    kind = s(data_table+0x12)
    name = u(def_+0xb0)
    name_field = u(name+4)
    if ptr(u(name_field)):
        pos = u(name_field)
        text = ''.join(chr(s(pos + 2*i) & 65535) for i in range(50)).split('\0')[0]
    else:
        text = ''
    return f"{obj:07x} object table {v:08x} method {fn:08x} {offset:+} bridge {bridge:08x} {bvt:08x} {bfn:08x} {boff:+} data {d:08x} sel {selector:08x} def {def_:08x} kind {kind} blob {data_files:08x} name {name:08x} {name_field:08x} {text!r}"

objects = set()
for row in range(round(y)-7,round(y)+8):
    for col in range(round(x)-7,round(x)+8):
        if not (0<=row<nx and 0<=col<ny):
            continue
        c = storage + (row*ny+col)*16
        start, end = u(c), u(c+4)
        if not (ptr(start) and start<=end<start+0x400):
            continue
        contents = {u(p) for p in range(start,end,4)}
        if contents and (row in range(round(y)-2,round(y)+3) and col in range(round(x)-2,round(x)+3)):
            print(f"cell {col} {row} size {len(contents)}: {' '.join(f'{p:07x}' for p in sorted(contents))}")
        objects |= contents
print(f"{len(objects)} unique objects in neighborhood")
for p in sorted(objects):
    print(member(p))
