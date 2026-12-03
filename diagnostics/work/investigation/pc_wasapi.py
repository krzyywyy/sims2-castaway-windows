from pathlib import Path
import os, subprocess, sys

root = Path.cwd()
private = root/'.work/investigation'
script = (private/'pc_keyboard_driver.py').read_text(encoding='utf-8')
prefix = script.split("replace('castaway::access::is_enabled()",1)[0]
tail = script[script.index("test_src = test/'window.cpp'"):script.index('actual = next(')]
prefix = prefix.replace("test = root / '.work/investigation/pc-keyboard-driver'", "test = root / '.work/investigation/pc-audio-private'")
# No PCM from this private executable reaches the user's headphones.
before = 'audio_seconds(), mix_beep);'
after = 'audio_seconds(), mix_beep);\n    SDL_memset(stream, 0, static_cast<std::size_t>(length));'
code = prefix + 'replace('+repr(before)+', '+repr(after)+')\n' + tail
exec(code)
env = dict(os.environ,CASTAWAY_TEST_EXE=str(exe),CASTAWAY_BENCH_AUDIO='wasapi')
suite = sys.argv[1:] or ['wasapi', 'forest', 'temple', 'summit', 'crystal', 'pirate-cave', 'tidal', 'ending']
out = subprocess.run([sys.executable,'-X','utf8',str(private/'pc_performance.py'),*suite],
                     cwd=root,env=env,creationflags=flags)
raise SystemExit(out.returncode)
