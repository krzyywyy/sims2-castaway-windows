from pathlib import Path
from struct import unpack_from
import re
import sys

data = (Path(__file__).parent/'disc-files'/'DATA'/'EDITHTRE.ARC').read_bytes()
records = []
for match in re.finditer(b'HTDE\xff\xff\xff\xff', data):
    start = match.start()
    length = unpack_from('<I', data, start + 8)[0]
    if length > 100:
        continue
    name = data[start + 12:start + 12 + length].rstrip(b'\0').decode('ascii', errors='replace')
    body_len = unpack_from('<I', data, start + 12 + length)[0]
    body = start + 16 + length
    if data[body:body + 12] != b'IFF FILE 2.5':
        continue
    records.append((name, body, body_len))

names = {section.casefold(): (start, length) for section, start, length in records}
if len(sys.argv) < 3:
    print('\n'.join(name for name, _, _ in records if re.search(sys.argv[1], name, re.I)))
    exit()

start, length = names[sys.argv[1].casefold()]
for match in re.finditer(b'BHAV', data[start:start + length]):
    at = start + match.start()
    size, tree_id, flags = unpack_from('>IHH', data, at + 4)
    name = data[at + 12:at + 76].split(b'\0', 1)[0].decode('ascii', errors='replace')
    if not re.search(sys.argv[2], name, re.I):
        continue
    version, count = unpack_from('<HH', data, at + 76)
    if version != 0x8002 or size != 88 + count * 12:
        print(hex(at), hex(tree_id), name, 'unsupported format', hex(version), count, size)
        continue
    print(hex(at), hex(tree_id), name)
    for i in range(count):
        offset = at + 88 + i * 12
        opcode, yes, no = unpack_from('<HBB', data, offset)
        args = data[offset + 4:offset + 12]
        formatted = args.hex(' ')
        if opcode == 2:
            lhs, rhs = unpack_from('<hh', args)
            formatted = f'lhs={args[6]:02x}:{lhs:<6} op={args[5]:02x} rhs={args[7]:02x}:{rhs:<6} sign={args[4]}'
        print(f'{i:02x} {opcode:04x} {yes:02x} {no:02x} {formatted}')
