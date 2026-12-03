from pathlib import Path
from struct import unpack_from
import sys

mem = (Path(__file__).parent / "left/memory.bin").read_bytes()
for address in sys.argv[1:]:
    vt, n = (address.split(":") + ["15"])[:2]
    vt, n = int(vt,16), int(n,16)
    print(f"{vt:08x}")
    for i in range(n):
        offset, _, fn = unpack_from("<hhI", mem, vt+8*i)
        print(f" +{i*8:03x} {offset:4d} {fn:08x}")
