from contextlib import closing
from pathlib import Path
from struct import unpack_from
import re
import sys

from PIL import Image, ImageDraw


root = Path(__file__).resolve().parents[2]
private = Path(__file__).resolve().parent
sys.path.insert(0, str(root / '.work/ps2-native-recomp/scripts'))
from disc import Image as Disc, read_at


def table(data, name):
    count, = unpack_from('<I', data)
    offsets = unpack_from(f'<{count + 1}I', data, 4)
    for i in range(0, count, 2):
        if data[offsets[i]:offsets[i + 1]].rstrip(b'\0') == name:
            start = offsets[i + 1]
            size, = unpack_from('<I', data, start + 4)
            hashes = unpack_from(f'<{size}I', data, start + 20)
            locations = unpack_from(f'<{size * 2}I', data, start + 20 + size * 4)
            return dict(zip(hashes, zip(locations[::2], locations[1::2])))
    raise ValueError(f'Table {name!r} missing')


def arc_record(record, magic):
    if record[4:8] != magic:
        raise ValueError(f'Arc type {record[4:8]!r} differs from {magic!r}')
    name_length, = unpack_from('<I', record, 12)
    next_field = 16 + name_length
    name = record[16:next_field].rstrip(b'\0').decode('ascii')
    length, = unpack_from('<I', record, next_field)
    return name, record[next_field + 4:next_field + 4 + length]


def untile(data, width, height):
    result = bytearray(width * height)
    for y in range(height):
        for x in range(width):
            block = (y & ~15) * width + (x & ~15) * 2
            swap = (((y + 2) >> 2) & 1) * 4
            row = (((y & ~3) >> 1) + (y & 1)) & 7
            column = row * width * 2 + ((x + swap) & 7) * 4
            byte = ((y >> 1) & 1) + ((x >> 2) & 2)
            result[y * width + x] = data[block + column + byte]
    return result


def decode(payload, first_palette=False, tiled=False, permute_palette=False):
    width, height = unpack_from('<HH', payload, 16)
    if width < 1 or height < 1 or payload[26] != 8:
        raise ValueError(f'Unhandled texture {width}x{height} depth {payload[26]}')
    image_bytes = width * height
    if first_palette:
        palette = payload[32:1056]
        data = payload[1056:1056 + image_bytes]
    else:
        data = payload[32:32 + image_bytes]
        palette = payload[32 + image_bytes:32 + image_bytes + 1024]
    if tiled:
        data = untile(data, width, height)
    output = bytearray()
    for index in data:
        if permute_palette:
            index = (index & 0xe7) | ((index & 8) << 1) | ((index & 16) >> 1)
        r, g, b, a = palette[index * 4:index * 4 + 4]
        output.extend((r, g, b, min(255, a * 2)))
    return Image.frombytes('RGBA', (width, height), bytes(output)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)


def main():
    disc_file, = root.glob('*.iso')
    image = Disc(disc_file)
    with closing(image.file):
        index = (private / 'disc-files/DATA/INDEX.IND').read_bytes()
        shaders = table(index, b'Shaders')
        textures = table(index, b'Textures')
        shader_file = image.find('DATA/SHADERS.ARC')
        texture_file = image.find('DATA/TEXTURES.ARC')

        pattern = None
        modes = [(False, False, False)]
        if sys.argv[1] == '--pattern':
            pattern = re.compile(sys.argv[2])
            ids = shaders.keys()
        elif sys.argv[1] == '--decode':
            ids = [int(s, 16) for s in sys.argv[2:]]
            modes = [(pal, tiled, swizzle) for pal in (False, True) for tiled in (False, True)
                     for swizzle in (False, True)]
        else:
            ids = [int(s, 16) for s in sys.argv[1:]]

        icons = []
        archive = read_at(image, shader_file[2], 0, shader_file[3])
        for key in ids:
            if key not in shaders:
                if not pattern:
                    print(f'{key:08x} no shader record')
                continue
            start, length = shaders[key]
            name, _ = arc_record(archive[start:start + length], b'RDHS')
            if pattern and not pattern.fullmatch(name):
                continue
            print(f'{key:08x} {name}')
            if key not in textures:
                continue
            start, length = textures[key]
            _, payload = arc_record(read_at(image, texture_file[2], start, length), b'LFXT')
            if len(payload) < 32 or payload[26] != 8:
                continue
            for mode in modes:
                icons.append((f'{key:08x}', name, decode(payload, *mode)))

        if icons:
            columns = min(8, len(icons))
            sheet = Image.new('RGB', (columns * 136, ((len(icons) + columns - 1) // columns) * 118), '#b7bdb4')
            draw = ImageDraw.Draw(sheet)
            for i, (key, name, icon) in enumerate(icons):
                x, y = i % columns * 136, i // columns * 118
                icon = icon.resize((84, 84), Image.Resampling.NEAREST)
                sheet.paste(icon, (x + (136 - icon.width) // 2, y + 26), icon)
                draw.text((x + 5, y + 2), key, fill='#172018')
                draw.text((x + 5, y + 14), name.removesuffix('_icon')[:24], fill='#172018')
            sheet.save(private / 'current-icons.png')


if __name__ == '__main__':
    main()
