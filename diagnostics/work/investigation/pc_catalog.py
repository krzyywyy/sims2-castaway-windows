from ast import literal_eval
from collections import Counter
from pathlib import Path
import json
import re
import sys

root = Path.cwd()
private = root / ".work/investigation"
model = root / ".work/localization-tools"
lit = r'"(?:[^"\\\r\n]|\\.)*"'

def strings(source):
    for match in re.finditer(lit + r"(?:\s+" + lit + r")*", source):
        yield "".join(literal_eval(chunk[0]) for chunk in re.finditer(lit, match[0]))

def read(name):
    return (root / name).read_text(encoding="utf-8")

def calls(source, pattern):
    for call in re.finditer(pattern + r"\(\s*(" + lit + r"(?:\s+" + lit + r")*)", source):
        yield next(strings(call[1]))

def block(source, start, end):
    return source[source.index(start):source.index(end,source.index(start))]

ui = read("native/ui.cpp")
world = read("native/world.cpp")
files = [ui, world, read("native/accessibility.cpp")]
for name in ("window", "keymap", "quickmenu"):
    files += [read(f".work/ps2-native-recomp/host/{name}.cpp")]
csharp = read("accessibility/MenuReader.cs")
codes = "en de fr it es nl da fi nb sv pt el".split()
keys = set()
for source in files:
    keys.update(calls(source, r"(?<![A-Za-z_])(?:tr|locale::format)"))
keys.update(calls(csharp, r"Messages\.(?:Text|Format)"))
keys.update(calls(read("accessibility/Program.cs"), r"Messages\.Text"))
keys.update(strings(block(csharp, "static readonly (Rect Area", "public static MenuReading")))
keys.update(strings(block(ui, "constexpr std::array appearance_descriptions", "struct Panel")))
keys.update(strings(block(ui, "constexpr std::string_view shipwreck_intro", "constexpr pal::Address map_cursor_sample")))
keys.update(strings(block(ui, "constexpr std::array personality_traits", "constexpr std::array appearance_descriptions")))
keys.update(strings(block(ui, "constexpr std::array save_messages", "const auto add = [&]")))
keys.update(strings(block(world, "constexpr std::array category_names", "struct Point")))
keys.update(strings(block(world, "constexpr std::array needs", "std::string message =")))
keys.update(strings(block(world, "constexpr std::array rain_levels", "if (rain < rain_levels.size())")))
keys.update(strings(block(ui, "constexpr std::array skills", "const auto separator =")))
keys.update(strings(block(ui, "constexpr std::array shades", "name += tr")))
for match in re.finditer(r'constexpr std::array labels\{([\s\S]*?)\};', ui):
    keys.update(strings(match[1]))
for match in re.finditer(r'static const char \*const labels\[kChangeableCount\] = \{([\s\S]*?)\};',files[4]):
    if 'Pozycja' in match[1]:
        keys.update(strings(match[1]))
keys.update({"Naciśnij Escape, aby rozpocząć.", "Strzałki", "Menu gry"})
keys.update(strings(block(files[4], "const char *look_name", "const char *look_word").split("#else")[0]))
keys.update(strings(block(files[5], "static constexpr const char *labels[]", "const auto quality")))
keys = {key for key in keys if key.strip() and not re.match(r"^CAS_[a-zA-Z0-9_]+$|^(?:ps2_|skill_)",key)}
protected = re.compile(r"<(?:BUTTON_[0-9A-F]{2}|MOVE_KEYS)>|\{\d+\}")

def format_segment(source, translated):
    trimmed = source.strip()
    translated = translated.strip()
    if trimmed[0] in ".,:":
        translated = trimmed[0] + " " + translated.lstrip(".,: -")
    if trimmed[-1] not in ".!?:":
        translated = translated.rstrip(". ")
    elif translated and translated[-1] not in ".!?:;;":
        translated += trimmed[-1]
    return source[:len(source)-len(source.lstrip())] + translated + source[len(source.rstrip()):]

fixes = {}
for line in (private/"pc_core_translations.tsv").read_text(encoding="utf-8").splitlines():
    if not line or line.startswith("#"):
        continue
    source, *target = line.split("|")
    fixes[source] = dict(zip(codes,target,strict=True))
for line in (private/"pc_english.tsv").read_text(encoding="utf-8").splitlines():
    source, target = line.split("|")
    fixes.setdefault(source,{})["en"] = target
if (private/"pc_catalog_fixes.json").exists():
    for source, target in json.loads((private/"pc_catalog_fixes.json").read_text(encoding="utf-8")).items():
        fixes.setdefault(source,{}).update(target)
translations = {lang: json.loads((model/f"{lang}.json").read_text(encoding="utf-8"))
                if (model/f"{lang}.json").exists() else {} for lang in codes}
additional = sorted({key.strip() for key in keys} - translations["en"].keys())
(private/"pc_catalog_missing.json").write_text(json.dumps(additional,ensure_ascii=False,indent=1),encoding="utf-8")
output = {}
errors = []
draft = "--draft" in sys.argv
for source in sorted(keys):
    output[source] = {}
    for lang in codes:
        human = fixes.get(source, {}).get(lang) or fixes.get(source.strip(), {}).get(lang)
        machine = translations[lang].get(source.strip())
        target = format_segment(source,human or machine) if human or machine else ""
        if not target or Counter(protected.findall(source)) != Counter(protected.findall(target)):
            errors.append((lang,source,target))
            target = source
        output[source][lang] = target
(private/"pc_catalog_errors.json").write_text(json.dumps(errors,ensure_ascii=False,indent=1),encoding="utf-8")
if errors and not draft:
    print(f"{len(errors)} missing or malformed translations")
    sys.exit(1)
target = root/"localization/messages.json"
target.parent.mkdir(exist_ok=True)
target.write_text(json.dumps(output,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(f"{len(output)} messages in {len(codes)+1} languages, {len(errors)} draft entries")
