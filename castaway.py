"""Build and run the local Windows recompilation of Castaway PAL."""

import argparse
from contextlib import closing
from hashlib import file_digest, sha256 as hash_bytes
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parent
WORK = ROOT / ".work"
SOURCE = WORK / "ps2-native-recomp"
TOOLS = WORK / "toolchain"
GEN = WORK / "generated-pal"
VU_RECORDINGS = WORK / "vu-recordings"
LANGUAGES = ("en", "de", "fr", "it", "es", "nl", "da", "fi", "nb", "sv", "pl", "pt", "el")
MESSAGES = ROOT / "localization" / "messages.json"
NATIVE = WORK / "native-build"
EXE = NATIVE / "ps2run.exe"
INSTALL = ROOT / "Gra Windows"
DATA = INSTALL / "Data"
GAME = INSTALL / "The Sims 2 - Bezludna Wyspa.exe"
UPSTREAM = "https://github.com/exoteric33/ps2-native-recomp.git"
REVISION = "2a1cbfe7c355d5a3d6830810879b399868d760c1"
BOOT = "SLES_549.03"
BOOT_SIZE = 4_267_468
BOOT_SHA256 = "590ba37633cc1deee502e6e8269d10a30bf345c2ff7ec0ca5e92840b894151bd"
CLANG_DIR = TOOLS / "llvm-mingw-20260908-ucrt-x86_64"
SDL_DIR = TOOLS / "sdl2" / "SDL2-2.32.10" / "x86_64-w64-mingw32"
WGPU_DIR = SOURCE / "third_party" / "wgpu-native"
DXC_DIR = SOURCE / "third_party" / "dxc"
PRISM_DIR = TOOLS / "prism"
PRISM_BIN = PRISM_DIR / "dynamic" / "release"


def sha256(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def call(*args, cwd=ROOT, **kwargs):
    return subprocess.run(args, cwd=cwd, check=True, **kwargs)


def find_disc(path):
    if path is None:
        candidates = sorted(ROOT.glob("*.iso"))
        if len(candidates) != 1:
            raise ValueError("Wskaż obraz płyty poleceniem --iso ŚCIEŻKA.")
        path = candidates[0]
    return path.resolve(strict=True)


def checkout():
    if not (SOURCE / ".git").exists():
        call("git", "init", SOURCE)
    head = subprocess.run(
        ["git", "rev-parse", "--verify", "HEAD"], cwd=SOURCE,
        text=True, capture_output=True,
    ).stdout.strip()
    if not head:
        call("git", "fetch", "--depth=1", "--no-tags", UPSTREAM, REVISION, cwd=SOURCE)
        call("git", "checkout", "--detach", REVISION, cwd=SOURCE)
    elif head != REVISION:
        raise ValueError(f"Potrzebna jest rewizja {REVISION} w {SOURCE}.")

    patches = sorted((ROOT / "patches").glob("*.patch"))
    # A later patch can edit the context of an earlier one. Find the newest
    # installed patch in this checkout, then apply the remaining patches in order.
    pending = 0
    for index in range(len(patches) - 1, -1, -1):
        if subprocess.run(
            ["git", "apply", "--reverse", "--check", patches[index]], cwd=SOURCE,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        ).returncode == 0:
            pending = index + 1
            break
    for patch in patches[pending:]:
        call("git", "apply", patch, cwd=SOURCE)


def unpack(name, url, digest, destination, probe, members=None):
    if probe.is_file():
        return
    archive = WORK / f"{name}.zip"
    if not archive.exists() or sha256(archive) != digest:
        print(f"Pobieranie {name}", flush=True)
        call("curl.exe", "--fail", "--location", "--silent", "--show-error",
             "--retry", "3", "--output", archive, url)
    if sha256(archive) != digest:
        raise ValueError(f"Niezgodna suma SHA-256 archiwum {name}.")
    destination.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive) as package:
        package.extractall(destination, members)
    if not probe.is_file():
        raise ValueError(f"W archiwum {name} brakuje {probe.name}.")


def build_tools():
    compiler = CLANG_DIR / "bin" / "clang++.exe"
    unpack("llvm-mingw",
           "https://github.com/mstorsjo/llvm-mingw/releases/download/20260908/llvm-mingw-20260908-ucrt-x86_64.zip",
           "1bcf74d06b724aeecaa6412ca85f5b26fb1da770e7cdcefa9263c9c5c3ad34b6",
           TOOLS, compiler)
    unpack("sdl2",
           "https://github.com/libsdl-org/SDL/releases/download/release-2.32.10/SDL2-devel-2.32.10-mingw.zip",
           "f15cff5fca62ec9381a016ef1d42a95c638cd72d2f226ba5781c76fe43dbd1ac",
           TOOLS / "sdl2", SDL_DIR / "bin" / "SDL2.dll")
    unpack("wgpu",
           "https://github.com/gfx-rs/wgpu-native/releases/download/v29.0.1.1/wgpu-windows-x86_64-gnu-release.zip",
           "d471e3614733c1d4ddd61bfd19868356477d0d37bf531bf8c6cb64a7f579bd2a",
           WGPU_DIR, WGPU_DIR / "lib" / "libwgpu_native.a")
    dxc = TOOLS / "dxc" / "bin" / "x64"
    unpack("dxc",
           "https://github.com/microsoft/DirectXShaderCompiler/releases/download/v1.9.2609/dxc_2026_09_29.zip",
           "ad31b1fc8443175d204f77a611fdb3ef2ec42759bdc2f1167368de24a4a7e7f1",
           TOOLS / "dxc", dxc / "dxcompiler.dll")
    DXC_DIR.mkdir(parents=True, exist_ok=True)
    for dll in ("dxcompiler.dll", "dxil.dll"):
        if not (DXC_DIR / dll).exists():
            shutil.copy2(dxc / dll, DXC_DIR)

    cmake_on_path, ninja_on_path = shutil.which("cmake"), shutil.which("ninja")
    if cmake_on_path and ninja_on_path:
        return Path(cmake_on_path), Path(ninja_on_path), compiler

    program_files = Path(os.environ.get("ProgramFiles(x86)", "C:/Program Files (x86)"))
    vswhere = program_files / "Microsoft Visual Studio/Installer/vswhere.exe"
    if vswhere.is_file():
        install = call(
            vswhere, "-latest", "-products", "*", "-requires", "Microsoft.VisualStudio.Component.VC.CMake.Project",
            "-property", "installationPath", text=True, capture_output=True,
        ).stdout.strip()
        if install:
            bundled = Path(install) / "Common7/IDE/CommonExtensions/Microsoft/CMake"
            cmake = bundled / "CMake/bin/cmake.exe"
            ninja = bundled / "Ninja/ninja.exe"
            if cmake.is_file() and ninja.is_file():
                return cmake, ninja, compiler

    cmake = TOOLS / "cmake-4.4.4-windows-x86_64" / "bin" / "cmake.exe"
    unpack("cmake",
           "https://github.com/Kitware/CMake/releases/download/v4.4.4/cmake-4.4.4-windows-x86_64.zip",
           "bace36e94b31c68ab6fa295f26dfa11219e0701cf7c94b0284a7d1cb13dac536",
           TOOLS, cmake)
    ninja = TOOLS / "ninja" / "ninja.exe"
    unpack("ninja", "https://github.com/ninja-build/ninja/releases/download/v1.13.2/ninja-win.zip",
           "07fc8261b42b20e71d1720b39068c2e14ffcee6396b76fb7a795fb460b78dc65",
           ninja.parent, ninja)
    return cmake, ninja, compiler


def read_iso_program(disc):
    spec = importlib.util.spec_from_file_location("ps2_disc", SOURCE / "scripts" / "disc.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    try:
        image = module.Image(disc)
        with closing(image.file):
            config = image.find("SYSTEM.CNF")
            boot = image.find(BOOT)
            if config is None or config[3] > 4096 or boot is None or boot[3] != BOOT_SIZE:
                raise ValueError("Potrzebny jest europejski obraz płyty SLES-54903.")
            contents = module.read_at(image, config[2], 0, config[3]).decode("ascii", errors="replace")
            if not re.search(r"^BOOT2\s*=\s*cdrom0:\\SLES_549\.03;1\s*$", contents, re.I | re.M):
                raise ValueError("Potrzebny jest europejski obraz płyty SLES-54903.")
            program = module.read_at(image, boot[2], 0, boot[3])
    except SystemExit as error:
        raise ValueError(str(error)) from error
    return program


def read_boot_program(source):
    program = (source / "layer0" / BOOT).read_bytes() if source.is_dir() else read_iso_program(source)
    if hash_bytes(program).hexdigest() != BOOT_SHA256:
        raise ValueError("Ta rewizja pliku SLES_549.03 ma inną sumę SHA-256.")
    return program


def import_data(disc):
    if (DATA / "disc_manifest.tsv").is_file():
        read_boot_program(DATA)
        return
    staged = WORK / "windows-game-data"
    extractor = SOURCE / "scripts" / "extract_disc.py"
    call(sys.executable, "-X", "utf8", extractor, "extract", disc, staged, "--skip-existing")
    call(sys.executable, "-X", "utf8", extractor, "verify", disc, staged)
    read_boot_program(staged)
    if not staged.resolve().is_relative_to(ROOT) or not DATA.resolve().is_relative_to(ROOT):
        raise ValueError("Katalog przygotowywanych danych musi znajdować się w katalogu projektu.")
    INSTALL.mkdir(exist_ok=True)
    staged.rename(DATA)


def copy_installed(source, destination):
    pending = destination.with_name(destination.name + ".new")
    shutil.copy2(source, pending)
    pending.replace(destination)


def install_game(disc):
    import_data(disc)
    saves = INSTALL / "Saves"
    saves.mkdir(exist_ok=True)
    previous = WORK / "play"
    for source, target in (("card.ps2", "zapis.dat"), ("card2.ps2", "zapis-2.dat")):
        card = previous / source
        if card.is_file() and not (saves / target).exists():
            copy_installed(card, saves / target)
    for quick in (previous / "states" / "states").glob("quick_*.state"):
        destination = saves / "states" / quick.name
        if not destination.exists():
            destination.parent.mkdir(exist_ok=True)
            copy_installed(quick, destination)
    for file in ("SDL2.dll", "dxcompiler.dll", "dxil.dll", "prism.dll",
                 "prism-license.txt", "prism-nvda-license.txt"):
        copy_installed(NATIVE / file, INSTALL / file)
    copy_installed(SOURCE / "LICENSE", INSTALL / "runtime-license.txt")
    copy_installed(SDL_DIR.parent / "LICENSE.txt", INSTALL / "sdl-license.txt")
    copy_installed(ROOT / "docs" / "Help.html", INSTALL / "Help.html")
    copy_installed(EXE, GAME)
    print(f"Gra Windows gotowa w {GAME}", flush=True)


def build_vector_programs(cmake, tool_build, jobs):
    units = (VU_RECORDINGS / "vu1", VU_RECORDINGS / "vu0")
    captures = sorted(path for unit in units for path in unit.glob("*.bin"))
    if not captures:
        return
    call(cmake, "--build", tool_build, "--parallel", str(jobs), "--target", "vurecomp")
    compiler = tool_build / "vurecomp.exe"
    signature = "\n".join([sha256(compiler), *(
        f"{path.relative_to(VU_RECORDINGS).as_posix()} {sha256(path)}" for path in captures
    )])
    stamp = GEN / ".vu-input"
    if (GEN / "vu1_table.cpp").is_file() and stamp.is_file() and stamp.read_text(encoding="ascii") == signature:
        return
    call(compiler, units[0], GEN, "--vu0-dir", units[1])
    stamp.write_text(signature, encoding="ascii")


def build_messages():
    messages = json.loads(MESSAGES.read_text(encoding="utf-8"))
    lines = []
    for source, translations in sorted(messages.items()):
        if set(translations) != set(LANGUAGES) - {"pl"} or not all(translations.values()):
            raise ValueError(f"Niepełne tłumaczenie: {source}")
        values = [json.dumps(translations[lang], ensure_ascii=False) if lang != "pl" else "nullptr"
                  for lang in LANGUAGES]
        lines.append(f"{{{json.dumps(source, ensure_ascii=False)}, {{{', '.join(values)}}}}},\n")
    header = GEN / "castaway_messages.inc"
    contents = "".join(lines)
    if not header.is_file() or header.read_text(encoding="utf-8") != contents:
        header.write_text(contents, encoding="utf-8", newline="\n")


def build(disc, jobs):
    checkout()
    program = read_boot_program(disc)
    elf = WORK / "castaway-disc" / BOOT
    elf.parent.mkdir(parents=True, exist_ok=True)
    if not elf.is_file() or sha256(elf) != BOOT_SHA256:
        elf.write_bytes(program)
    cmake, ninja, compiler = build_tools()
    prism_library = PRISM_BIN / "lib" / "prism.lib"
    prism_license = PRISM_DIR / "LICENSES" / "prism" / "mpl-2.0.txt"
    unpack("prism",
           "https://github.com/ethindp/prism/releases/download/v0.18.4/prism-windows-x64.zip",
           "623ab4d0efb00d0cd278ed9e6c79c96b60951d285bf2ba8524ce4b718d003520",
           PRISM_DIR, prism_library,
           ("include/prism.h", "include/prism_version.h", "dynamic/release/lib/prism.lib",
            "dynamic/release/bin/prism.dll", "LICENSES/prism/mpl-2.0.txt",
            "LICENSES/nvdaController/lgpl-2.1.txt"))
    flags = (
        "-G", "Ninja", f"-DCMAKE_MAKE_PROGRAM={ninja}", f"-DCMAKE_CXX_COMPILER={compiler}",
        "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_CXX_FLAGS_RELEASE=-O2 -DNDEBUG",
        "-DCMAKE_CXX_FLAGS=-ffp-contract=off", f"-DCMAKE_PREFIX_PATH={SDL_DIR}",
    )
    tool_build = WORK / "recompiler-build"
    translator = tool_build / "eerecomp.exe"
    call(cmake, "-S", SOURCE, "-B", tool_build, *flags)
    call(cmake, "--build", tool_build, "--parallel", str(jobs), "--target", "eerecomp")
    entries = ROOT / "native" / "entries.txt"
    probes = ROOT / "native" / "probes.txt"
    signature = f"{BOOT_SHA256}\n{sha256(translator)}\n{sha256(entries)}\n{sha256(probes)}\n"
    stamp = GEN / ".input"
    if not stamp.exists() or stamp.read_text(encoding="ascii") != signature or not any(GEN.glob("unit_*.cpp")):
        call(translator, elf, "--entries", entries, "--probes", probes, "--out", GEN)
        stamp.write_text(signature, encoding="ascii")
    build_vector_programs(cmake, tool_build, jobs)
    build_messages()
    call(cmake, "-S", SOURCE, "-B", NATIVE, *flags, f"-DPS2_GENERATED={GEN}",
         f"-DCASTAWAY_ACCESSIBILITY_DIR={ROOT / 'native'}",
         f"-DCASTAWAY_PRISM_INCLUDE={PRISM_DIR / 'include'}",
         f"-DCASTAWAY_PRISM_LIBRARY={prism_library}")
    call(cmake, "--build", NATIVE, "--parallel", str(jobs), "--target", "ps2run")
    shutil.copy2(PRISM_BIN / "bin" / "prism.dll", NATIVE)
    shutil.copy2(prism_license, NATIVE / "prism-license.txt")
    shutil.copy2(PRISM_DIR / "LICENSES" / "nvdaController" / "lgpl-2.1.txt",
                 NATIVE / "prism-nvda-license.txt")
    install_game(disc)


def launch(disc, smoke_frames):
    executable = GAME if disc is None else EXE
    if not executable.is_file():
        raise ValueError("Najpierw uruchom Zbuduj.cmd.")
    if disc is not None:
        read_boot_program(disc)
    if disc is None and not smoke_frames:
        return subprocess.run([GAME], cwd=INSTALL).returncode
    directory = WORK / ("test" if smoke_frames else "play")
    directory.mkdir(parents=True, exist_ok=True)
    mode = ["--frames", str(smoke_frames)] if smoke_frames else ["--window"]
    env = os.environ.copy()
    env.setdefault("PS2_WINDOW_TITLE", "The Sims 2: Castaway")
    env.setdefault("CASTAWAY_ACCESSIBILITY", "1")
    env["PS2_EE_LIVE"] = "0"
    env["PS2_VU_LIVE"] = "0"
    creation_flags = 0
    if smoke_frames:
        env["PS2_NO_BEEP"] = "1"
        env["PS2_ONE_THREAD"] = "1"
        creation_flags = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS
    log = directory / "castaway.log"
    disc_option = ["--disc", disc] if disc is not None else []
    with log.open("wb") as output:
        result = subprocess.run(
            [executable, *disc_option, "--game-dir", directory, "--pal", "--no-record",
             "--memcard", directory / "card.ps2", "--memcard2", directory / "card2.ps2",
             "--quick-dir", directory / "states", *mode],
            cwd=directory, env=env, stdout=output, stderr=output,
            timeout=120 if smoke_frames else None, creationflags=creation_flags,
        )
    if smoke_frames and result.returncode == 0:
        trace = log.read_text(encoding="utf-8", errors="replace")
        if not re.search(rf"^\[ee\] stopped after {smoke_frames} frames, .*: frame limit reached$", trace, re.M):
            raise ValueError(f"Test zakończył się przed klatką {smoke_frames}. Dziennik w {log}.")
    print(f"Kod zakończenia {result.returncode}. Dziennik w {log}", flush=True)
    return result.returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "play", "smoke"))
    parser.add_argument("--iso", type=Path)
    parser.add_argument("--jobs", type=int, default=min(6, os.cpu_count() or 1))
    parser.add_argument("--frames", type=int, default=900)
    options = parser.parse_args()
    if options.jobs <= 0 or options.frames <= 0:
        parser.error("--jobs i --frames muszą być dodatnie.")
    try:
        if os.name != "nt":
            raise ValueError("Ten projekt jest przygotowany dla 64-bitowego Windows.")
        if options.action == "build":
            disc = DATA if options.iso is None and (DATA / "disc_manifest.tsv").is_file() else find_disc(options.iso)
            build(disc, options.jobs)
            return 0
        disc = find_disc(options.iso) if options.iso is not None else None
        return launch(disc, options.frames if options.action == "smoke" else 0)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"Błąd. {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
