from pathlib import Path
import re
import sys

harness = Path(__file__).with_name('world_ui.py')
exec(harness.read_text(encoding='utf-8').split('with log.open', 1)[0])

beach_tests = {'recipes', 'menus', 'motives', 'sections', 'plans', 'goals', 'map', 'collect'}
if mode in beach_tests:
    state = sorted((harness.parent/'ui-workbench/states/states').glob('*.state'))[-1]
elif mode == 'crew':
    state = work/'crew-live/crew.state'
elif mode in {'crew-two', 'crew-gender'}:
    state = work/'crew-live/crew-accepted.state'
elif mode == 'crew-start':
    state = max((harness.parent/'ui-crew-two/states').glob('*.state'))
elif mode in {'name', 'cas', 'crew-cosmetic'}:
    state = work/'crew-live/editor.state'
elif mode == 'sleep':
    state = min((harness.parent/'ui-collect/states').glob('*.state'))
elif mode == 'skip':
    state = harness.parent/'skip'/'tutorial.state'
elif mode in {'campfire', 'rest-goals'}:
    state = harness.parent/'rest'/'progress.state'
elif mode == 'after-fire':
    state = max((harness.parent/'ui-campfire/states').glob('*.state'))
elif mode == 'light':
    state = max((harness.parent/'ui-after-fire/states').glob('*.state'))
elif mode in {'light-goals', 'spear', 'tool-plans', 'bamboo'}:
    state = max((harness.parent/'ui-light/states').glob('*.state'))
elif mode == 'craft-spear':
    state = max((harness.parent/'ui-bamboo/states').glob('*.state'))
elif mode == 'equip-spear':
    state = max((harness.parent/'ui-craft-spear/states').glob('*.state'))
elif mode in {'fish', 'fish-action', 'explore'}:
    state = max((harness.parent/'ui-equip-spear/states').glob('*.state'))
elif mode in {'catch', 'scanner-stab', 'fish-cue'}:
    state = max((harness.parent/'ui-fish-action/states').glob('*.state'))
elif mode in {'jungle', 'lagoon', 'dock'}:
    state = max((harness.parent/'ui-explore/states').glob('*.state'))
elif mode == 'cook':
    state = max((harness.parent/'ui-fish-cue/states').glob('*.state'))
elif mode == 'cook-fish':
    state = max((harness.parent/'ui-cook/states').glob('*.state'))
elif mode == 'dock-raft':
    state = max((harness.parent/'ui-dock/states').glob('*.state'))
elif mode in {'raft-plan', 'map-dock', 'raft-materials', 'pause-inventory'}:
    state = max((harness.parent/'ui-dock-raft/states').glob('*.state'))
elif mode == 'map-step':
    state = max((harness.parent/'ui-map-dock/states').glob('*.state'))
elif mode == 'jungle-materials':
    state = max((harness.parent/'ui-map-step/states').glob('*.state'))
elif mode == 'jungle-remaining':
    state = max((harness.parent/'ui-jungle-materials/states').glob('*f038819.state'))
elif mode in {'jungle-plant', 'jungle-bamboo-leaves', 'personal-skills'}:
    state = (max((harness.parent/'ui-jungle-remaining/states').glob('*f043229.state')) if mode == 'jungle-plant'
             else max((harness.parent/'ui-jungle-plant/states').glob('*.state')))
elif mode == 'native-save':
    state = harness.parent/'watch-save-row'/'snapshot.state'
elif mode == 'campaign-save':
    state = max((harness.parent/'ui-west-recovered-supplies/states').glob('*.state'))
elif mode in {'campaign-resume', 'campaign-credits', 'west-recreation', 'west-conch'}:
    state = max((harness.parent/'ui-west-recovered-supplies/states').glob('*.state'))
elif mode == 'west-conch-reuse':
    state = max((folder/'states').glob('*.state'), default=None)
    state = state or max((harness.parent/'ui-west-conch/states').glob('*.state'))
elif mode in {'west-health-lumber', 'west-harvest-reason'}:
    source = 'west-conch-reuse' if mode == 'west-health-lumber' else 'west-recovered-supplies'
    state = max((harness.parent/f'ui-{source}/states').glob('*.state'))
elif mode == 'raft-build':
    state = max((harness.parent/'ui-jungle-to-dock/states').glob('*.state'))
elif mode == 'raft-trained':
    state = max((harness.parent/'ui-dock-roof/states').glob('*.state'))
elif mode == 'raft-healthy':
    state = max((harness.parent/'ui-dock-roof/states').glob('*f081710.state'))
elif mode == 'raft-coconut-rest':
    state = max((harness.parent/'ui-raft-trained/states').glob('*f083295.state'))
elif mode == 'west-jungle':
    state = max((harness.parent/'ui-raft-coconut-rest/states').glob('*f088732.state'))
elif mode == 'airplane-radio':
    state = max((harness.parent/'ui-west-jungle/states').glob('*.state'))
elif mode == 'cave-stones':
    state = max((harness.parent/'ui-airplane-radio/states').glob('*f091014.state'))
elif mode in {'cave-exit', 'cave-rested'}:
    state = max((harness.parent/'ui-cave-stones/states').glob('*.state'))
elif mode == 'cave-mat':
    state = max((harness.parent/'ui-cave-rested/states').glob('*f095809.state'))
elif mode == 'cave-toilet':
    state = max((harness.parent/'ui-cave-mat/states').glob('*f096665.state'))
elif mode == 'cave-ascent':
    state = max((harness.parent/'ui-cave-toilet/states').glob('*f097927.state'))
elif mode == 'cave-gorge':
    state = max((harness.parent/'ui-cave-ascent/states').glob('*.state'))
elif mode == 'bed-plan':
    state = max((harness.parent/'ui-cave-ascent/states').glob('*.state'))
elif mode == 'bed-resources':
    state = max((harness.parent/'ui-cave-ascent/states').glob('*.state'))
elif mode == 'bed-build':
    state = max((harness.parent/'ui-bed-resources/states').glob('*.state'))
elif mode in {'bed-rest', 'bed-ascent'}:
    state = max((harness.parent/f'ui-{("bed-build" if mode == "bed-rest" else "bed-rest")}/states').glob('*.state'))
elif mode in {'skull-resources', 'skull-exits'}:
    state = max((harness.parent/'ui-bed-ascent/states').glob('*.state'))
elif mode == 'skull-fibers':
    state = max((harness.parent/'ui-skull-resources/states').glob('*.state'))
elif mode == 'skull-west':
    state = max((harness.parent/'ui-skull-fibers/states').glob('*.state'))
elif mode in {'river-canyon', 'river-bridge'}:
    state = max((harness.parent/'ui-skull-west/states').glob('*.state'))
elif mode == 'river-bed-supplies':
    state = max((harness.parent/'ui-river-canyon/states').glob('*.state'))
elif mode == 'river-bed':
    state = max((harness.parent/'ui-river-bed-supplies/states').glob('*.state'))
elif mode == 'river-east':
    state = max((harness.parent/'ui-river-bed/states').glob('*.state'))
elif mode == 'jungle-transmitter':
    state = max((harness.parent/'ui-river-east/states').glob('*.state'))
elif mode == 'canoe-plan':
    state = max((harness.parent/'ui-jungle-transmitter/states').glob('*.state'))
elif mode in {'canoe-requirements', 'island-workshop', 'island-return'}:
    state = max((harness.parent/'ui-canoe-plan/states').glob('*.state'))
elif mode in {'workbench-tools', 'beach-axe-supplies'}:
    state = max((harness.parent/'ui-island-return/states').glob('*.state'))
elif mode == 'bench-axe':
    state = max((folder/'states').glob('*.state'), default=None)
    state = state or max((harness.parent/'ui-beach-axe-supplies/states').glob('*.state'))
elif mode == 'bench-rope':
    state = max((harness.parent/'ui-bench-axe/states').glob('*.state'))
elif mode == 'jungle-lumber':
    state = max((harness.parent/'ui-bench-rope/states').glob('*.state'), default=None)
    state = state or max((harness.parent/'ui-bench-axe/states').glob('*.state'))
elif mode == 'jungle-bench-materials':
    state = max((harness.parent/'ui-jungle-lumber/states').glob('*.state'))
elif mode == 'jungle-bench-finish':
    material_checkpoint = max((folder/'states').glob('*.state'), default=None)
    state = material_checkpoint or max((harness.parent/'ui-jungle-bench-materials/states').glob('*f151985.state'))
elif mode == 'coconut-reposition':
    state = max((harness.parent/'ui-jungle-bench-materials/states').glob('*f149243.state'))
elif mode == 'west-bench-supplies':
    west_checkpoint = max((folder/'states').glob('*.state'), default=None)
    state = west_checkpoint or max((harness.parent/'ui-jungle-bench-finish/states').glob('*f152548.state'))
elif mode == 'skull-bench-materials':
    state = max((harness.parent/'ui-west-bench-supplies/states').glob('*.state'))
elif mode in {'skull-vines-stock', 'west-swim'}:
    state = max((harness.parent/'ui-skull-bench-materials/states').glob('*f160101.state'))
elif mode == 'west-recovered-supplies':
    state = max((harness.parent/'ui-west-swim/states').glob('*.state'))
elif mode == 'skull-recovered-materials':
    state = max((harness.parent/'ui-west-wood-recovered/states').glob('*.state'))
elif mode == 'west-wood-recovered':
    state = max((harness.parent/'ui-west-health-lumber/states').glob('*.state'))
elif mode == 'island-bamboo-bench':
    state = max((harness.parent/'ui-skull-recovered-materials/states').glob('*.state'), default=None)
    state = state or max((harness.parent/'ui-skull-bench-materials/states').glob('*.state'), default=None)
    state = state or max((harness.parent/'ui-west-bench-supplies/states').glob('*.state'))
elif mode == 'west-rope':
    state = max((harness.parent/'ui-island-bamboo-bench/states').glob('*.state'))
elif mode == 'west-rope-batch':
    state = max((folder/'states').glob('*.state'), default=None)
    state = state or max((harness.parent/'ui-west-rope/states').glob('*.state'))
elif mode == 'west-shaker':
    state = max((harness.parent/'ui-west-rope-batch/states').glob('*.state'))
elif mode == 'west-shaker-play':
    state = max((harness.parent/'ui-west-shaker/states').glob('*.state'))
elif mode == 'west-shaker-resume':
    state = max((harness.parent/'ui-west-shaker-play/states').glob('*.state'))
elif mode == 'west-shaker-music':
    state = min((harness.parent/'ui-west-shaker-resume/states').glob('*.state'))
elif mode == 'west-recover-conch':
    state = max((harness.parent/'ui-west-shaker/states').glob('*.state'))
elif mode == 'island-lumber':
    state = max((slot for stage in ('west-shaker-music', 'west-shaker-resume', 'west-recover-conch')
                 for slot in (harness.parent/f'ui-{stage}/states').glob('*.state')),
                key=lambda slot: slot.stat().st_mtime, default=None)
    state = state or max((harness.parent/'ui-west-shaker/states').glob('*.state'), default=None)
    state = state or max((harness.parent/'ui-west-rope-batch/states').glob('*.state'), default=None)
    state = state or max((harness.parent/'ui-west-rope/states').glob('*.state'), default=None)
    state = state or max((harness.parent/'ui-island-bamboo-bench/states').glob('*.state'))
elif mode == 'skull-jute-canoe':
    state = max((harness.parent/'ui-island-lumber/states').glob('*.state'))
elif mode == 'island-rest':
    state = max((harness.parent/'ui-island-lumber/states').glob('*.state'))
elif mode == 'cave-yoga':
    state = max((harness.parent/'ui-island-rest/states').glob('*f218919.state'))
elif mode == 'cave-yoga-resume':
    state = max((harness.parent/'ui-cave-yoga/states').glob('*.state'))
elif mode == 'cave-yoga-batch':
    state = max((folder/'states').glob('*.state'), default=None)
    state = state or max((harness.parent/'ui-cave-yoga-resume/states').glob('*.state'))
elif mode == 'island-training':
    state = max((harness.parent/'ui-island-rest/states').glob('*.state'), default=None)
    state = state or max((harness.parent/'ui-island-lumber/states').glob('*.state'))
elif mode in {'east-canoe-check', 'east-canoe-build'}:
    state = max((harness.parent/'ui-cave-yoga-batch/states').glob('*.state'), default=None)
    state = state or max((harness.parent/'ui-island-training/states').glob('*.state'), default=None)
    state = state or max((harness.parent/'ui-island-lumber/states').glob('*.state'))
elif mode == 'east-canoe-board':
    state = max((harness.parent/'ui-east-canoe-build/states').glob('*.state'))
elif mode == 'east-canoe-bed':
    state = max((harness.parent/'ui-east-canoe-board/states').glob('*.state'))
elif mode == 'volcano-coast':
    state = max((harness.parent/'ui-east-canoe-bed/states').glob('*.state'))
elif mode == 'volcano-cliff':
    state = max((harness.parent/'ui-volcano-coast/states').glob('*.state'))
elif mode == 'volcano-geyser':
    state = max((harness.parent/'ui-volcano-cliff/states').glob('*.state'))
elif mode == 'volcano-vent':
    state = max((harness.parent/'ui-volcano-geyser/states').glob('*.state'))
elif mode == 'volcano-tools':
    state = max((folder/'states').glob('*.state'), default=None)
    state = state or max((harness.parent/'ui-volcano-vent/states').glob('*.state'))
elif mode == 'volcano-tool-plans':
    state = max((harness.parent/'ui-volcano-tools/states').glob('*.state'))
elif mode == 'volcano-technical':
    state = max((harness.parent/'ui-volcano-tools/states').glob('*.state'))
elif mode in {'volcano-roofs', 'volcano-roof-rest', 'volcano-tools-craft'}:
    source = {'volcano-roofs': 'volcano-technical', 'volcano-roof-rest': 'volcano-roofs',
              'volcano-tools-craft': 'volcano-rope-last'}[mode]
    state = max((folder/'states').glob('*.state'), default=None) if mode == 'volcano-roofs' else None
    state = state or max((harness.parent/f'ui-{source}/states').glob('*.state'))
elif mode == 'volcano-rope-finish':
    state = max((harness.parent/'ui-volcano-roof-rest/states').glob('*.state'))
elif mode == 'volcano-rope-last':
    state = max((harness.parent/'ui-volcano-rope-finish/states').glob('*.state'))
elif mode == 'volcano-chisel':
    state = max((harness.parent/'ui-volcano-tools-craft/states').glob('*.state'))
elif mode == 'volcano-open-vent':
    state = max((harness.parent/'ui-volcano-chisel/states').glob('*.state'), default=None)
    state = state or max((harness.parent/'ui-volcano-tools-craft/states').glob('*.state'))
elif mode == 'volcano-vent-sides':
    state = max((harness.parent/'ui-volcano-open-vent/states').glob('*.state'))
elif mode == 'volcano-vent-trace':
    state = max((harness.parent/'ui-volcano-vent-sides/states').glob('*.state'))
elif mode in {'volcano-vent-route', 'volcano-vent-coordinates', 'volcano-ancient-door', 'volcano-geyser-gate'}:
    state = max((harness.parent/'ui-volcano-open-vent/states').glob('*f313309.state'))
elif mode == 'volcano-vent-rest':
    state = max((harness.parent/'ui-volcano-geyser-gate/states').glob('*f317228.state'))
elif mode == 'volcano-vent-high-energy':
    state = max((harness.parent/'ui-volcano-vent-rest/states').glob('*f320737.state'))
elif mode in {'river-bed-upgrade', 'river-bed-upgrade-build'}:
    state = max((harness.parent/'ui-volcano-vent-high-energy/states').glob('*.state'))
elif mode == 'hieroglyph-third':
    state = max((harness.parent/'ui-volcano-vent-rest/states').glob('*f322070.state'))
elif mode == 'hieroglyph-second':
    state = max((harness.parent/'ui-hieroglyph-third/states').glob('*.state'))
elif mode == 'hieroglyph-first':
    state = max((harness.parent/'ui-hieroglyph-second/states').glob('*.state'))
elif mode == 'hieroglyph-first-resume':
    state = max((harness.parent/'ui-hieroglyph-first/states').glob('*f332867.state'))
elif mode == 'hieroglyph-recover':
    state = max((harness.parent/'ui-temple-stele/states').glob('*f339303.state'))
elif mode == 'temple-stele':
    state = max((harness.parent/'ui-hieroglyph-recover/states').glob('*.state'))
elif mode == 'temple-inspect':
    state = max((harness.parent/'ui-temple-stele/states').glob('*f337789.state'))
elif mode == 'temple-open':
    state = max((harness.parent/'ui-temple-stele/states').glob('*.state'))
elif mode == 'temple-enter':
    state = max((harness.parent/'ui-temple-open/states').glob('*.state'))
elif mode == 'temple-retry':
    state = max((harness.parent/'ui-temple-enter/states').glob('*.state'))
elif mode == 'temple-summit':
    state = max((harness.parent/'ui-temple-retry/states').glob('*.state'))
elif mode == 'temple-forge':
    state = max((harness.parent/'ui-temple-retry/states').glob('*.state'))
elif mode == 'forge-plans':
    state = max((harness.parent/'ui-temple-forge/states').glob('*.state'))
elif mode == 'summit-radio':
    state = max((harness.parent/'ui-temple-summit/states').glob('*.state'))
elif mode == 'summit-sos':
    state = max((harness.parent/'ui-summit-radio/states').glob('*.state'))
elif mode == 'summit-return':
    state = max((harness.parent/'ui-summit-sos/states').glob('*.state'))
elif mode == 'pole-unlock':
    state = max((harness.parent/'ui-temple-stele/states').glob('*.state'))
elif mode == 'pole-craft':
    state = max((harness.parent/'ui-pole-unlock/states').glob('*.state'))
elif mode == 'pole-book':
    state = max((harness.parent/'ui-cook-fish/states').glob('*.state'))
elif mode == 'pole-early':
    state = max((folder/'states').glob('*.state'), default=None)
    state = state or max((harness.parent/'ui-cook-fish/states').glob('*.state'))
elif mode == 'pole-roof':
    state = max((harness.parent/'ui-pole-early/states').glob('*.state'))
elif mode == 'pole-plan':
    state = max((harness.parent/'ui-pole-roof/states').glob('*.state'))
elif mode == 'pole-resources':
    state = min((harness.parent/'ui-pole-plan/states').glob('*.state'))
elif mode == 'pole-training':
    state = max((harness.parent/'ui-pole-resources/states').glob('*.state'))
elif mode == 'pole-cast':
    state = max((harness.parent/'ui-pole-craft/states').glob('*.state'))
elif mode == 'pole-start':
    state = min((harness.parent/'ui-pole-cast/states').glob('*.state'))
elif mode == 'raft-cross':
    checkpoint = max((folder/'states').glob('*.state'), default=None)
    state = checkpoint or max((harness.parent/'ui-raft-trained/states').glob('*.state'))
elif mode == 'raft-board':
    state = max((harness.parent/'ui-raft-cross/states').glob('*.state'))
elif mode == 'raft-rest':
    state = max((harness.parent/'ui-raft-cross/states').glob('*.state'))
elif mode == 'jungle-rest-for-raft':
    state = max((harness.parent/'ui-raft-cross/states').glob('*.state'))
elif mode in {'dock-meal', 'dock-plate-stock', 'dock-cook-controls'}:
    state = max((harness.parent/'ui-raft-cross/states').glob('*f085308.state'))
elif mode == 'dock-reopen-menus':
    state = max((harness.parent/'ui-dock-cook-controls/states').glob('*f086675.state'))
elif mode == 'dock-drink':
    state = max((harness.parent/'ui-dock-meal/states').glob('*.state'))
elif mode == 'roof-build':
    state = max((harness.parent/'ui-raft-build/states').glob('*.state'))
elif mode == 'roof-finish':
    state = max((harness.parent/'ui-roof-build/states').glob('*.state'))
elif mode == 'roof-materials':
    state = max((harness.parent/'ui-roof-materials/states').glob('*f059898.state'))
elif mode == 'roof-training':
    state = max((harness.parent/'ui-roof-materials/states').glob('*.state'))
elif mode == 'dock-fire':
    checkpoint = max((folder/'states').glob('*.state'), default=None)
    state = checkpoint or max((harness.parent/'ui-roof-training/states').glob('*.state'))
elif mode == 'dock-roof':
    state = max((harness.parent/'ui-dock-fire/states').glob('*.state'))
elif mode == 'jungle-recover':
    state = max((harness.parent/'ui-jungle-bamboo-leaves/states').glob('*f046649.state'))
elif mode == 'beach-recovery':
    state = max((harness.parent/'ui-jungle-bamboo-leaves/states').glob('*f046649.state'))
elif mode == 'beach-rest':
    state = max((harness.parent/'ui-beach-recovery/states').glob('*.state'))
elif mode == 'jungle-provisions':
    state = max((harness.parent/'ui-jungle-recover/states').glob('*f053119.state'))
elif mode == 'jungle-to-dock':
    state = max((harness.parent/'ui-jungle-to-dock/states').glob('*f053900.state'))
elif mode == 'catch-inv':
    state = max((harness.parent/'ui-catch/states').glob('*.state'))
elif mode != 'beach':
    raise ValueError(mode)
if len(sys.argv) > 2:
    state = Path(sys.argv[2]).resolve(strict=True)
cmd[-1] = state
cmd[cmd.index('--quick-dir') + 1] = folder
if mode in {'campaign-resume', 'campaign-credits'}:
    cmd[cmd.index('--memcard') + 1] = harness.parent/'ui-campaign-save/card.ps2'
    cmd = cmd[:-2]

def send(code, seconds=1, extended=False, explain=False):
    print(f'key {code:#04x}', flush=True)
    key(hwnd, code, extended)
    time.sleep(seconds)
    if explain:
        key(hwnd, 0x75)
        time.sleep(1)

def tap_menu(code, duration=.055):
    scan = u.MapVirtualKeyW(code, 0) << 16 | 1 << 24 | 1
    assert u.PostMessageW(hwnd, 0x100, code, scan)
    time.sleep(duration)
    assert u.PostMessageW(hwnd, 0x101, code, scan | 3 << 30)
    time.sleep(.65)


def quick_save():
    for _ in range(3):
        start = log.stat().st_size
        send(0x74, .3)
        try:
            wait_log('Utworzono szybki zapis.', start=start, timeout=5)
            return
        except RuntimeError:
            if p.poll() is not None:
                raise
    raise RuntimeError('Quick save failed three times')


def hold(letter, seconds):
    code = ord(letter)
    scan = u.MapVirtualKeyW(code, 0) << 16 | 1
    assert u.PostMessageW(hwnd, 0x100, code, scan)
    time.sleep(seconds)
    assert u.PostMessageW(hwnd, 0x101, code, scan | 3 << 30)

def relocate(phrase, different_side=False):
    for attempt in range(4):
        start = log.stat().st_size
        if different_side:
            switch_category(hwnd, 0x2e)
        else:
            send(0x2e, .22, extended=True)
        until = time.monotonic() + 4
        while time.monotonic() < until:
            rows = log.read_bytes()[start:].decode('utf8', errors='replace').splitlines()
            dismissed = False
            for row in rows:
                if not row.startswith('[prism] NVDA status=0'):
                    continue
                if 'Przeniesiono Sima.' in row or 'Cel w zasięgu.' in row:
                    print(row, flush=True)
                    return
                if 'Wybrano. OK' in row:
                    time.sleep(1.0)
                    send(0x20, 1.5)
                    dismissed = True
                    break
            if dismissed:
                break
            time.sleep(.15)
    raise RuntimeError(f'Unable to move to {phrase}')

def wait_with_ok(word, start, match='[prism] NVDA status=0', timeout=18, spoken=''):
    until = time.monotonic() + timeout
    offset = start
    while time.monotonic() < until:
        data = log.read_bytes()
        for row in data[offset:].decode('utf8', errors='replace').splitlines():
            prism_message = row.startswith('[prism] NVDA status=0')
            if (row.startswith(match) and word in row) or (spoken and prism_message and spoken in row):
                print(row, flush=True)
                return row
            if prism_message and 'Wybrano. OK' in row:
                send(0x20, .7)
        offset = len(data)
        time.sleep(.1)
    raise RuntimeError(f'Timed out waiting for {word}')

def select_group(name, key_code=0x22):
    prefixes = tuple('[prism] NVDA status=0 ' + label for label in ('Obiekty.', 'Simowie.', 'Czynności.', 'Przejścia.'))
    for _ in range(4):
        start = log.stat().st_size
        switch_category(hwnd, key_code)
        until = time.monotonic() + 8
        while time.monotonic() < until:
            rows = log.read_bytes()[start:].decode('utf8', errors='replace').splitlines()
            selected = next((row for row in reversed(rows) if row.startswith(prefixes)), '')
            if selected.startswith('[prism] NVDA status=0 ' + name):
                return selected
            if selected:
                break
            time.sleep(.15)
    raise RuntimeError(f'Could not open scanner group {name}')

def select_action_category():
    return select_group('Czynności.')

def harvest(phrase, count, row='', minimum_supply=1, max_failures=7):
    def has_supply(line):
        available = re.search(r'Pozostało (\d+)\.', line)
        return phrase in line and available and int(available[1]) >= minimum_supply

    total = 0
    failures = 0
    change_side = False
    while total < count:
        if not change_side:
            row = match_action_row(has_supply, row)
            row = ''
        relocate(phrase, different_side=change_side)
        start = log.stat().st_size
        send(0x79, .15)
        wait_log('Dodano czynność. ' + phrase, start=start)
        hold('F', 5)
        until = time.monotonic() + 45
        last_dismissed = -1
        while time.monotonic() < until:
            rows = log.read_bytes()[start:].decode('utf8', errors='replace').splitlines()
            row = next((row for row in reversed(rows) if row.startswith('[prism] NVDA status=0') and
                        ('Zakończono zbieranie.' in row or 'Nie rozpoczęto zbierania.' in row or
                         ('Zebrano' in row and 'Pozostało 0.' in row))), None)
            if row:
                break
            for offset in range(last_dismissed + 1, len(rows)):
                if rows[offset].startswith('[prism] NVDA status=0') and 'Wybrano. OK' in rows[offset]:
                    time.sleep(.5)
                    send(0x20, .75)
                    last_dismissed = offset
            if p.poll() is not None:
                raise RuntimeError(f'Game exited with {p.poll()} while collecting {phrase}')
            time.sleep(.2)
        else:
            raise RuntimeError(f'No end of harvest for {phrase}')
        print(row, flush=True)
        amount = int(re.search(r'Zebrano (\d+)\.', row)[1])
        row = ''
        settle_action(hwnd, 3)
        if not amount and not change_side:
            change_side = True
            continue
        change_side = False
        failures = 0 if amount else failures + 1
        if failures >= max_failures:
            raise RuntimeError(f'No reachable source for {phrase}')
        total += amount
        print(f'{phrase} {total}/{count}', flush=True)
        if amount:
            send(0x74, .3)
        else:
            start = log.stat().st_size
            send(0x22, .1, extended=True)
            row = wait_log('Czynności.', start=start)

def travel(region, from_actions=False):
    seek_passage('Przejdź. ' + region, 0x22 if from_actions else 0x21)
    relocate(region)
    start = log.stat().st_size
    send(0x79, .3)
    wait_log('Miejsce. ' + region, timeout=30, start=start)

def seek_passage(phrase, key_code=0x21):
    row = select_group('Przejścia.', key_code)
    for _ in range(15):
        if phrase in row:
            return row
        start = log.stat().st_size
        send(0x22, .24, extended=True)
        row = wait_log('Przejścia.', start=start)
    raise RuntimeError(f'No passage with action {phrase}')


def read_passages():
    first = select_group('Przejścia.')
    rows = [first]
    for _ in range(int(re.search(r'\b\d+ z (\d+)\.', first)[1]) - 1):
        start = log.stat().st_size
        scan_key(hwnd, 0x22)
        rows.append(wait_log('Przejścia.', start=start))
    return rows

def pause_seek(phrase, direction=0x25):
    for _ in range(3):
        start = log.stat().st_size
        send(0x1b, 2.5, explain=True)
        try:
            row = wait_log('Pauza.', start=start, timeout=3)
            break
        except RuntimeError:
            if p.poll() is not None:
                raise
    else:
        raise RuntimeError('The pause menu did not open')
    for _ in range(9):
        if phrase in row:
            return
        start = log.stat().st_size
        tap_menu(direction)
        send(0x75, .3)
        row = wait_log('Pauza.', start=start)
    raise RuntimeError(f'Pause menu could not find {phrase}')

def map_to(region, previous_island=False, next_island=False):
    pause_seek('Mapa wyspy')
    start = log.stat().st_size
    send(0x20, .5)
    wait_log('Czy na pewno chcesz przejść na mapę wyspy?', start=start)
    for duration in (.16, .075, .055, .12):
        start = log.stat().st_size
        tap_menu(0x28, duration)
        send(0x75, .3)
        row = wait_log('Czy na pewno chcesz przejść na mapę wyspy?', start=start)
        if 'Wybrano. Tak' in row:
            break
    else:
        raise RuntimeError('The island-map confirmation did not select Yes')
    send(0x20, 4)
    if previous_island:
        start = log.stat().st_size
        assert u.GetForegroundWindow() == hwnd
        u.keybd_event(0xa0, 0x2a, 0, 0)
        try:
            time.sleep(.19)
        finally:
            u.keybd_event(0xa0, 0x2a, 2, 0)
        send(0x75, .65)
        wait_log('Mapa wyspy.', start=start)
    for _ in range(next_island):
        start = log.stat().st_size
        send(0x46, .95, explain=True)
        wait_log('Mapa wyspy.', start=start)
    for _ in range(12):
        start = log.stat().st_size
        send(0x22, .6, extended=True)
        row = wait_log('Mapa wyspy.', start=start)
        if f'Mapa wyspy. {region}.' in row:
            break
    else:
        raise RuntimeError(f'The map could not select {region}')
    start = log.stat().st_size
    send(0x20, 1.5)
    try:
        wait_log(f'Miejsce. {region}.', start=start, timeout=22)
    except RuntimeError:
        if p.poll() is not None or not activate(hwnd):
            raise
        assert f'. {region}.' in needs_readout()

def equip_tool(tool, full_inventory=False, group='Narzędzia'):
    def latest_inventory(start, prefix='[prism] NVDA status=0 Wyposażenie.'):
        wait_log(prefix.split('status=0 ', 1)[1], start=start)
        rows = log.read_bytes()[start:].decode('utf8', errors='replace').splitlines()
        return next(line for line in reversed(rows) if line.startswith(prefix))

    row = ''
    if not full_inventory:
        start = log.stat().st_size
        send(0x45, 2.75, explain=True)
        try:
            row = latest_inventory(start)
        except RuntimeError:
            pass
    if not row:
        pause_seek('Wyposażenie')
        start = log.stat().st_size
        send(0x20, 2.75, explain=True)
        row = latest_inventory(start)
    for _ in range(12):
        if f'{group}.' in row:
            break
        start = log.stat().st_size
        send(0x46, .7, explain=True)
        row = latest_inventory(start)
    else:
        raise RuntimeError(f'Could not select the {group} inventory tab')
    for direction in (0x28,) * 8 + (0x26,) * 6 + (0x27,) + (0x28,) * 5:
        if tool in row:
            break
        start = log.stat().st_size
        send(direction, .45, extended=True, explain=True)
        row = latest_inventory(start, f'[prism] NVDA status=0 Wyposażenie. {group}.')
    else:
        raise RuntimeError(f'Could not select {tool}')
    start = log.stat().st_size
    send(0x20, .2)
    return start


def place_inventory_object(name):
    start = equip_tool(name, full_inventory=True, group='Inne obiekty')
    row = wait_log('Tryb układania', start=start, timeout=15)
    assert name in row, row
    if 'Można ustawić tutaj' not in row:
        start = log.stat().st_size
        send(0x24, .35, extended=True)
        wait_log('Znaleziono wolne pole', start=start, timeout=85)
    start = log.stat().st_size
    send(0x20, 2.6)
    settle_action(hwnd, 3, start=start)
    wait_log('Tryb chwytania', start=start)
    quick_save()
    return exit_grab_mode()


def exit_grab_mode():
    for _ in range(3):
        send(0x54, 1, explain=True)
        start = log.stat().st_size
        send(0x73, .45)
        if 'Potrzeby.' in log.read_bytes()[start:].decode('utf8', errors='replace'):
            return wait_for_idle()
    raise RuntimeError('The placement catalog did not return to the island')

def sleep_on_ground(use_scanner=False, minimum=65):
    start = equip_tool('Mata do spania')
    if use_scanner:
        wait_with_ok('IMU_00 = Śpij na ziemi', match='[ui]', start=start, spoken='Mata do spania. Śpij na ziemi')
        row = select_action_category()
        seek_action(hwnd, 'Śpij na ziemi. Mata do spania.', row)
        start = log.stat().st_size
        send(0x79, .7)
        wait_log('Dodano czynność. Śpij na ziemi.', start=start)
    else:
        wait_log('Mata do spania. Śpij na ziemi', start=start)
        send(0x20, .7)
    for _ in range(7):
        hold('F', 8)
        settle_action(hwnd, 2)
        start = log.stat().st_size
        send(0x73, .45)
        row = wait_log('Energia', start=start)
        if int(re.search(r'Energia (\d+) procent', row)[1]) >= minimum:
            break
    else:
        raise RuntimeError('The Sim did not recover energy')
    send(0x54, 2)

def eat_from_inventory(food, use_scanner=True):
    start = log.stat().st_size
    send(0x45, 2.8, explain=True)
    wait_log('Wyposażenie.', start=start)
    rows = log.read_bytes()[start:].decode('utf8', errors='replace').splitlines()
    row = next(line for line in reversed(rows) if line.startswith('[prism] NVDA status=0 Wyposażenie.'))
    if 'Jedzenie.' not in row:
        start = log.stat().st_size
        send(0x46, 1, explain=True)
        row = wait_log('Jedzenie.', start=start)
    for _ in range(8):
        if food in row:
            break
        start = log.stat().st_size
        send(0x28, .55, extended=True, explain=True)
        row = wait_log('Jedzenie.', start=start)
    else:
        raise RuntimeError(f'No {food} in inventory')
    start = log.stat().st_size
    send(0x75, .45)
    details = wait_log(f'Jedzenie. {food}.', start=start)
    start = log.stat().st_size
    send(0x20, .7)
    if 'Spacja Jedz' in details:
        settle_action(hwnd, 6)
        return
    wait_with_ok('IMU_00 = Jedz', match='[ui]', start=start, spoken=f'{food}. Jedz')
    if use_scanner:
        row = select_action_category()
        row = seek_action(hwnd, f'Jedz. {food}.', row)
        distance = re.search(r'Odległość (\d+,\d+)', row)
        if distance and float(distance[1].replace(',', '.')) > 1.75:
            relocate(food)
        start = log.stat().st_size
        send(0x79, .7)
        wait_log(f'Dodano czynność. Jedz. {food}.', start=start)
    else:
        send(0x20, .55)
    hold('F', 4)
    settle_action(hwnd, 4)

def use_toilet_paper():
    start = equip_tool('Papier toaletowy', full_inventory=True)
    wait_log('Papier toaletowy. Użyj papieru toaletowego', start=start)
    time.sleep(.45)
    match_action_row(lambda row: 'Użyj papieru toaletowego. Papier toaletowy.' in row)
    start = log.stat().st_size
    send(0x79, .45)
    wait_log('Dodano czynność. Użyj papieru toaletowego.', start=start)
    settle_action(hwnd, 8, start=start)
    needs = wait_for_idle()
    assert int(re.search(r'Pęcherz (\d+) procent', needs)[1]) >= 45, needs
    return needs


def practise_yoga():
    start = equip_tool('Mata do spania')
    wait_log('Mata do spania. Śpij na ziemi', start=start)
    start = log.stat().st_size
    send(0x75, .7)
    wait_log('Mata do spania. Śpij na ziemi. Ćwicz jogę', start=start)
    for _ in range(3):
        try:
            match_action_row(lambda row: 'Ćwicz jogę. Mata do spania.' in row)
            break
        except RuntimeError:
            if p.poll() is not None:
                raise
    else:
        raise RuntimeError('The scanner did not find the mat exercise')
    start = log.stat().st_size
    send(0x79, .6)
    wait_log('Dodano czynność. Ćwicz jogę.', start=start)
    for _ in range(4):
        hold('F', 8)
        settle_action(hwnd, 1)
        needs = needs_readout()
        if 'Kolejka czynności jest pusta.' in needs:
            break
    else:
        send(0x54, 2)
        wait_for_idle()
    quick_save()


def read_skills():
    pause_seek('Informacje osobiste')
    start = log.stat().st_size
    send(0x20, 1.5, explain=True)
    row = wait_log('Związki', start=start)
    for _ in range(5):
        if 'Kondycja' in row:
            break
        start = log.stat().st_size
        send(0x46, .65, explain=True)
        try:
            row = wait_log('Kondycja', start=start, timeout=3)
        except RuntimeError:
            if p.poll() is not None:
                raise
    else:
        raise RuntimeError('The personal panel did not read the skills')
    send(0x54, 1.1)
    send(0x54, 1.1)
    wait_for_idle()
    return row


def place_blueprints(amount, category, plan, timber, directions):
    pause_seek('Plany')
    start = log.stat().st_size
    send(0x20, 2.75, explain=True)
    row = wait_log('Plany i pomysły. Plany', start=start)
    if category not in row:
        current = row.split('Plany i pomysły. ', 1)[1].rstrip('.')
        for button in directions[current]:
            tap_menu(button)
        wait_log(category, start=start)
    start = log.stat().st_size
    send(0x20, 2.6, explain=True)
    row = wait_log('Możesz zbudować', start=start)
    for _ in range(amount):
        assert plan in row and 'Możesz zbudować' in row, row
        wood = int(re.search(r'Drewno z morza\. Masz (\d+),', row)[1])
        start = log.stat().st_size
        send(0x20, 2.6, explain=True)
        rows = log.read_bytes()[start:].decode('utf8', errors='replace').splitlines()
        if not any('Można ustawić tutaj' in row for row in rows if row.startswith('[prism] NVDA status=0')):
            start = log.stat().st_size
            send(0x24, .3, extended=True)
            wait_log('Znaleziono wolne pole', start=start, timeout=85)
        start = log.stat().st_size
        send(0x20, 2.6, explain=True)
        row = wait_log(f'Drewno z morza. Masz {wood - timber},', start=start)
    start = log.stat().st_size
    for _ in range(4):
        send(0x54, 1.2)
    settle_action(hwnd, 5, start=start)

def place_roofs(amount):
    place_blueprints(amount, 'Plany dachu', 'Maleńki dach szałasu', 3,
                     {'Plany narzędzi': (0x28, 0x25, 0x28), 'Plany palenisk i pieców': (0x25, 0x28, 0x25, 0x28),
                      'Plany obiektów rekreacyjnych': (0x27, 0x28), 'Plany specjalne': (0x28,),
                      'Plany ubrań': (0x28, 0x28)})

def place_bed():
    place_blueprints(1, 'Plany łóżka', 'Zaimprowizowane posłanie', 4,
                     {'Plany dachu': (0x26, 0x27, 0x26, 0x27, 0x27, 0x27),
                      'Plany narzędzi': (0x27, 0x27, 0x27), 'Plany palenisk i pieców': (0x27, 0x27)})


def select_bed():
    row = select_group('Obiekty.')
    count = int(re.search(r'\b(\d+) z (\d+)\.', row)[2])
    for _ in range(count):
        if 'Obiekty. Łóżko.' in row:
            return
        start = log.stat().st_size
        send(0x22, .15, extended=True)
        row = wait_log('Obiekty.', start=start)
    raise RuntimeError('The bed is missing from the object scanner')


def sleep_on_bed(minimum=84):
    for side in range(2):
        select_bed()
        relocate('Łóżko', different_side=side > 0)
        send(0x23, .85, extended=True)
        row = select_action_category()
        for _ in range(12):
            if 'Śpij. Łóżko.' in row:
                break
            distance = re.search(r'Odległość (\d+,\d+)', row)
            if distance and float(distance[1].replace(',', '.')) > 3:
                break
            start = log.stat().st_size
            scan_key(hwnd, 0x22)
            row = wait_log('Czynności.', start=start)
        if 'Śpij. Łóżko.' in row:
            send(0x23, .25, extended=True)
            break
        select_bed()
        send(0x23, .25, extended=True)
    else:
        raise RuntimeError('The bed did not offer sleep from the adjacent positions')
    act_on_row(row, 4)
    for _ in range(7):
        hold('F', 8)
        settle_action(hwnd, 2)
        start = log.stat().st_size
        send(0x73, .45)
        needs = wait_log('Energia', start=start)
        send(0x74, .65)
        if int(re.search(r'Energia (\d+) procent', needs)[1]) >= minimum:
            break
        if 'Kolejka czynności jest pusta.' in needs:
            raise RuntimeError('Sleep ended before the Sim recovered enough energy')
    else:
        raise RuntimeError('The Sim did not recover energy in the bed')
    send(0x54, 1.5)
    send(0x74, .75)


def finish_construction(action, structure):
    row = select_action_category()
    seek_action(hwnd, f'{action}. {structure}.', row)
    relocate(structure)
    start = log.stat().st_size
    send(0x79, .45)
    wait_log(f'Dodano czynność. {action}. {structure}.', start=start)
    hold('F', 8)
    settle_action(hwnd, 13, start=start)

def finish_roof():
    finish_construction('Buduj', 'Dach')

def board_raft():
    seek_passage('Eksploruj. Tratwa')
    relocate('Tratwa')
    start = log.stat().st_size
    send(0x79, .5)
    wait_log('Dodano czynność. Eksploruj. Tratwa', start=start)
    settle_action(hwnd, 25, start=start)
    wait_log('Miejsce.', start=start, timeout=20)
    send(0x74, 2)

def take_scripted_passage(action, target):
    seek_passage(f'{action}. {target}')
    relocate(target)
    start = log.stat().st_size
    send(0x79, .45)
    wait_log(f'Dodano czynność. {action}. {target}.', start=start)
    settle_action(hwnd, 18, start=start)
    return wait_log('Miejsce.', start=start, timeout=15)

def eat_ground_fruit(food):
    row = select_action_category()
    seek_action(hwnd, f'Jedz. {food}.', row)
    relocate(food)
    start = log.stat().st_size
    send(0x79, .6)
    wait_log(f'Dodano czynność. Jedz. {food}.', start=start)
    settle_action(hwnd, 11, start=start)

def scan_radio_action():
    row = select_action_category()
    seen = set()
    while row not in seen and len(seen) < 160:
        if 'radio' in row.lower() and ('Włóż do wyposażenia.' in row or 'Wyłącz.' in row or 'Podnieś.' in row):
            action, item = row.split('Czynności. ', 1)[1].split('. ', 1)
            return action, item.split('. Godzina', 1)[0]
        seen.add(row)
        start = log.stat().st_size
        send(0x22, .07, extended=True)
        row = wait_log('Czynności.', start=start)
    raise RuntimeError('Radio pickup controls were not listed')

def use_scanner_action(phrase, target, action, settle=3):
    row = select_action_category()
    seek_action(hwnd, phrase, row)
    relocate(target)
    start = log.stat().st_size
    send(0x79, .45)
    wait_log(f'Dodano czynność. {action}. {target}', start=start)
    settle_action(hwnd, settle, start=start)


def match_action_row(matches, row=''):
    if not row:
        row = select_action_category()
    total = int(re.search(r'\b(\d+) z (\d+)\.', row)[2])
    for _ in range(total):
        if matches(row):
            return row
        start = log.stat().st_size
        scan_key(hwnd, 0x22)
        row = wait_log('Czynności.', start=start)
    raise RuntimeError('Expected action was not in the scanner')


def act_on_row(row, settle=8, different_side=False):
    action, name = row.split('Czynności. ', 1)[1].split('. ', 1)
    target = name.split('. ', 1)[0]
    relocate(target, different_side=different_side)
    start = log.stat().st_size
    send(0x79, .35)
    wait_log(f'Dodano czynność. {action}. {target}', start=start)
    settle_action(hwnd, settle, start=start)


def pick_up_hieroglyph():
    row = match_action_row(lambda row: 'Czynności. Podnieś. Hieroglify.' in row)
    act_on_row(row, 4.5)
    wait_for_idle()
    quick_save()


def recover_hieroglyph():
    from state_cells import Sample

    for _ in range(4):
        row = match_action_row(lambda row: 'Czynności. Podnieś. Hieroglify.' in row)
        act_on_row(row, 5, different_side=True)
        wait_for_idle()
        quick_save()
        saved = max((folder/'states').glob('*.state'))
        sample = Sample(saved)
        for obj in sample.floor_objects():
            name = sample.at(sample.at(obj + 0xec) + 0x14) + 0x5c4
            if sample.data[name:name + 12] == b'heiroglyphic':
                break
        else:
            print(f'Hieroglyph picked up in {saved.name}', flush=True)
            return
    raise RuntimeError('The hieroglyph stayed on the ground')


def eat_nearby():
    row = match_action_row(lambda row: 'Czynności. Jedz.' in row)
    act_on_row(row, 9)
    needs = wait_for_idle()
    send(0x74, .6)
    return int(re.search(r'Pożywienie (\d+) procent', needs)[1])


def needs_readout():
    start = log.stat().st_size
    send(0x73, .45)
    return wait_log('Potrzeby.', start=start)


def wait_for_idle():
    for _ in range(10):
        needs = needs_readout()
        if 'Kolejka czynności jest pusta.' in needs:
            return needs
        hold('F', 3)
        settle_action(hwnd, 1)
    raise RuntimeError('The Sim still has a queued action')


def raise_food(minimum):
    needs = needs_readout()
    food = int(re.search(r'Pożywienie (\d+) procent', needs)[1])
    for _ in range(7):
        if food >= minimum:
            return
        food = eat_nearby()
    raise RuntimeError(f'Pożywienie {food} procent, expected at least {minimum}')


def shell_pickup():
    row = match_action_row(lambda row: 'Włóż do wyposażenia.' in row and
                           ('Skorupa małża' in row or 'Duża muszla małża' in row))
    act_on_row(row, 4)
    quick_save()


def select_recipe_category(category, row):
    time.sleep(.9)
    if category not in row:
        if category == 'Plany narzędzi':
            current = row.split('Plany i pomysły. ', 1)[-1].rstrip('.')
            directions = {
                'Plany ubrań': (0x26,),
                'Plany specjalne': (0x27, 0x26),
                'Plany obiektów rekreacyjnych': (0x27, 0x27, 0x26),
                'Plany dachu': (0x26, 0x27, 0x26),
            }.get(current, ())
            directions += (0x26,) * 2 + (0x25,) * 5 + (0x27, 0x26) + (0x25,) * 5
        elif category == 'Plany łóżka':
            current = row.split('Plany i pomysły. ', 1)[1].rstrip('.')
            directions = {'Plany dachu': (0x26, 0x27, 0x26, 0x27, 0x27, 0x27),
                          'Plany narzędzi': (0x27, 0x27, 0x27), 'Plany palenisk i pieców': (0x27, 0x27)}.get(current, ())
            directions += (0x26, 0x25, 0x26) + (0x27,) * 5
        else:
            directions = (0x28,) + ((0x25,) * 4 + (0x28,)) * 3
        for code in directions:
            start = log.stat().st_size
            tap_menu(code)
            send(0x75, .35)
            row = wait_log('Plany i pomysły.', start=start)
            if category in row:
                break
    assert category in row, row
    time.sleep(.9)
    for _ in range(3):
        start = log.stat().st_size
        send(0x20, 2.5, explain=True)
        try:
            return wait_log('Plany wytwórcze', start=start, timeout=3)
        except RuntimeError:
            if not any(row.startswith('[prism] NVDA status=0 Plany i pomysły.') for row in
                       log.read_bytes()[start:].decode('utf8', errors='replace').splitlines()):
                raise
    raise RuntimeError(f'Could not open recipes in {category}')


def bench_recipe(category):
    seek_action(hwnd, 'Wytwórz.... Ławka robocza', select_action_category())
    relocate('Ławka robocza')
    start = log.stat().st_size
    send(0x79, .45)
    wait_log('Dodano czynność. Wytwórz.... Ławka robocza', start=start)
    row = wait_with_ok('Plany i pomysły.', start=start, timeout=16)
    return select_recipe_category(category, row)


def rope_recipe():
    row = bench_recipe('Plany specjalne')
    for duration in (.16, .075, .055):
        if 'Plany specjalne. Lina.' in row:
            return row
        start = log.stat().st_size
        tap_menu(0x26, duration)
        send(0x75, .4)
        row = wait_log('Plany wytwórcze', start=start)
    assert 'Plany specjalne. Lina.' in row, row
    return row


def craft_focused_recipe():
    time.sleep(.8)
    start = log.stat().st_size
    send(0x20, .7)
    settle_action(hwnd, 5, start=start)
    wait_for_idle()
    quick_save()


def find_tool_recipe(row, name):
    directions = ((0x27,) * 3 + (0x28,) + (0x25,) * 3 + (0x28,)) * 4
    if '. Pochodnia.' in row and name in {'dłut', 'młot'}:
        directions = (0x28,) * (2 if name == 'dłut' else 3) + directions
    elif '. Nóż obsydianowy.' in row and name == 'dłut':
        # The unique hammer disappears after crafting, moving the knife into its cell.
        directions = (0x26,) + directions
    elif '. Młot kamienny.' in row and name == 'dłut':
        directions = (0x26,) + directions
    for direction in directions:
        if name in row.casefold():
            return row
        start = log.stat().st_size
        tap_menu(direction, .16)
        send(0x75, .38)
        row = wait_log('Plany wytwórcze', start=start)
    if name in row.casefold():
        return row
    raise RuntimeError(f'No tool recipe for {name}')


def pause_recipe(category):
    pause_seek('Plany')
    start = log.stat().st_size
    send(0x20, 2.4)
    row = wait_log('Plany i pomysły.', start=start)
    return select_recipe_category(category, row)


def close_plans():
    for _ in range(3):
        send(0x54, .85)


def cooking_screen():
    row = select_action_category()
    row = seek_action(hwnd, 'Przygotuj posiłek. Palenisko.', row)
    distance = re.search(r'Odległość (\d+,\d+)', row)
    if distance and float(distance[1].replace(',', '.')) > 1.75:
        relocate('Palenisko')
    start = log.stat().st_size
    send(0x79, .35)
    wait_log('Dodano czynność. Przygotuj posiłek.', start=start)
    wait_with_ok('Wybrane składniki', start=start, timeout=25)

def choose_fruit_ingredient():
    cooking_screen()
    start = log.stat().st_size
    send(0x20, 2.3, explain=True)
    row = wait_log('Składniki.', start=start)
    for _ in range(12):
        if 'Owoce.' in row:
            break
        start = log.stat().st_size
        send(0x46, .85, explain=True)
        row = wait_log('Składniki.', start=start)
    else:
        raise RuntimeError('The fruit ingredient group did not open')
    for _ in range(10):
        if 'Banan' in row:
            break
        start = log.stat().st_size
        tap_menu(0x28)
        send(0x75, .4)
        row = wait_log('Składniki.', start=start)
    else:
        raise RuntimeError('The ingredient inventory lacks a banana')
    start = log.stat().st_size
    send(0x20, .7)
    wait_log('Banan. Gotowe jest dostępne', start=start)

def cook_with_fruit():
    choose_fruit_ingredient()
    start = log.stat().st_size
    send(0x0d, 1)
    settle_action(hwnd, 20, start=start)


def cook_with_fish():
    cooking_screen()
    start = log.stat().st_size
    send(0x20, 2.4, explain=True)
    row = wait_log('Składniki.', start=start)
    for _ in range(12):
        if 'Puste pole' not in row and any(group in row.casefold() for group in ('mała ryba.', 'średnia ryba.', 'duża ryba.')):
            break
        start = log.stat().st_size
        send(0x46, .65, explain=True)
        row = wait_log('Składniki.', start=start)
    else:
        raise RuntimeError('No fish was available for cooking')
    start = log.stat().st_size
    send(0x20, .85)
    wait_log('Gotowe jest dostępne', start=start)
    start = log.stat().st_size
    send(0x0d, .7)
    settle_action(hwnd, 17, start=start)
    wait_log('Ugotować rybę: Zrobione!', start=start, timeout=18)


def open_main_menu():
    for _ in range(12):
        start = log.stat().st_size
        send(0x75, 1)
        try:
            row = wait_log('Wybór języka.', start=start, timeout=2)
            break
        except RuntimeError:
            if p.poll() is not None:
                raise
    else:
        raise RuntimeError('The PAL language menu did not open')
    for _ in range(13):
        if 'język polski' in row:
            break
        start = log.stat().st_size
        send(0x28, .65, extended=True, explain=True)
        row = wait_log('Wybór języka.', start=start, timeout=5)
    else:
        raise RuntimeError('The PAL language menu did not select Polish')
    send(0x20, 5.5)
    for _ in range(7):
        start = log.stat().st_size
        send(0x75, 1)
        try:
            wait_log('Ekran tytułowy.', start=start, timeout=2)
            break
        except RuntimeError:
            if p.poll() is not None:
                raise
            send(0x20, 1.4)
    else:
        raise RuntimeError('The title screen did not open')
    start = log.stat().st_size
    send(0x1b, 3, explain=True)
    row = wait_log('Menu główne.', start=start, timeout=30)
    time.sleep(1.5)
    if 'Wybrano. Kontynuuj grę' not in row:
        start = log.stat().st_size
        send(0x26, .7, extended=True, explain=True)
        row = wait_log('Menu główne.', start=start, timeout=5)
    assert 'Wybrano. Kontynuuj grę' in row, row


def resume_campaign_card():
    open_main_menu()
    start = log.stat().st_size
    send(0x20, 2.15, explain=True)
    wait_log('Wybrano. Gniazdo MEMORY CARD 1', start=start)
    start = log.stat().st_size
    send(0x20, .75)
    row = wait_log('Wczytać dane gry', start=start)
    if 'Wybrano. Tak' not in row:
        start = log.stat().st_size
        send(0x26, .45, extended=True)
        wait_log('Wybrano. Tak', start=start)
    start = log.stat().st_size
    send(0x20, 1.2)
    wait_log('Wczytywanie zakończone', start=start, timeout=30)
    time.sleep(.65)
    send(0x20, 1.2)
    settle_action(hwnd, 12, start=start)
    wait_log('Miejsce. Zachodnia plaża.', start=start, timeout=28)


def read_menu_credits():
    open_main_menu()
    for code in (0x27, 0x25, 0x28, 0x27, 0x25, 0x26):
        start = log.stat().st_size
        send(code, .8, extended=True, explain=True)
        row = wait_log('Menu główne. Wybrano.', start=start)
        if 'Autorzy gry' in row:
            break
    else:
        raise RuntimeError('The main menu did not select the credits')
    start = log.stat().st_size
    send(0x20, 1.0)
    wait_log('Napisy końcowe.', start=start, timeout=18)
    start = log.stat().st_size
    send(0x75, 1)
    wait_log('Napisy końcowe. Część', start=start, timeout=12)
    time.sleep(3)
    start = log.stat().st_size
    scan_key(hwnd, 0x22)
    wait_log('Napisy końcowe. Część 2 z', start=start)
    start = log.stat().st_size
    send(0x20, 2)
    send(0x75, 1)
    wait_log('Menu główne.', start=start, timeout=12)


def open_second_crew_editor():
    for code in (0x25, 0x25):
        send(code, .85, extended=True, explain=True)
    wait_log('Dodaj Sima.')
    start = log.stat().st_size
    send(0x20, 2.2, explain=True)
    wait_log('Płeć.', start=start, timeout=10)


def create_second_crew_member():
    open_second_crew_editor()
    send(0x20, .85, explain=True)
    send(0x25, .85, extended=True, explain=True)
    start = log.stat().st_size
    send(0x20, .85, explain=True)
    wait_log('Płeć. Mężczyzna', start=start)
    for _ in range(2):
        send(0x28, .75, extended=True, explain=True)
    start = log.stat().st_size
    send(0x20, 2.25, explain=True)
    wait_log('Zawód.', start=start, timeout=12)
    start = log.stat().st_size
    send(0x20, 2.4, explain=True)
    wait_log('Wybrano. Sylwetka', start=start, timeout=12)
    for _ in range(3):
        send(0x28, .62, extended=True, explain=True)
    start = log.stat().st_size
    send(0x20, 1.0)
    wait_log('Imię.', start=start)
    for name, label in (('Marek', 'Imię.'), ('Kowalski', 'Nazwisko.')):
        start = log.stat().st_size
        for ch in name:
            assert u.PostMessageW(hwnd, 0x102, ord(ch), 1)
        wait_log(f'{label} {name}', start=start)
        send(0x0d, 1.15)
    start = log.stat().st_size
    send(0x28, .82, extended=True, explain=True)
    wait_log('Wybrano. Akceptuj', start=start)
    start = log.stat().st_size
    send(0x20, 2.5, explain=True)
    wait_log('Załoga. Dodaj Sima', start=start)
    for _ in range(3):
        send(0x27, .75, extended=True, explain=True)
    wait_log('Załoga. Gotowe', start=start)
    start = log.stat().st_size
    send(0x20, 1.85, explain=True)
    wait_log('Wybierz początkowego członka załogi.', start=start)
    send(0x27, 1.2, extended=True, explain=True)
    for name in ('Sim Nowak.', 'Marek Kowalski.'):
        row = wait_log(name, start=start)
        assert 'z 2' in row, row
    quick_save()


with log.open('wb') as report:
    p = Popen(cmd, cwd=folder, env=env, stdout=report, stderr=report)
    hwnd = None
    try:
        for _ in range(40):
            hwnd = matching_window(p.pid)
            if hwnd and activate(hwnd):
                break
            if p.poll() is not None:
                raise RuntimeError(f'Game exited with {p.returncode} before the test could start')
            time.sleep(.18)
        else:
            raise RuntimeError('Cannot focus test game')
        wait_log('Bezludna wyspa.')
        time.sleep(1)
        if mode == 'campaign-resume':
            resume_campaign_card()
            wait_for_idle()
            quick_save()
        if mode == 'campaign-credits':
            read_menu_credits()
        if mode in beach_tests:
            wait_log('Wybrano. OK')
            send(0x20)
        if mode == 'recipes':
            start = log.stat().st_size
            switch_category(hwnd, 0x22)
            row = wait_log('Czynności.', start=start)
            seek_action(hwnd, 'Wytwórz', row)
            take_action(hwnd, 'Wytwórz')
            time.sleep(2)
            for button in (0x27, 0x28, 0x25, 0x26):
                send(button, extended=True, explain=True)
            send(0x20, 3, explain=True)
            send(0x74, 2)
        if mode == 'menus':
            for button in (0x45, 0x54, 0x5a, 0x54, 0x1b):
                send(button, explain=True)
            for button in (0x27, 0x27, 0x27, 0x27, 0x27, 0x27, 0x28, 0x25, 0x25):
                send(button, extended=True, explain=True)
        if mode == 'motives':
            send(0x5a, explain=True)
            for button in (0x27, 0x28, 0x26, 0x25):
                send(button, extended=True, explain=True)
        if mode == 'sections':
            send(0x1b, 2.5)
            send(0x20, 2.5, explain=True)
            for button in (0x27, 0x28, 0x46):
                send(button, extended=True, explain=True)
            send(0x54, 1.5)
            for button in (0x27, 0x27, 0x27):
                send(button, extended=True)
            send(0x20, 2, explain=True)
            for button in (0x27, 0x28, 0x25):
                send(button, extended=True, explain=True)
        if mode in {'plans', 'goals', 'map', 'campfire', 'rest-goals', 'light-goals', 'pole-book'}:
            send(0x1b, 2.5)
            wait_log('Pauza. Plany')
        if mode in {'plans', 'campfire'}:
            send(0x20, 2.5)
            wait_log('BBS_item = Plany narzędzi', match='[ui]')
            send(0x27, extended=True)
            wait_log('Plany palenisk i pieców')
            send(0x20, 2.5, explain=True)
            if mode == 'campfire':
                wait_log('Palenisko improwizowane. Drewno z morza. Masz 22, potrzeba 5')
                send(0x20, 3, explain=True)
                wait_log('Tryb układania. Palenisko improwizowane')
                send(0x74, 1.5)
                send(0x20, 3, explain=True)
                wait_log('Drewno z morza. Masz 17, potrzeba 5')
            else:
                for button in (0x27, 0x28, 0x25, 0x46):
                    send(button, extended=button != 0x46, explain=True)
            send(0x74)
        if mode in {'goals', 'rest-goals', 'light-goals', 'pole-book'}:
            send(0x28, extended=True)
            for i in range(4):
                row = log.read_bytes().decode('utf-8', errors='replace').splitlines()
                if any('Pauza. Cele' in line for line in row if line.startswith('[prism] NVDA status=0')):
                    break
                start = log.stat().st_size
                send(0x27, extended=True)
                wait_log('Pauza.', start=start)
            else:
                raise RuntimeError('Cele tab was not reached')
            send(0x20, 2.5, explain=True)
            if mode != 'pole-book':
                for button in (0x27, 0x28, 0x46, 0x10):
                    send(button, extended=button in [0x27, 0x28], explain=True)
            send(0x74, 2)
        if mode == 'after-fire':
            for button in (0x54, 0x54, 0x54, 0x54):
                send(button, 2.5, explain=True)
            send(0x74, 2)
        if mode == 'light':
            start = log.stat().st_size
            switch_category(hwnd, 0x22)
            row = wait_log('Czynności.', start=start)
            seek_action(hwnd, 'Zbuduj palenisko.', row)
            take_action(hwnd, 'Zbuduj palenisko.')
            settle_action(hwnd, 25)
            send(0x74, 2)
        if mode in {'spear', 'craft-spear'}:
            start = log.stat().st_size
            switch_category(hwnd, 0x22)
            row = wait_log('Czynności.', start=start)
            seek_action(hwnd, 'Wytwórz...', row)
            take_action(hwnd, 'Wytwórz...')
            wait_log('Plany i pomysły.')
            for _ in range(6):
                send(0x25, .85, extended=True)
                if 'Plany i pomysły. Plany narzędzi' in log.read_text(encoding='utf-8', errors='replace'):
                    break
            wait_log('Plany i pomysły. Plany narzędzi')
            send(0x20, 3, explain=True)
            if mode == 'craft-spear':
                for button in (0x27, 0x28, 0x25):
                    send(button, .85, extended=True)
                wait_log('Włócznia z bambusa. Ławka robocza. Nóż. Bambus.')
                send(0x20, 3, explain=True)
                settle_action(hwnd, 15)
            else:
                for button in (0x27, 0x28, 0x25, 0x26, 0x27, 0x27):
                    send(button, 1.25, extended=True)
            send(0x74, 2)
        if mode == 'bamboo':
            start = log.stat().st_size
            switch_category(hwnd, 0x22)
            row = wait_log('Czynności.', start=start)
            seek_action(hwnd, 'Zbieraj bambus.', row)
            take_action(hwnd, 'Zbieraj bambus.')
            wait_log('IMU_count = 6', match='[ui]', timeout=40)
            send(0x54, 2)
            send(0x74, 2)
        if mode == 'equip-spear':
            send(0x45, 2)
            for _ in range(12):
                recent = [line for line in log.read_text(encoding='utf-8', errors='replace').splitlines()
                          if line.startswith('[prism] NVDA status=0')]
                if any('Włócznia z bambusa' in line for line in recent[-2:]):
                    break
                send(0x28, .85, extended=True)
            else:
                raise RuntimeError('Włócznia z bambusa not found in quick inventory')
            send(0x20, 3, explain=True)
            send(0x74, 2)
        if mode == 'fish':
            start = log.stat().st_size
            switch_category(hwnd, 0x22)
            row = wait_log('Czynności.', start=start)
            for _ in range(3):
                if 'ryb' in row.lower():
                    break
                start = log.stat().st_size
                send(0x22, .25, extended=True)
                row = wait_log('Czynności.', start=start)
            if 'ryb' in row.lower():
                send(0x79, 3, explain=True)
            hold('W', 4.25)
            send(0x75, 1.5)
            send(0x74, 2)
        if mode == 'explore':
            start = log.stat().st_size
            switch_category(hwnd, 0x22)
            row = wait_log('Czynności.', start=start)
            seek_action(hwnd, 'Eksploruj. Krzaki cierniowe.', row)
            take_action(hwnd, 'Eksploruj. Krzaki cierniowe.')
            settle_action(hwnd, 27)
            send(0x75, 2)
            send(0x74, 2)
        if mode == 'fish-action':
            start = log.stat().st_size
            switch_category(hwnd, 0x22)
            row = wait_log('Czynności.', start=start)
            for _ in range(20):
                if 'Poluj na rybę' in row:
                    break
                start = log.stat().st_size
                send(0x21, .27, extended=True)
                row = wait_log('Czynności.', start=start)
            else:
                raise RuntimeError('No fishing target in scanner')
            take_action(hwnd, 'Poluj na rybę')
            settle_action(hwnd, 8)
            send(0x75, 2)
            send(0x74, 2)
        if mode == 'catch':
            for _ in range(14):
                send(0x20, .45)
            send(0x75, 2)
            send(0x74, 2)
        if mode == 'fish-cue':
            switch_category(hwnd, 0x22)
            wait_log('Czynności. Dźgnij rybę')
            start = log.stat().st_size
            send(0x79, .25)
            wait_log('Czekam na wyskok ryby.', start=start)
            wait_log('Trafiono rybę.', timeout=31, start=start)
            settle_action(hwnd, 10)
            send(0x54, 1.5)
            send(0x74, 2)
            send(0x45, 2)
            send(0x46, 2, explain=True)
        if mode == 'cook':
            start = log.stat().st_size
            switch_category(hwnd, 0x22)
            row = wait_log('Czynności.', start=start)
            seek_action(hwnd, 'Rozpal ogień. Palenisko.', row)
            take_action(hwnd, 'Rozpal ogień. Palenisko.')
            settle_action(hwnd, 12)
            row = ''
            seek_action(hwnd, 'Przygotuj posiłek. Palenisko.', row)
            take_action(hwnd, 'Przygotuj posiłek. Palenisko.')
            settle_action(hwnd, 10)
            send(0x75, 2)
            for button in (0x27, 0x28, 0x25, 0x26):
                send(button, 1, extended=True, explain=True)
            send(0x74, 2)
        if mode == 'cook-fish':
            send(0x20, 3, explain=True)
            for _ in range(13):
                start = log.stat().st_size
                send(0x46, .65)
                row = wait_log('Składniki.', start=start)
                if 'Puste pole' not in row and any(word in row.lower() for word in ('ryb', 'owoce morza')):
                    break
            else:
                raise RuntimeError('No fish ingredients tab')
            send(0x75, 2)
            send(0x20, 2, explain=True)
            wait_log('Pole 1. Sardynka. Gotowe jest dostępne')
            send(0x0d, 4, explain=True)
            settle_action(hwnd, 15)
            send(0x74, 2)
        if mode == 'dock-raft':
            wait_log('Miejsce. Plaża z przystanią.')
            send(0x72, .5)
            start = log.stat().st_size
            switch_category(hwnd, 0x21)
            row = wait_log('Przejścia.', start=start)
            for _ in range(35):
                if 'Badaj. Prastara przystań.' in row or 'tratw' in row.lower():
                    break
                start = log.stat().st_size
                send(0x22, .24, extended=True)
                row = wait_log('Przejścia.', start=start)
            else:
                raise RuntimeError('Missing dock interaction')
            phrase = row.split('Przejścia. ', 1)[1].split(' Godzina', 1)[0]
            take_action(hwnd, phrase)
            settle_action(hwnd, 18)
            send(0x75, 2)
            send(0x74, 2)
        if mode == 'raft-plan':
            wait_log('Miejsce. Plaża z przystanią.')
            start = log.stat().st_size
            switch_category(hwnd, 0x21)
            row = wait_log('Przejścia.', start=start)
            for _ in range(8):
                if 'Zbuduj tratwę' in row:
                    break
                start = log.stat().st_size
                send(0x22, .24, extended=True)
                row = wait_log('Przejścia.', start=start)
            take_action(hwnd, 'Zbuduj tratwę')
            send(0x75, 2)
            send(0x74, 2)
        if mode in {'raft-build', 'raft-trained'}:
            wait_log('Miejsce. Plaża z przystanią.')
            send(0x74, .55)
            wait_log('Utworzono szybki zapis.')
            seek_passage('Zbuduj tratwę')
            relocate('Prastara przystań')
            start = log.stat().st_size
            send(0x79, .5)
            wait_log('Dodano czynność. Zbuduj tratwę.', start=start)
            wait_log('Liść palmowy. Masz', start=start)
            send(0x75, .8)
            rows = log.read_bytes()[start:].decode('utf8', errors='replace').splitlines()
            spoken = next(row for row in reversed(rows) if row.startswith('[prism] NVDA status=0') and
                          'Liść palmowy. Masz' in row)
            if 'Możesz zbudować' in spoken:
                start = log.stat().st_size
                send(0x20, .8)
                settle_action(hwnd, 25, start=start)
                send(0x74, 2)
            else:
                print('Raft needs skill training', flush=True)
        if mode == 'raft-healthy':
            wait_log('Miejsce. Plaża z przystanią.')
            sleep_on_ground(use_scanner=True, minimum=80)
            send(0x74, .8)
            seek_passage('Zbuduj tratwę')
            relocate('Prastara przystań')
            start = log.stat().st_size
            send(0x79, .5)
            wait_log('Dodano czynność. Zbuduj tratwę.', start=start)
            wait_log('Możesz zbudować', start=start)
            start = log.stat().st_size
            send(0x20, .8)
            wait_with_ok('Tratwa. Eksploruj', start=start, timeout=32)
            send(0x74, .8)
            board_raft()
        if mode == 'raft-coconut-rest':
            wait_log('Miejsce. Plaża z przystanią.')
            for food in ('Kokos', 'Banan', 'Kokos'):
                eat_ground_fruit(food)
                start = log.stat().st_size
                send(0x73, .5)
                needs = wait_log('Energia', start=start)
                send(0x74, .6)
                if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) >= 20:
                    break
            else:
                raise RuntimeError('The prepared route needs more food')
            row = select_action_category()
            seek_action(hwnd, 'Przygotuj posiłek. Palenisko.', row)
            relocate('Palenisko')
            sleep_on_ground(minimum=74)
            send(0x74, .8)
            board_raft()
        if mode == 'west-jungle':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x73, .5)
            row = select_group('Przejścia.', 0x21)
            for _ in range(15):
                if 'Przejdź.' in row and ('dżungl' in row.lower() or 'samolot' in row.lower()):
                    region = row.split('Przejdź. ', 1)[1].split('. Godzina ', 1)[0]
                    relocate(region)
                    start = log.stat().st_size
                    send(0x79, .4)
                    wait_log('Miejsce. ' + region, start=start, timeout=30)
                    settle_action(hwnd, 8, start=start)
                    send(0x74, 2)
                    break
                start = log.stat().st_size
                send(0x22, .24, extended=True)
                row = wait_log('Przejścia.', start=start)
            else:
                raise RuntimeError('The route to Airplane Jungle was not listed')
        if mode == 'airplane-radio':
            wait_log('Miejsce. Wyspa rozbitego samolotu.')
            start = log.stat().st_size
            send(0x72, .45)
            wait_log('Zasięg skanera. Cała lokacja.', start=start)
            for _ in range(2):
                action, radio = scan_radio_action()
                relocate(radio)
                start = log.stat().st_size
                send(0x79, .45)
                wait_log(f'Dodano czynność. {action}. {radio}', start=start)
                settle_action(hwnd, 6, start=start)
                if action != 'Wyłącz':
                    break
            send(0x74, 1)
            row = select_group('Przejścia.', 0x21)
            for _ in range(12):
                if 'Przejdź.' in row and 'jaskin' in row.lower():
                    region = row.split('Przejdź. ', 1)[1].split('. Godzina ', 1)[0]
                    relocate(region)
                    start = log.stat().st_size
                    send(0x79, .45)
                    wait_log('Miejsce. ' + region, start=start, timeout=30)
                    settle_action(hwnd, 7, start=start)
                    send(0x74, 2)
                    break
                start = log.stat().st_size
                send(0x22, .24, extended=True)
                row = wait_log('Przejścia.', start=start)
            else:
                raise RuntimeError('The passage to the cave was not listed')
        if mode == 'cave-stones':
            wait_log('Miejsce. Ciemna jaskinia.')
            send(0x72, .5)
            for _ in range(5):
                use_scanner_action('Włóż do wyposażenia. Kamień.', 'Kamień', 'Włóż do wyposażenia', settle=3.5)
            send(0x74, .8)
            row = select_group('Przejścia.', 0x21)
            for _ in range(12):
                if 'Przejdź.' in row and 'Wyspa rozbitego samolotu' not in row:
                    region = row.split('Przejdź. ', 1)[1].split('. Godzina ', 1)[0]
                    relocate(region)
                    start = log.stat().st_size
                    send(0x79, .45)
                    wait_log('Miejsce. ' + region, start=start, timeout=30)
                    settle_action(hwnd, 6, start=start)
                    send(0x74, 2)
                    break
                start = log.stat().st_size
                send(0x22, .24, extended=True)
                row = wait_log('Przejścia.', start=start)
            else:
                raise RuntimeError('No new cave exit was listed')
        if mode == 'cave-exit':
            wait_log('Miejsce. Ciemna jaskinia.')
            take_scripted_passage('Eksploruj', 'Strome przejście')
        if mode == 'cave-rested':
            wait_log('Miejsce. Ciemna jaskinia.')
            send(0x72, .5)
            travel('Wyspa rozbitego samolotu')
            settle_action(hwnd, 4)
            for food in ('Kokos', 'Banan', 'Papaja', 'Kokos'):
                eat_ground_fruit(food)
                start = log.stat().st_size
                send(0x73, .5)
                needs = wait_log('Energia', start=start)
                send(0x74, .6)
                if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) >= 25:
                    break
            sleep_on_ground(minimum=78)
            send(0x74, .6)
            travel('Ciemna jaskinia', from_actions=True)
            settle_action(hwnd, 4)
            send(0x74, .6)
            take_scripted_passage('Eksploruj', 'Strome przejście')
        if mode == 'cave-mat':
            wait_log('Miejsce. Wyspa rozbitego samolotu.')
            travel('Ciemna jaskinia')
            settle_action(hwnd, 3)
            send(0x73, .5)
            send(0x74, .7)
            sleep_on_ground(minimum=78)
            send(0x74, .7)
            take_scripted_passage('Eksploruj', 'Strome przejście')
        if mode == 'cave-toilet':
            wait_log('Miejsce. Ciemna jaskinia.')
            start = equip_tool('Papier toaletowy')
            row = select_action_category()
            row = seek_action(hwnd, '. Papier toaletowy.', row)
            print(row, flush=True)
            start = log.stat().st_size
            send(0x79, .5)
            wait_log('Papier toaletowy.', start=start)
            settle_action(hwnd, 12, start=start)
            start = log.stat().st_size
            send(0x73, .5)
            needs = wait_log('Pęcherz', start=start)
            send(0x74, .7)
            if int(re.search(r'Pęcherz (\d+) procent', needs)[1]) < 25:
                raise RuntimeError('Toilet paper did not increase the bladder need')
            sleep_on_ground(use_scanner=True, minimum=78)
            send(0x74, .7)
            take_scripted_passage('Eksploruj', 'Strome przejście')
        if mode == 'cave-ascent':
            wait_log('Miejsce. Ciemna jaskinia.')
            settle_action(hwnd, 5)
            sleep_on_ground(use_scanner=True, minimum=78)
            send(0x74, .7)
            take_scripted_passage('Eksploruj', 'Strome przejście')
        if mode == 'cave-gorge':
            wait_log('Miejsce. Ciemna jaskinia.')
            send(0x73, .55)
            take_scripted_passage('Eksploruj', 'Strome przejście')
        if mode == 'bed-plan':
            wait_log('Miejsce. Ciemna jaskinia.')
            pause_seek('Plany')
            start = log.stat().st_size
            send(0x20, 2.75, explain=True)
            row = wait_log('Plany i pomysły.', start=start)
            if 'Plany dachu' in row:
                for code in (0x26, 0x27, 0x26):
                    tap_menu(code)
                send(0x75, .5)
                row = wait_log('Plany i pomysły. Plany narzędzi', start=start)
            for code in (0x27, 0x27, 0x27, 0x27, 0x28, 0x25, 0x25, 0x25, 0x25):
                if any(word in row.lower() for word in ('łóż', 'mebl', 'komfort', 'spania')):
                    start = log.stat().st_size
                    send(0x20, 2.7, explain=True)
                    wait_log('Plany wytwórcze', start=start)
                    break
                start = log.stat().st_size
                tap_menu(code)
                send(0x75, .5)
                row = wait_log('Plany i pomysły.', start=start)
            send(0x74, 1.75)
        if mode == 'bed-resources':
            wait_log('Miejsce. Ciemna jaskinia.')
            send(0x72, .5)
            travel('Wyspa rozbitego samolotu')
            settle_action(hwnd, 4)
            travel('Zachodnia plaża')
            settle_action(hwnd, 4)
            send(0x74, .65)
            eat_ground_fruit('Kokos')
            send(0x73, .5)
            send(0x74, .65)
            for _ in range(5):
                start = log.stat().st_size
                use_scanner_action('Włóż do wyposażenia. Drewno z morza.', 'Drewno z morza', 'Włóż do wyposażenia', 4)
                send(0x74, .6)
                rows = log.read_bytes()[start:].decode('utf-8', errors='replace')
                quantity = re.findall(r'Drewno z morza\. Włóż do wyposażenia\. Liczba (\d+)', rows)
                if quantity and int(quantity[-1]) >= 4:
                    break
            send(0x74, 2)
        if mode == 'bed-build':
            wait_log('Miejsce. Zachodnia plaża.')
            place_bed()
            send(0x74, .65)
        if mode == 'bed-rest':
            send(0x75, .6)
            settle_action(hwnd, 3, start=0)
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .5)
            sleep_on_bed()
        if mode == 'bed-ascent':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .5)
            travel('Wyspa rozbitego samolotu')
            settle_action(hwnd, 3)
            travel('Ciemna jaskinia')
            settle_action(hwnd, 3)
            take_scripted_passage('Eksploruj', 'Strome przejście')
        if mode == 'skull-resources':
            wait_log('Miejsce. Dżungla Kamiennej Czaszki.')
            send(0x72, .5)
            for _ in range(3):
                if eat_nearby() >= 27:
                    break
        if mode == 'skull-fibers':
            wait_log('Miejsce. Dżungla Kamiennej Czaszki.')
            send(0x72, .5)
            harvest('Zbieraj jutę', 20, select_action_category())
            send(0x73, .5)
            send(0x74, 1.5)
        if mode in {'skull-exits', 'skull-fibers'}:
            wait_log('Miejsce. Dżungla Kamiennej Czaszki.')
            row = select_group('Przejścia.')
            count = int(re.search(r'\b(\d+) z (\d+)\.', row)[2])
            for _ in range(count - 1):
                start = log.stat().st_size
                send(0x22, .3, extended=True)
                wait_log('Przejścia.', start=start)
        if mode == 'skull-west':
            wait_log('Miejsce. Dżungla Kamiennej Czaszki.')
            send(0x72, .5)
            travel('Zachodnie równiny nadrzeczne')
            settle_action(hwnd, 8, start=0)
            send(0x74, 1.5)
            row = select_group('Przejścia.')
            count = int(re.search(r'\b(\d+) z (\d+)\.', row)[2])
            for _ in range(count - 1):
                start = log.stat().st_size
                send(0x22, .3, extended=True)
                wait_log('Przejścia.', start=start)
        if mode == 'river-canyon':
            wait_log('Miejsce. Zachodnie równiny nadrzeczne.')
            send(0x72, .5)
            sleep_on_ground(use_scanner=True, minimum=77)
            send(0x74, .8)
            take_scripted_passage('Eksploruj', 'Wejście do kanionu')
        if mode == 'river-bridge':
            wait_log('Miejsce. Zachodnie równiny nadrzeczne.')
            send(0x72, .5)
            seek_passage('Zbuduj most. Przepaść')
            relocate('Przepaść')
            start = log.stat().st_size
            send(0x79, .5)
            wait_log('Dodano czynność. Zbuduj most. Przepaść.', start=start)
            wait_with_ok('Plany wytwórcze', start=start, timeout=22)
            send(0x75, .8)
            send(0x74, .75)
        if mode == 'river-bed-supplies':
            wait_log('Miejsce. Zachodnie równiny nadrzeczne.')
            send(0x72, .5)
            travel('Dżungla Kamiennej Czaszki')
            settle_action(hwnd, 3)
            harvest('Zbieraj pnącza', 8, select_action_category())
            map_to('Zachodnia plaża')
            settle_action(hwnd, 3)
            send(0x74, .65)
            use_scanner_action('Włóż do wyposażenia. Drewno z morza.', 'Drewno z morza', 'Włóż do wyposażenia', 4)
            send(0x74, .65)
            map_to('Zachodnie równiny nadrzeczne')
            settle_action(hwnd, 4)
            send(0x74, 1.4)
        if mode == 'river-bed':
            wait_log('Miejsce. Zachodnie równiny nadrzeczne.')
            send(0x72, .5)
            place_bed()
            send(0x74, 1.4)
            sleep_on_bed()
            take_scripted_passage('Eksploruj', 'Wejście do kanionu')
        if mode == 'river-east':
            wait_log('Miejsce. Wschodnie równiny nadrzeczne.')
            settle_action(hwnd, 4, start=0)
            send(0x73, .5)
            row = select_group('Przejścia.')
            count = int(re.search(r'\b(\d+) z (\d+)\.', row)[2])
            for _ in range(count):
                if row.startswith('[prism] NVDA status=0 Przejścia. Przejdź.') and 'dżungl' in row.lower():
                    region = row.split('Przejścia. Przejdź. ', 1)[1].split('. Godzina', 1)[0]
                    relocate(region)
                    start = log.stat().st_size
                    send(0x79, .45)
                    wait_log('Miejsce. ' + region, start=start, timeout=30)
                    settle_action(hwnd, 7, start=start)
                    quick_save()
                    break
                start = log.stat().st_size
                send(0x22, .3, extended=True)
                row = wait_log('Przejścia.', start=start)
            else:
                raise RuntimeError('No available passage to the jungle')
        if mode == 'jungle-transmitter':
            wait_log('Miejsce. Dżungla południowej rzeki.')
            send(0x72, .5)
            for _ in range(4):
                row = match_action_row(lambda row: (
                    'Włóż do wyposażenia. Nadajnik' in row or 'Podnieś. Nadajnik' in row or
                    (any(word in row for word in ('Usuń', 'Przetnij', 'Wytnij', 'Rozetnij', 'Odetnij', 'Ścinaj', 'Zetnij')) and
                     any(word in row.lower() for word in ('pnącz', 'samolot', 'wrak')))))
                act_on_row(row, 12)
                quick_save()
                if 'Nadajnik' in row:
                    break
            else:
                raise RuntimeError('The transmitter was not picked up')
        if mode == 'canoe-plan':
            wait_log('Miejsce. Dżungla południowej rzeki.')
            send(0x72, .5)
            travel('Wschodnia plaża')
            settle_action(hwnd, 10, start=0)
            quick_save()
            row = seek_passage('Badaj. Prastara przystań')
            target = row.split('Badaj. ', 1)[1].split('. Godzina', 1)[0]
            relocate(target)
            start = log.stat().st_size
            send(0x79, .45)
            wait_log('Dodano czynność. Badaj. Prastara przystań.', start=start)
            settle_action(hwnd, 14, start=start)
            quick_save()
        if mode == 'canoe-requirements':
            wait_log('Miejsce. Wschodnia plaża.')
            seek_passage('Zbuduj kajak. Prastara przystań')
            relocate('Prastara przystań')
            start = log.stat().st_size
            send(0x79, .4)
            wait_log('Dodano czynność. Zbuduj kajak. Prastara przystań.', start=start)
            wait_with_ok('Plany wytwórcze', start=start, timeout=24)
            send(0x75, 1)
        if mode == 'island-workshop':
            wait_log('Miejsce. Wschodnia plaża.')
            pause_seek('Plany')
            start = log.stat().st_size
            send(0x20, 2.75, explain=True)
            row = wait_log('Plany i pomysły.', start=start)
            directions = {'Plany łóżka': (0x28, 0x27), 'Plany dachu': (0x26,),
                          'Plany narzędzi': (0x28, 0x25)}
            if 'Plany specjalne' not in row:
                category = row.split('Plany i pomysły. ', 1)[1].rstrip('.')
                for button in directions[category]:
                    tap_menu(button)
                wait_log('Plany i pomysły. Plany specjalne', start=start)
            start = log.stat().st_size
            send(0x20, 2.8, explain=True)
            row = wait_log('Plany wytwórcze', start=start)
            for button in (0x27, 0x27, 0x27, 0x28, 0x25, 0x25, 0x25, 0x28, 0x27, 0x27, 0x27):
                if 'bambusow' in row.lower() and 'ławk' in row.lower():
                    break
                start = log.stat().st_size
                tap_menu(button)
                send(0x75, .55)
                row = wait_log('Plany wytwórcze', start=start)
            else:
                raise RuntimeError('The bamboo workshop blueprint was not selected')
            send(0x75, .7)
        if mode == 'island-return':
            wait_log('Miejsce. Wschodnia plaża.')
            map_to('Pierwsza plaża', previous_island=True)
            settle_action(hwnd, 4)
            quick_save()
        if mode == 'beach-axe-supplies':
            wait_log('Miejsce. Pierwsza plaża.')
            send(0x72, .5)
            raise_food(40)
            sleep_on_ground(use_scanner=True, minimum=75)
            quick_save()
            shell_pickup()
            shell_pickup()
            shell_pickup()
            harvest('Zbieraj bambus.', 6, select_action_category())
            quick_save()
        if mode == 'bench-axe':
            wait_log('Miejsce. Pierwsza plaża.')
            send(0x72, .45)
            row = bench_recipe('Plany narzędzi')
            assert 'Siekierka z muszli' in row, row
            shells = int(re.search(r'Duża muszla małża\. Masz (\d+)', row)[1])
            if shells < 4:
                close_plans()
                map_to('Plaża z przystanią')
                settle_action(hwnd, 5)
                for _ in range(4 - shells):
                    shell_pickup()
                map_to('Pierwsza plaża')
                settle_action(hwnd, 5)
                quick_save()
                row = bench_recipe('Plany narzędzi')
            assert 'Siekierka z muszli' in row and 'Możesz zbudować' in row, row
            start = log.stat().st_size
            send(0x20, 2.6, explain=True)
            settle_action(hwnd, 9, start=start)
            quick_save()
        if mode == 'bench-rope':
            wait_log('Miejsce. Pierwsza plaża.')
            wait_for_idle()
            send(0x72, .45)
            row = pause_recipe('Plany specjalne')
            assert 'Lina. Ławka robocza.' in row and 'Możesz zbudować' in row, row
            start = log.stat().st_size
            send(0x20, 2.4, explain=True)
            wait_log('KFT_Accept = parameter 1', match='[ui]', start=start)
            settle_action(hwnd, 12, start=start)
            close_plans()
            needs_readout()
            quick_save()
        if mode == 'jungle-lumber':
            wait_log('Miejsce. Pierwsza plaża.')
            wait_for_idle()
            send(0x72, .45)
            take_scripted_passage('Głęboka dżungla – idź', 'Krzaki cierniowe')
            settle_action(hwnd, 7)
            quick_save()
            row = match_action_row(lambda row: 'miękkie drewno.' in row.lower() and 'Pozostało ' in row)
            action = row.split('Czynności. ', 1)[1].split('. ', 1)[0]
            harvest(action + '.', 50, row)
            needs_readout()
            quick_save()
        if mode in {'jungle-bench-materials', 'jungle-bench-finish'}:
            wait_log('Miejsce. Głęboka dżungla.')
            send(0x72, .45)
            needs = wait_for_idle()
            for _ in range(3):
                if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) >= 38:
                    break
                eat_from_inventory('Banan')
                needs = wait_for_idle()
            if int(re.search(r'Energia (\d+) procent', needs)[1]) < 65:
                sleep_on_ground(minimum=75)
                wait_for_idle()
            if mode == 'jungle-bench-finish':
                bamboo = 4 if material_checkpoint else 14
            else:
                bamboo = 32
            harvest('Zbieraj bambus.', bamboo, select_action_category(), minimum_supply=4)
            harvest('Zbieraj pnącza.', 11, select_action_category(), minimum_supply=3)
            needs_readout()
            quick_save()
        if mode == 'coconut-reposition':
            wait_log('Miejsce. Głęboka dżungla.')
            needs = wait_for_idle()
            hunger = int(re.search(r'Pożywienie (\d+) procent', needs)[1])
            seek_action(hwnd, 'Jedz. Kokos.', select_action_category())
            for _ in range(4):
                start = log.stat().st_size
                switch_category(hwnd, 0x2e)
                wait_log('Przeniesiono Sima. Kokos.', start=start)
                send(0x79, .4)
                wait_log('Dodano czynność. Jedz. Kokos.', start=start)
                settle_action(hwnd, 4, start=start)
                needs = wait_for_idle()
                if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) >= hunger + 5:
                    break
            else:
                raise RuntimeError('The coconut was not eaten from any tested position')
            quick_save()
        if mode == 'west-bench-supplies':
            location = wait_log('Miejsce.')
            send(0x72, .45)
            if 'Głęboka dżungla' in location:
                wait_for_idle()
                map_to('Zachodnia plaża', next_island=True)
                settle_action(hwnd, 6)
                quick_save()
                location = 'Zachodnia plaża'
            if 'Zachodnia plaża' in location:
                sleep_on_bed()
                needs = wait_for_idle()
                if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) < 34:
                    eat_from_inventory('Banan')
                    wait_for_idle()
                travel('Wyspa rozbitego samolotu', from_actions=True)
                settle_action(hwnd, 6)
                quick_save()
            else:
                assert 'Wyspa rozbitego samolotu' in location, location
            needs = wait_for_idle()
            if int(re.search(r'Pęcherz (\d+) procent', needs)[1]) < 45:
                needs = use_toilet_paper()
                quick_save()
            if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) < 35:
                eat_from_inventory('Banan')
                wait_for_idle()
            harvest('Zbieraj pnącza.', 11, select_action_category(), minimum_supply=3)
            harvest('Zbieraj bambus.', 6, select_action_category(), minimum_supply=4)
            harvest('Zbieraj miękkie drewno.', 21, select_action_category(), minimum_supply=4)
            needs_readout()
            quick_save()
        if mode == 'skull-bench-materials':
            wait_log('Miejsce. Wyspa rozbitego samolotu.')
            wait_for_idle()
            map_to('Dżungla Kamiennej Czaszki')
            settle_action(hwnd, 6)
            send(0x72, .45)
            quick_save()
            harvest('Zbieraj pnącza.', 11, select_action_category(), minimum_supply=3)
            harvest('Zbieraj bambus.', 6, select_action_category(), minimum_supply=4)
            harvest('Zbieraj jutę.', 24, select_action_category(), minimum_supply=4)
            needs_readout()
            quick_save()
        if mode == 'skull-vines-stock':
            wait_log('Miejsce. Dżungla Kamiennej Czaszki.')
            send(0x72, .45)
            seek_action(hwnd, 'Zbieraj pnącza.', select_action_category())
            start = log.stat().st_size
            relocate('Pnącza')
            wait_log('Pnącza. Zbieraj pnącza', start=start)
            quick_save()
            start = log.stat().st_size
            send(0x20, .4)
            wait_log('IMU_count =', match='[ui]', start=start, timeout=22)
            wait_for_idle()
            quick_save()
        if mode == 'west-swim':
            wait_log('Miejsce. Dżungla Kamiennej Czaszki.')
            wait_for_idle()
            map_to('Zachodnia plaża')
            settle_action(hwnd, 6)
            send(0x72, .45)
            quick_save()
            seek_action(hwnd, 'Zbieraj małże.', select_action_category())
            start = log.stat().st_size
            send(0x23, .45, extended=True)
            wait_log('Kamera na celu.', start=start)
            hold('W', 8)
            needs = needs_readout()
            if int(re.search(r'Higiena (\d+) procent', needs)[1]) < 5:
                relocate('Kamień oblepiony małżami')
            hold('F', 12)
            needs = needs_readout()
            if int(re.search(r'Higiena (\d+) procent', needs)[1]) < 5:
                send(0x23, .35, extended=True)
                hold('W', 2.5)
                hold('F', 12)
                needs = needs_readout()
            assert int(re.search(r'Higiena (\d+) procent', needs)[1]) >= 5, needs
            quick_save()
        if mode == 'west-recovered-supplies':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            phrase = 'Zbieraj miękkie drewno. Papaja.'
            seek_action(hwnd, phrase, select_action_category())
            relocate('Papaja')
            settle_action(hwnd, 2)
            needs = wait_for_idle()
            if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) < 35:
                eat_from_inventory('Banan')
                wait_for_idle()
                quick_save()
            harvest(phrase, 5, select_action_category(), minimum_supply=4, max_failures=2)
            map_to('Dżungla Kamiennej Czaszki')
            settle_action(hwnd, 6)
            quick_save()
            harvest('Zbieraj pnącza.', 10, select_action_category(), minimum_supply=3)
            harvest('Zbieraj bambus.', 5, select_action_category(), minimum_supply=4)
            harvest('Zbieraj jutę.', 24, select_action_category(), minimum_supply=4)
            needs_readout()
            quick_save()
        if mode == 'west-recreation':
            wait_log('Miejsce. Zachodnia plaża.')
            wait_for_idle()
            row = pause_recipe('Plany obiektów rekreacyjnych')
            for direction in (0x28, 0x28, 0x28, 0x26, 0x26, 0x26, 0x27, 0x28, 0x28, 0x28, 0x27):
                if 'Możesz zbudować' in row and any(label in row.lower() for label in ('piask', 'bęb', 'szach')):
                    break
                start = log.stat().st_size
                send(direction, .65, extended=True, explain=True)
                row = wait_log('Plany wytwórcze', start=start)
            else:
                raise RuntimeError('No recreation recipe met its requirements')
            start = log.stat().st_size
            send(0x20, 2.4, explain=True)
            row = wait_log('Tryb układania', start=start)
            if 'Można ustawić tutaj' not in row:
                start = log.stat().st_size
                send(0x24, .35, extended=True)
                wait_log('Znaleziono wolne pole', start=start, timeout=85)
            start = log.stat().st_size
            send(0x20, 2.6, explain=True)
            settle_action(hwnd, 5, start=start)
            close_plans()
            settle_action(hwnd, 4, start=start)
            quick_save()
            send(0x72, .45)
            row = match_action_row(lambda row: any(label in row.lower() for label in ('piaskow', 'bębny', 'szachy')))
            print(row, flush=True)
        if mode == 'west-conch':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            wait_for_idle()
            row = select_action_category()
            row = seek_action(hwnd, 'Podnieś. Koncha.', row)
            start = log.stat().st_size
            act_on_row(row, 3)
            wait_with_ok('Koncha. Zadmij', start=start, timeout=12)
            quick_save()
        if mode == 'west-conch-reuse':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            wait_for_idle()
            fun = 0
            row = seek_action(hwnd, 'Zadmij. Koncha.', select_action_category())
            for attempt in range(12):
                act_on_row(row, 6)
                needs = wait_for_idle()
                fun = int(re.search(r'Zabawa (\d+) procent', needs)[1])
                if attempt < 2 or fun >= 35:
                    quick_save()
                if fun >= 35:
                    break
            assert fun >= 30, needs
        if mode in {'west-health-lumber', 'west-harvest-reason'}:
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            needs = wait_for_idle()
            if mode == 'west-health-lumber':
                assert int(re.search(r'Zabawa (\d+) procent', needs)[1]) >= 26, needs
                send(0x54, 2, explain=True)
                wait_for_idle()
                eat_from_inventory('Banan')
                needs = wait_for_idle()
                assert int(re.search(r'Pożywienie (\d+) procent', needs)[1]) >= 26, needs
                quick_save()
                harvest('Zbieraj papaje.', 6, select_action_category(), minimum_supply=3, max_failures=2)
                eat_from_inventory('Papaja')
                needs_readout()
                quick_save()
                harvest('Zbieraj miękkie drewno. Papaja.', 10, select_action_category(), minimum_supply=3, max_failures=2)
            else:
                row = seek_action(hwnd, 'Zbieraj miękkie drewno. Papaja.', select_action_category())
                start = log.stat().st_size
                act_on_row(row, 6)
                wait_log('Sim potrzebuje zabawy.', start=start, timeout=12)
            needs_readout()
            quick_save()
        if mode == 'west-wood-recovered':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            before = wait_for_idle()
            eat_from_inventory('Papaja')
            after = wait_for_idle()
            assert int(re.search(r'Pożywienie (\d+) procent', after)[1]) >= int(re.search(r'Pożywienie (\d+) procent', before)[1]) + 5, after
            quick_save()
            harvest('Zbieraj miękkie drewno. Papaja.', 10, select_action_category(), minimum_supply=3, max_failures=2)
            needs_readout()
            quick_save()
        if mode == 'skull-recovered-materials':
            wait_log('Miejsce. Zachodnia plaża.')
            wait_for_idle()
            map_to('Dżungla Kamiennej Czaszki')
            settle_action(hwnd, 4)
            send(0x72, .45)
            needs = wait_for_idle()
            if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) < 27:
                eat_from_inventory('Papaja')
                wait_for_idle()
            quick_save()
            harvest('Zbieraj pnącza.', 10, select_action_category(), minimum_supply=3, max_failures=2)
            harvest('Zbieraj bambus.', 5, select_action_category(), minimum_supply=4, max_failures=2)
            needs = wait_for_idle()
            if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) < 28:
                eat_from_inventory('Papaja')
                wait_for_idle()
            harvest('Zbieraj jutę.', 24, select_action_category(), minimum_supply=4, max_failures=2)
            needs_readout()
            quick_save()
        if mode == 'island-bamboo-bench':
            wait_log('Miejsce.')
            wait_for_idle()
            map_to('Zachodnia plaża')
            settle_action(hwnd, 6)
            quick_save()
            row = pause_recipe('Plany specjalne')
            for _ in range(3):
                start = log.stat().st_size
                send(0x28, .7, extended=True, explain=True)
                row = wait_log('Plany wytwórcze', start=start)
            assert 'Ławka robocza z bambusa.' in row and 'Możesz zbudować' in row, row
            start = log.stat().st_size
            send(0x20, 2.4, explain=True)
            row = wait_log('Tryb układania', start=start)
            if 'Można ustawić tutaj' not in row:
                start = log.stat().st_size
                send(0x24, .35, extended=True)
                wait_log('Znaleziono wolne pole', start=start, timeout=85)
            start = log.stat().st_size
            send(0x20, 2.6, explain=True)
            settle_action(hwnd, 5, start=start)
            close_plans()
            settle_action(hwnd, 6, start=start)
            needs_readout()
            quick_save()
        if mode == 'west-rope':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            wait_for_idle()
            row = rope_recipe()
            assert 'Juta. Masz 54, potrzeba 5' in row and 'Wymagania budowy nie są spełnione' not in row, row
            craft_focused_recipe()
        if mode == 'west-rope-batch':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            needs = wait_for_idle()
            if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) < 30:
                eat_from_inventory('Papaja')
                wait_for_idle()
            previous = None
            for _ in range(11):
                row = rope_recipe()
                available = int(re.search(r'Juta\. Masz (\d+), potrzeba 5', row)[1])
                if previous is not None:
                    assert available == previous - 5, row
                if available == 4:
                    assert 'Wymagania budowy nie są spełnione' in row, row
                    break
                assert available >= 5 and (available - 4) % 5 == 0, row
                assert 'Wymagania budowy nie są spełnione' not in row, row
                previous = available
                craft_focused_recipe()
            else:
                raise RuntimeError('The rope recipes did not use the jute')
            close_plans()
            settle_action(hwnd, 4)
            wait_for_idle()
            quick_save()
        if mode == 'west-shaker':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            needs = wait_for_idle()
            if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) < 36:
                eat_from_inventory('Papaja')
                wait_for_idle()
            row = seek_action(hwnd, 'Włóż do wyposażenia. Kokos.', select_action_category())
            act_on_row(row, 5)
            wait_for_idle()
            quick_save()
            harvest('Zbieraj wiśnie.', 5, select_action_category(), minimum_supply=3, max_failures=2)
            row = bench_recipe('Plany obiektów rekreacyjnych')
            assert 'Plany obiektów rekreacyjnych. Grzechotka.' in row and 'Możesz zbudować' in row, row
            craft_focused_recipe()
            needs_readout()
            quick_save()
        if mode in {'west-shaker-play', 'west-shaker-resume', 'west-shaker-music'}:
            if mode == 'west-shaker-play':
                wait_log('Miejsce. Zachodnia plaża.')
                send(0x72, .45)
                wait_for_idle()
                before = place_inventory_object('Grzechotka')
            elif mode == 'west-shaker-resume':
                send(0x75, .65)
                before = exit_grab_mode()
                send(0x72, .45)
            else:
                wait_log('Miejsce. Zachodnia plaża.')
                send(0x72, .45)
                before = wait_for_idle()
            quick_save()
            row = match_action_row(lambda row: 'Odtwarzaj muzykę. Grzechotka.' in row)
            act_on_row(row, 5)
            for _ in range(5):
                hold('F', 6)
                restored = needs_readout()
                if int(re.search(r'Zabawa (\d+) procent', restored)[1]) >= 60:
                    break
            assert int(re.search(r'Zabawa (\d+) procent', restored)[1]) >= int(re.search(r'Zabawa (\d+) procent', before)[1]) + 15, restored
            send(0x54, 2)
            wait_for_idle()
            quick_save()
        if mode == 'west-recover-conch':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            wait_for_idle()
            start = equip_tool('Koncha', full_inventory=True)
            wait_log('Koncha. Zadmij', start=start, timeout=12)
            row = seek_action(hwnd, 'Zadmij. Koncha.', select_action_category())
            for _ in range(11):
                act_on_row(row, 6)
                needs = wait_for_idle()
                if int(re.search(r'Zabawa (\d+) procent', needs)[1]) >= 51:
                    break
            else:
                raise RuntimeError('The conch did not restore the Fun motive')
            eat_from_inventory('Papaja')
            wait_for_idle()
            quick_save()
        if mode == 'island-lumber':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            needs = wait_for_idle()
            if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) < 34:
                eat_from_inventory('Papaja')
                raise_food(45)
            if int(re.search(r'Energia (\d+) procent', needs)[1]) < 30:
                sleep_on_ground(use_scanner=True, minimum=82)
                wait_for_idle()
                quick_save()
            for amount in (12, 12, 12):
                needs = wait_for_idle()
                if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) < 33:
                    raise_food(44)
                harvest('Zbieraj drewno. Palma kokosowa.', amount, select_action_category(), minimum_supply=3, max_failures=3)
                quick_save()
            needs_readout()
            quick_save()
        if mode == 'island-rest':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            raise_food(40)
            quick_save()
            try:
                sleep_on_bed()
            except RuntimeError:
                if p.poll() is not None:
                    raise
                map_to('Zachodnie równiny nadrzeczne')
                settle_action(hwnd, 5)
                wait_for_idle()
                sleep_on_bed()
                wait_for_idle()
                map_to('Zachodnia plaża')
                settle_action(hwnd, 5)
            wait_for_idle()
            quick_save()
        if mode in {'cave-yoga', 'cave-yoga-resume'}:
            if mode == 'cave-yoga':
                wait_log('Miejsce. Zachodnia plaża.')
                wait_for_idle()
                map_to('Ciemna jaskinia')
                settle_action(hwnd, 4)
                needs_readout()
                quick_save()
                sleep_on_ground(use_scanner=True, minimum=78)
                wait_for_idle()
                quick_save()
            else:
                wait_log('Miejsce. Ciemna jaskinia.')
                wait_for_idle()
            practise_yoga()
        if mode == 'cave-yoga-batch':
            from state_cells import Sample

            def body_score(path):
                saved = Sample(path)
                sim = saved.at(0x516a24)
                return saved.at(saved.at(sim + 0x590) + 0x8c, 'h')

            wait_log('Miejsce. Ciemna jaskinia.')
            wait_for_idle()
            score = body_score(state)
            if state.parent.parent != folder:
                eat_from_inventory('Papaja')
                wait_for_idle()
            else:
                for _ in range(2):
                    needs = wait_for_idle()
                    if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) >= 47:
                        break
                    eat_from_inventory('Wiśnia')
                wait_for_idle()
            unchanged = 0
            for attempt in range(9):
                if score >= 500:
                    break
                needs = wait_for_idle()
                if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) < 32:
                    eat_from_inventory('Wiśnia')
                    wait_for_idle()
                practise_yoga()
                updated = body_score(max((folder/'states').glob('*.state')))
                print(f'Kondycja {updated / 100:.2f}', flush=True)
                unchanged = unchanged + 1 if updated <= score else 0
                if unchanged == 3:
                    raise RuntimeError('Three yoga sessions did not advance the Body skill')
                score = updated
            if score < 500:
                raise RuntimeError('The Sim has not reached Body level 5')
            row = read_skills()
            assert re.search(r'Kondycja[. ]+5\b', row), row
            quick_save()
        if mode == 'island-training':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            needs = wait_for_idle()
            if int(re.search(r'Energia (\d+) procent', needs)[1]) < 60:
                sleep_on_bed()
            for _ in range(3):
                harvest('Zbieraj kokosy. Palma kokosowa.', 10, select_action_category(), minimum_supply=3, max_failures=3)
                needs = wait_for_idle()
                if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) < 32:
                    eat_from_inventory('Kokos')
                    wait_for_idle()
            read_skills()
            quick_save()
        if mode == 'skull-jute-canoe':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            map_to('Dżungla Kamiennej Czaszki')
            settle_action(hwnd, 6)
            quick_save()
            harvest('Zbieraj jutę.', 24, select_action_category())
            needs_readout()
            quick_save()
        if mode in {'east-canoe-check', 'east-canoe-build'}:
            location = wait_log('Miejsce.')
            send(0x72, .45)
            needs = wait_for_idle()
            if 'Zachodnia plaża' in location and int(re.search(r'Energia (\d+) procent', needs)[1]) < 75:
                sleep_on_bed()
            if 'Wschodnia plaża' not in location:
                map_to('Wschodnia plaża')
                settle_action(hwnd, 5)
                wait_for_idle()
                quick_save()
            seek_passage('Zbuduj kajak. Prastara przystań')
            relocate('Prastara przystań')
            start = log.stat().st_size
            send(0x79, .4)
            wait_log('Dodano czynność. Zbuduj kajak. Prastara przystań.', start=start)
            row = wait_with_ok('Plany wytwórcze. Kajak.', start=start, timeout=24)
            if mode == 'east-canoe-build':
                assert 'Możesz zbudować' in row and 'Lina. Masz 10, potrzeba 10' in row, row
                wait_log('KFT_ShowCallback', match='[ui]', start=start)
                quick_save()
                start = log.stat().st_size
                send(0x20, 2.5)
                wait_log('KFT_Accept', match='[ui]', start=start)
                settle_action(hwnd, 12, start=start)
                wait_for_idle()
                quick_save()
                seek_passage('Eksploruj. Kajak')
                quick_save()
            else:
                send(0x75, 1)
        if mode in {'east-canoe-board', 'east-canoe-bed'}:
            wait_log('Miejsce. Wschodnia plaża.')
            send(0x72, .45)
            needs = wait_for_idle()
            if mode == 'east-canoe-bed':
                map_to('Zachodnie równiny nadrzeczne')
                settle_action(hwnd, 4)
                wait_for_idle()
                quick_save()
                sleep_on_bed()
                wait_for_idle()
                quick_save()
                map_to('Wschodnia plaża')
                settle_action(hwnd, 4)
                wait_for_idle()
                quick_save()
            elif int(re.search(r'Energia (\d+) procent', needs)[1]) < 78:
                if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) < 38:
                    raise_food(41)
                if int(re.search(r'Pęcherz (\d+) procent', needs)[1]) < 50:
                    use_toilet_paper()
                    quick_save()
                map_to('Wyspa rozbitego samolotu')
                settle_action(hwnd, 3)
                travel('Ciemna jaskinia')
                settle_action(hwnd, 4)
                wait_for_idle()
                quick_save()
                sleep_on_ground(use_scanner=True, minimum=78)
                wait_for_idle()
                quick_save()
                map_to('Wschodnia plaża')
                settle_action(hwnd, 4)
                wait_for_idle()
                quick_save()
            take_scripted_passage('Eksploruj', 'Kajak')
            settle_action(hwnd, 12, start=0)
            needs_readout()
            quick_save()
            read_passages()
        if mode == 'volcano-coast':
            wait_log('Miejsce. Południowa plaża wulkaniczna.')
            settle_action(hwnd, 12, start=0)
            send(0x72, .45)
            wait_for_idle()
            quick_save()
            routes = read_passages()
            jungle = next((re.search(r'Przejdź\. ([^.]*[Dd]żungl[^.]*)\.', row) for row in routes
                           if 'Przejdź.' in row and 'dżungl' in row.lower()), None)
            if jungle:
                travel(jungle[1])
                settle_action(hwnd, 6)
                wait_for_idle()
                quick_save()
                read_passages()
        if mode == 'volcano-cliff':
            wait_log('Miejsce. Południowa plaża wulkaniczna.')
            send(0x72, .45)
            needs = wait_for_idle()
            if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) < 40:
                raise_food(44)
                quick_save()
            if int(re.search(r'Energia (\d+) procent', needs)[1]) < 84:
                map_to('Zachodnie równiny nadrzeczne', previous_island=True)
                settle_action(hwnd, 4)
                wait_for_idle()
                quick_save()
                sleep_on_bed()
                wait_for_idle()
                quick_save()
                map_to('Południowa plaża wulkaniczna', next_island=True)
                settle_action(hwnd, 4)
                wait_for_idle()
                quick_save()
            start = log.stat().st_size
            take_scripted_passage('Eksploruj', 'Ścieżka nad urwiskiem')
            settle_action(hwnd, 6, start=start)
            wait_for_idle()
            quick_save()
            read_passages()
        if mode in {'volcano-geyser', 'volcano-vent'}:
            if mode == 'volcano-geyser':
                wait_log('Miejsce. Dżungla wulkaniczna.')
                send(0x72, .45)
                wait_for_idle()
                travel('Równiny z gejzerem')
                settle_action(hwnd, 7)
                wait_for_idle()
                quick_save()
            else:
                wait_log('Miejsce. Równiny z gejzerem.')
                send(0x72, .45)
            seek_passage('Badaj. Skała przy gejzerze')
            relocate('Skała przy gejzerze')
            start = log.stat().st_size
            send(0x79, .4)
            wait_log('Dodano czynność. Badaj. Skała przy gejzerze.', start=start)
            settle_action(hwnd, 14, start=start)
            wait_for_idle()
            quick_save()
            read_passages()
        if mode in {'volcano-tools', 'volcano-tool-plans', 'volcano-tools-craft', 'volcano-chisel'}:
            location = wait_log('Miejsce.')
            send(0x72, .45)
            if 'Zachodnia plaża' not in location:
                map_to('Zachodnia plaża', previous_island='Równiny z gejzerem' in location)
                settle_action(hwnd, 4)
                quick_save()
            wait_for_idle()
            row = bench_recipe('Plany narzędzi')
            if mode == 'volcano-tool-plans':
                quick_save()
                find_tool_recipe(row, '\x00')
            else:
                for name in ('dłut',) if mode == 'volcano-chisel' else ('młot', 'dłut'):
                    row = find_tool_recipe(row, name)
                    assert 'Możesz zbudować' in row, row
                    craft_focused_recipe()
                    if name == 'młot':
                        row = bench_recipe('Plany narzędzi')
        if mode == 'volcano-technical':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            row = match_action_row(lambda row: 'Odtwarzaj muzykę. Grzechotka.' in row)
            act_on_row(row, 5)
            for _ in range(7):
                hold('F', 6)
                if int(re.search(r'Zabawa (\d+) procent', needs_readout())[1]) >= 65:
                    break
            send(0x54, 1.5)
            wait_for_idle()
            quick_save()
        if mode == 'volcano-roofs':
            location = wait_log('Miejsce.')
            send(0x72, .45)
            if 'Zachodnia plaża' in location:
                for _ in range(2):
                    row = seek_action(hwnd, 'Włóż do wyposażenia. Drewno z morza.', select_action_category())
                    act_on_row(row, 3)
                    wait_for_idle()
                map_to('Wyspa rozbitego samolotu')
                settle_action(hwnd, 3)
            wait_for_idle()
            quick_save()
            harvest('Zbieraj pnącza.', 8, minimum_supply=4, max_failures=3)
            harvest('Zbieraj liście. Palma bananowa.', 9, minimum_supply=3, max_failures=3)
            wait_for_idle()
            quick_save()
        if mode == 'volcano-roof-rest':
            wait_log('Miejsce. Wyspa rozbitego samolotu.')
            send(0x72, .45)
            eat_ground_fruit('Papaja')
            wait_for_idle()
            travel('Ciemna jaskinia')
            settle_action(hwnd, 5)
            food = int(re.search(r'Pożywienie (\d+) procent', wait_for_idle())[1])
            if food < 43:
                eat_from_inventory('Papaja')
                wait_for_idle()
            sleep_on_ground(use_scanner=True, minimum=76)
            wait_for_idle()
            quick_save()
            travel('Wyspa rozbitego samolotu')
            settle_action(hwnd, 5)
            harvest('Zbieraj liście. Palma bananowa.', 3, minimum_supply=3, max_failures=3)
            wait_for_idle()
            quick_save()
            map_to('Zachodnia plaża')
            settle_action(hwnd, 5)
            wait_for_idle()
            quick_save()
            place_roofs(3)
            quick_save()
            for _ in range(3):
                try:
                    finish_roof()
                except RuntimeError as error:
                    if 'could not find Buduj. Dach.' not in str(error):
                        raise
                    break
                wait_for_idle()
                quick_save()
            read_skills()
        if mode in {'volcano-rope-finish', 'volcano-rope-last'}:
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            if mode == 'volcano-rope-finish':
                for food in ('Papaja', 'Kokos'):
                    needs = wait_for_idle()
                    if int(re.search(r'Pożywienie (\d+) procent', needs)[1]) >= 44:
                        break
                    eat_ground_fruit(food)
                wait_for_idle()
                quick_save()
                map_to('Zachodnie równiny nadrzeczne')
                settle_action(hwnd, 4)
                harvest('Zbieraj jutę.', 6, minimum_supply=6, max_failures=3)
                wait_for_idle()
                quick_save()
                map_to('Zachodnia plaża')
                settle_action(hwnd, 4)
                quick_save()
            for _ in range(2 if mode == 'volcano-rope-finish' else 1):
                row = rope_recipe()
                assert 'Możesz zbudować' in row, row
                craft_focused_recipe()
            row = read_skills()
            assert int(re.search(r'Zdolności techniczne (\d+)', row)[1]) >= 4, row
            quick_save()
        if mode == 'volcano-open-vent':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            wait_for_idle()
            eat_ground_fruit('Papaja')
            wait_for_idle()
            try:
                sleep_on_bed()
            except RuntimeError as error:
                print(error, flush=True)
            wait_for_idle()
            quick_save()
            map_to('Równiny z gejzerem', next_island=True)
            settle_action(hwnd, 6)
            wait_for_idle()
            quick_save()
            seek_passage('Badaj. Skała przy gejzerze')
            relocate('Skała przy gejzerze')
            start = log.stat().st_size
            send(0x79, .4)
            wait_log('Dodano czynność. Badaj. Skała przy gejzerze.', start=start)
            hold('F', 7)
            settle_action(hwnd, 12, start=start)
            wait_for_idle()
            quick_save()
            read_passages()
        if mode in {'volcano-vent-sides', 'volcano-vent-trace'}:
            wait_log('Miejsce. Równiny z gejzerem.')
            send(0x72, .45)
            wait_for_idle()
            seek_passage('Badaj. Skała przy gejzerze')
            start = log.stat().st_size
            scan_key(hwnd, 0x22)
            row = wait_log('Przejścia.', start=start)
            assert 'Badaj. Skała przy gejzerze' in row, row
            relocate('Skała przy gejzerze', different_side=mode == 'volcano-vent-trace')
            send(0x23, .85, extended=True, explain=True)
            send(0x23, .35, extended=True)
            start = log.stat().st_size
            send(0x79, .6)
            wait_log('Dodano czynność. Badaj. Skała przy gejzerze.', start=start)
            hold('F', 6)
            settle_action(hwnd, 10, start=start)
            wait_for_idle()
            quick_save()
            read_passages()
        if mode == 'volcano-vent-route':
            wait_log('Miejsce. Równiny z gejzerem.')
            send(0x72, .45)
            seek_passage('Badaj. Skała przy gejzerze')
            start = log.stat().st_size
            send(0x79, .4)
            wait_log('Dodano czynność. Badaj. Skała przy gejzerze.', start=start)
            for _ in range(5):
                hold('F', 4)
                settle_action(hwnd, 2, start=start)
                if 'Kolejka czynności jest pusta.' in needs_readout():
                    break
            quick_save()
            read_passages()
        if mode == 'volcano-vent-coordinates':
            wait_log('Miejsce. Równiny z gejzerem.')
            send(0x72, .45)
            for times in range(int(os.environ.get('VENT_TEST_COUNT', '12'))):
                seek_passage('Badaj. Skała przy gejzerze')
                relocate('Skała przy gejzerze', different_side=True)
                start = log.stat().st_size
                send(0x79, .35)
                wait_log('Dodano czynność. Badaj. Skała przy gejzerze.', start=start)
                hold('F', 2.1)
                settle_action(hwnd, .8, start=start)
                current = log.read_bytes()[start:].decode('utf8', errors='replace')
                if '[vent]' in current and re.search(r'route result 1 state', current):
                    hold('F', 6)
                    settle_action(hwnd, 8, start=start)
                    break
                wait_for_idle()
            quick_save()
            read_passages()
        if mode == 'volcano-ancient-door':
            wait_log('Miejsce. Równiny z gejzerem.')
            send(0x72, .45)
            seek_passage('Badaj. Prastare drzwi')
            relocate('Prastare drzwi')
            start = log.stat().st_size
            send(0x79, .5)
            wait_log('Dodano czynność. Badaj. Prastare drzwi.', start=start)
            hold('F', 5)
            settle_action(hwnd, 14, start=start)
            quick_save()
            read_passages()
        if mode == 'volcano-geyser-gate':
            wait_log('Miejsce. Równiny z gejzerem.')
            send(0x72, .45)
            if os.environ.get('VENT_ALREADY_OPEN') != '1':
                seek_passage('Badaj. Skała przy gejzerze')
                relocate('Skała przy gejzerze')
                start = log.stat().st_size
                send(0x79, .4)
                wait_log('Dodano czynność. Badaj. Skała przy gejzerze.', start=start)
                hold('F', 6)
                settle_action(hwnd, 8, start=start)
                wait_for_idle()
                quick_save()
            take_scripted_passage('Eksploruj', 'Skała przy gejzerze')
            quick_save()
            read_passages()
        if mode in {'volcano-vent-rest', 'volcano-vent-high-energy'}:
            send(0x72, .45)
            if mode == 'volcano-vent-rest':
                wait_log('Miejsce. Równiny z gejzerem.')
                map_to('Zachodnie równiny nadrzeczne', previous_island=True)
                settle_action(hwnd, 4)
                quick_save()
            else:
                wait_log('Miejsce. Zachodnie równiny nadrzeczne.')
            for _ in range(12):
                needs = wait_for_idle()
                if 'Bez deszczu.' in needs:
                    break
                hold('F', 6)
            else:
                raise RuntimeError('Rain did not clear at the camp')
            sleep_on_bed(minimum=96)
            wait_for_idle()
            quick_save()
            map_to('Równiny z gejzerem', next_island=True)
            settle_action(hwnd, 4)
            wait_for_idle()
            quick_save()
            take_scripted_passage('Eksploruj', 'Skała przy gejzerze')
            settle_action(hwnd, 5)
            quick_save()
            read_passages()
        if mode in {'river-bed-upgrade', 'river-bed-upgrade-build'}:
            wait_log('Miejsce. Zachodnie równiny nadrzeczne.')
            row = pause_recipe('Plany łóżka')
            if mode == 'river-bed-upgrade':
                print(row, flush=True)
                for direction in (0x27, 0x27, 0x27, 0x27, 0x28, 0x25, 0x25, 0x25, 0x25):
                    start = log.stat().st_size
                    tap_menu(direction)
                    send(0x75, .4)
                    print(wait_log('Plany wytwórcze', start=start), flush=True)
                quick_save()
            else:
                recipe = os.environ['UPGRADE_RECIPE']
                row = find_tool_recipe(row, recipe.casefold())
                assert 'Możesz zbudować' in row, row
                start = log.stat().st_size
                send(0x20, 2, explain=True)
                row = wait_log('Tryb układania', start=start)
                if 'Można ustawić tutaj' not in row:
                    start = log.stat().st_size
                    send(0x24, .5, extended=True)
                    wait_log('Znaleziono wolne pole', start=start, timeout=85)
                start = log.stat().st_size
                send(0x20, 2.6)
                settle_action(hwnd, 4, start=start)
                close_plans()
                quick_save()
                read_passages()
        if mode == 'hieroglyph-third':
            wait_log('Miejsce. Równiny z gejzerem.')
            send(0x72, .45)
            pick_up_hieroglyph()
            if os.environ.get('TEST_ANCIENT_DOOR') == '1':
                seek_passage('Badaj. Prastare drzwi')
                relocate('Prastare drzwi')
                start = log.stat().st_size
                send(0x79, .45)
                wait_log('Dodano czynność. Badaj. Prastare drzwi.', start=start)
                hold('F', 3)
                settle_action(hwnd, 8, start=start)
            travel('Dżungla wulkaniczna')
            settle_action(hwnd, 4)
            pick_up_hieroglyph()
        if mode == 'hieroglyph-second':
            send(0x72, .45)
            for index, region in enumerate(('Dżungla południowej rzeki', 'Wschodnie równiny nadrzeczne',
                                            'Dżungla Kamiennej Czaszki', 'Ciemna jaskinia')):
                map_to(region, previous_island=index == 0)
                settle_action(hwnd, 3)
                pick_up_hieroglyph()
        if mode in {'hieroglyph-first', 'hieroglyph-first-resume'}:
            send(0x72, .45)
            if mode == 'hieroglyph-first':
                map_to('Plaża z przystanią', previous_island=True)
                settle_action(hwnd, 3)
                pick_up_hieroglyph()
            map_to('Głęboka dżungla')
            settle_action(hwnd, 3)
            pick_up_hieroglyph()
            travel('Laguna wraku')
            settle_action(hwnd, 5)
            pick_up_hieroglyph()
            travel('Głęboka dżungla')
            settle_action(hwnd, 4)
            wait_for_idle()
            quick_save()
        if mode == 'hieroglyph-recover':
            boot_location = wait_log('Miejsce.')
            send(0x72, .45)
            regions = ('Dżungla południowej rzeki', 'Dżungla Kamiennej Czaszki')
            if regions[1] in boot_location:
                regions = regions[1:]
            for region in regions:
                if region not in boot_location:
                    map_to(region)
                    settle_action(hwnd, 4)
                recover_hieroglyph()
            map_to('Zachodnia plaża')
            settle_action(hwnd, 4)
            quick_save()
        if mode == 'temple-stele':
            wait_log('Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            row = bench_recipe('Plany obiektów rekreacyjnych')
            row = find_tool_recipe(row, '. starodawna stela.')
            assert 'Możesz zbudować' in row, row
            craft_focused_recipe()
            wait_for_idle()
            quick_save()
        if mode in {'temple-inspect', 'temple-open'}:
            first_pass = mode == 'temple-inspect'
            wait_log('Miejsce. Głęboka dżungla.' if first_pass else 'Miejsce. Zachodnia plaża.')
            send(0x72, .45)
            map_to('Równiny z gejzerem', next_island=2 if first_pass else 1)
            settle_action(hwnd, 6)
            wait_for_idle()
            seek_passage('Badaj. Prastare drzwi')
            relocate('Prastare drzwi')
            start = log.stat().st_size
            send(0x79, .45)
            wait_log('Dodano czynność. Badaj. Prastare drzwi.', start=start)
            settle_action(hwnd, 14, start=start)
            quick_save()
            read_passages()
        if mode == 'temple-enter':
            wait_log('Miejsce. Równiny z gejzerem.')
            send(0x72, .45)
            hold('F', 9)
            settle_action(hwnd, 7)
            wait_for_idle()
            quick_save()
            rows = read_passages()
            if any('Eksploruj. Prastare drzwi.' in row for row in rows):
                take_scripted_passage('Eksploruj', 'Prastare drzwi')
                wait_for_idle()
                quick_save()
                read_passages()
        if mode == 'temple-retry':
            wait_log('Miejsce. Równiny z gejzerem.')
            send(0x72, .45)
            wait_for_idle()
            seek_passage('Badaj. Prastare drzwi')
            start = log.stat().st_size
            send(0x79, .5)
            wait_log('Dodano czynność. Badaj. Prastare drzwi.', start=start)
            hold('F', 8)
            settle_action(hwnd, 16, start=start)
            wait_for_idle()
            quick_save()
            read_passages()
        if mode == 'temple-summit':
            wait_log('Miejsce. Wnętrze świątyni.')
            send(0x72, .45)
            sleep_on_ground(use_scanner=True, minimum=66)
            row = take_scripted_passage('Eksploruj', 'Ukryte schody')
            assert 'szczyt' in row.casefold(), row
            wait_for_idle()
            quick_save()
            read_passages()
        if mode == 'temple-forge':
            wait_log('Miejsce. Wnętrze świątyni.')
            send(0x72, .45)
            for try_other_side in (False, True, True, True):
                row = match_action_row(lambda row: 'korona' in row.casefold() and 'Podnieś.' in row)
                start = log.stat().st_size
                act_on_row(row, 5, different_side=try_other_side)
                wait_for_idle()
                result = log.read_bytes()[start:].decode('utf8', errors='replace')
                if '[prism] NVDA status=0 Podniesiono. Korona Lamy.' in result:
                    break
            else:
                raise RuntimeError('The crown stayed on the ground')
            wait_for_idle()
            quick_save()
            row = match_action_row(lambda row: 'kuźni' in row.casefold() and 'napraw' in row.casefold())
            start = log.stat().st_size
            act_on_row(row, 10)
            hold('F', 8)
            settle_action(hwnd, 10, start=start)
            wait_for_idle()
            quick_save()
            row = match_action_row(lambda row: 'kuźni' in row.casefold() and 'wytwórz' in row.casefold())
            act_on_row(row, 5)
            send(0x75, .8)
            quick_save()
        if mode == 'forge-plans':
            wait_log('Miejsce. Wnętrze świątyni.')
            send(0x72, .45)
            wait_for_idle()
            for different_side in (False, True, True, True):
                row = match_action_row(lambda row: 'Kuźnia.' in row and 'Wytwórz' in row)
                start = log.stat().st_size
                act_on_row(row, 4, different_side=different_side)
                try:
                    wait_with_ok('Plany i pomysły.', start=start, timeout=7)
                    break
                except RuntimeError:
                    wait_for_idle()
            else:
                raise RuntimeError('The forge did not open its plans')
            for button in (0x20, 0x75):
                send(button, 1, explain=True)
            quick_save()
        if mode == 'summit-radio':
            wait_log('Miejsce. Szczyt')
            send(0x72, .45)
            place_inventory_object('Radiostacja samolotowa')
            row = match_action_row(lambda row: 'Napraw nadajnik.' in row and 'Radiostacja samolotowa' in row)
            act_on_row(row, 9)
            wait_for_idle()
            quick_save()
            match_action_row(lambda row: 'Wyślij SOS.' in row and 'Radiostacja samolotowa' in row)
        if mode == 'summit-sos':
            wait_log('Miejsce. Szczyt wulkanu.')
            send(0x72, .45)
            row = match_action_row(lambda row: 'Wyślij SOS.' in row and 'Radiostacja samolotowa' in row)
            start = log.stat().st_size
            act_on_row(row, 30)
            send(0x75, 1.1)
            settle_action(hwnd, 20, start=start)
            quick_save()
        if mode == 'summit-return':
            start = log.stat().st_size
            send(0x75, .85)
            row = wait_log('Ratunek już nadciąga', start=start)
            if 'Wybrano. Tak' not in row:
                start = log.stat().st_size
                send(0x28, .65, extended=True, explain=True)
                wait_log('Wybrano. Tak', start=start)
            start = log.stat().st_size
            send(0x20, 1.1)
            settle_action(hwnd, 8, start=start)
            assert 'Szczyt wulkanu' in wait_for_idle()
            quick_save()
            start = log.stat().st_size
            send(0x77, .6)
            wait_log('Wczytano szybki zapis.', start=start, timeout=18)
            assert 'Szczyt wulkanu' in needs_readout()
        if mode == 'pole-unlock':
            location = wait_log('Miejsce.')
            send(0x72, .45)
            if 'Zachodnia plaża' in location:
                map_to('Pierwsza plaża', previous_island=True)
                settle_action(hwnd, 4)
            needs = wait_for_idle()
            if int(re.search(r'Pęcherz (\d+) procent', needs)[1]) < 25:
                hold('F', 9)
                settle_action(hwnd, 4)
                needs = wait_for_idle()
            if int(re.search(r'Energia (\d+) procent', needs)[1]) < 45:
                sleep_on_ground(use_scanner=True, minimum=68)
                wait_for_idle()
            raise_food(45)
            quick_save()
            equip_tool('Włócznia z bambusa')
            row = match_action_row(lambda row: 'Czynności. Poluj na rybę.' in row and 'Odległość 16,4.' in row)
            relocate('Ławica ryb')
            start = log.stat().st_size
            send(0x79, .30)
            wait_log('Ryba wyskoczyła.', start=start, timeout=10)
            row = match_action_row(lambda row: 'Czynności. Dźgnij rybę.' in row)
            start = log.stat().st_size
            send(0x79, .3)
            wait_log('Czekam na wyskok ryby.', start=start)
            wait_log('Trafiono rybę.', start=start, timeout=15)
            hold('F', 12)
            settle_action(hwnd, 10)
            send(0x54, 2.0)
            wait_for_idle()
            quick_save()
            try:
                row = match_action_row(lambda row: 'Czynności. Rozpal ogień. Palenisko.' in row)
            except RuntimeError:
                pass
            else:
                act_on_row(row, 8)
                wait_for_idle()
            cook_with_fish()
            quick_save()
            wait_for_idle()
            map_to('Zachodnia plaża', next_island=1)
            settle_action(hwnd, 4)
            quick_save()
        if mode == 'pole-craft':
            location = wait_log('Miejsce.')
            send(0x72, .45)
            wait_for_idle()
            row = find_tool_recipe(bench_recipe('Plany narzędzi'), '. wędka bambusowa.')
            assert 'Możesz zbudować' in row, row
            craft_focused_recipe()
            equip_tool('Wędka bambusowa')
            quick_save()
        if mode == 'pole-early':
            row = wait_log('Miejsce.')
            send(0x72, .45)
            if 'Pierwsza plaża' in row:
                wait_for_idle()
                row = take_scripted_passage('Eksploruj', 'Krzaki cierniowe')
                assert 'Głęboka dżungla' in row, row
                quick_save()
            settle_action(hwnd, 7, start=0)
            wait_for_idle()
            raise_food(35)
            harvest('Zbieraj pnącza. Pnącza.', 3, minimum_supply=3)
            harvest('Zbieraj liście. Palma bananowa.', 3, minimum_supply=3)
        if mode == 'pole-roof':
            wait_log('Miejsce. Głęboka dżungla.')
            send(0x72, .45)
            settle_action(hwnd, 9, start=0)
            wait_for_idle()
            place_roofs(1)
            finish_roof()
            wait_for_idle()
            quick_save()
        if mode == 'pole-plan':
            row = wait_log('Miejsce.')
            send(0x72, .45)
            if 'Głęboka dżungla' in row:
                map_to('Pierwsza plaża')
                settle_action(hwnd, 4)
                wait_for_idle()
                quick_save()
            row = bench_recipe('Plany narzędzi')
            row = find_tool_recipe(row, '. wędka bambusowa.')
            quick_save()
            assert 'Możesz zbudować' in row, row
            craft_focused_recipe()
        if mode == 'pole-resources':
            wait_log('Miejsce. Pierwsza plaża.')
            send(0x72, .45)
            sleep_on_ground(use_scanner=True, minimum=75)
            wait_for_idle()
            quick_save()
            harvest('Zbieraj bambus.', 9, minimum_supply=9)
            for _ in range(4):
                shell_pickup()
            map_to('Głęboka dżungla')
            settle_action(hwnd, 3)
            wait_for_idle()
            harvest('Zbieraj pnącza.', 20, minimum_supply=3)
            harvest('Zbieraj liście. Palma bananowa.', 15, minimum_supply=3)
            quick_save()
            map_to('Pierwsza plaża')
            settle_action(hwnd, 3)
            wait_for_idle()
            row = bench_recipe('Plany narzędzi')
            assert 'Siekierka z muszli.' in row and 'Możesz zbudować' in row, row
            craft_focused_recipe()
            map_to('Głęboka dżungla')
            settle_action(hwnd, 3)
            wait_for_idle()
            harvest('Zbieraj miękkie drewno. Drzewo okoume.', 5, minimum_supply=5)
            quick_save()
        if mode == 'pole-training':
            wait_log('Miejsce. Głęboka dżungla.')
            send(0x72, .45)
            wait_for_idle()
            place_roofs(4)
            for _ in range(4):
                finish_roof()
                wait_for_idle()
                quick_save()
            map_to('Pierwsza plaża')
            settle_action(hwnd, 3)
            wait_for_idle()
            quick_save()
        if mode == 'pole-cast':
            wait_log('Miejsce.')
            send(0x72, .45)
            needs = wait_for_idle()
            if int(re.search(r'Energia (\d+) procent', needs)[1]) < 45:
                sleep_on_ground(use_scanner=True, minimum=55)
                wait_for_idle()
            match_action_row(lambda row: 'Czynności. Poluj na rybę.' in row)
            relocate('Ławica ryb')
            quick_save()
            start = equip_tool('Wędka bambusowa')
            send(0x75, .8)
            quick_save()
            if 'Łowienie na wędkę' not in log.read_bytes()[start:].decode('utf8', errors='replace'):
                row = match_action_row(lambda row: 'wędka' in row.casefold() or 'wędkuj' in row.casefold() or 'zarzuć' in row.casefold())
                act_on_row(row, 4)
                send(0x75, .8)
            for _ in range(8):
                time.sleep(1.5)
                quick_save()
        if mode == 'pole-start':
            wait_log('Miejsce.')
            send(0x72, .45)
            row = match_action_row(lambda row: 'Czynności. Wędkuj. Wędka bambusowa.' in row)
            act_on_row(row, 3)
            for _ in range(10):
                time.sleep(1.5)
                quick_save()
        if mode == 'workbench-tools':
            wait_log('Miejsce. Pierwsza plaża.')
            send(0x72, .5)
            bench_recipe('Plany narzędzi')
            quick_save()
            for buttons in ((0x27, 0x27, 0x27, 0x27), (0x28, 0x25, 0x25, 0x25, 0x25),
                            (0x28, 0x27, 0x27, 0x27, 0x27), (0x28, 0x25, 0x25, 0x25, 0x25)):
                for code in buttons:
                    send(code, .55, extended=True, explain=True)
        if mode == 'raft-cross':
            wait_log('Miejsce. Plaża z przystanią.')
            start = log.stat().st_size
            send(0x73, .5)
            needs = wait_log('Potrzeby. Sim Nowak.', start=start)
            food = int(re.search(r'Pożywienie (\d+) procent', needs)[1])
            energy = int(re.search(r'Energia (\d+) procent', needs)[1])
            if food < 20 or energy < 74:
                row = select_action_category()
                seek_action(hwnd, 'Przygotuj posiłek. Palenisko.', row)
                relocate('Palenisko')
                start = log.stat().st_size
                send(0x75, .8)
                rows = log.read_bytes()[start:].decode('utf8', errors='replace').splitlines()
                if any('Jedzenie.' in row and 'Upuść' in row for row in rows if row.startswith('[prism] NVDA status=0')):
                    row = select_action_category()
                    seek_action(hwnd, 'Upuść. Jedzenie.', row)
                    start = log.stat().st_size
                    send(0x79, .8)
                    wait_log('Dodano czynność. Upuść. Jedzenie.', start=start)
                    settle_action(hwnd, 2, start=start)
                    send(0x74, .6)
            if food < 20:
                eat_from_inventory('Banan', use_scanner=False)
                send(0x74, .6)
            if energy < 74:
                sleep_on_ground(minimum=74)
                send(0x74, .6)
            board_raft()
        if mode == 'raft-board':
            wait_log('Miejsce. Plaża z przystanią.')
            send(0x73, .5)
            board_raft()
        if mode == 'raft-rest':
            wait_log('Miejsce. Plaża z przystanią.')
            row = select_action_category()
            seek_action(hwnd, 'Włóż do wyposażenia. Drewno z morza.', row)
            relocate('Drewno z morza')
            sleep_on_ground(minimum=74)
            send(0x74, .8)
            board_raft()
        if mode == 'jungle-rest-for-raft':
            wait_log('Miejsce. Plaża z przystanią.')
            send(0x54, .8)
            travel('Głęboka dżungla')
            settle_action(hwnd, 4)
            send(0x74, .8)
            sleep_on_ground(use_scanner=True, minimum=74)
            send(0x74, .8)
            travel('Plaża z przystanią')
            settle_action(hwnd, 4)
            send(0x74, .8)
            board_raft()
        if mode == 'dock-meal':
            wait_log('Miejsce. Plaża z przystanią.')
            cook_with_fruit()
            send(0x73, .5)
            send(0x74, 2)
        if mode == 'dock-plate-stock':
            wait_log('Miejsce. Plaża z przystanią.')
            choose_fruit_ingredient()
            send(0x74, .8)
            tap_menu(0x28)
            tap_menu(0x28)
            send(0x74, .8)
            start = log.stat().st_size
            send(0x20, .6)
            wait_with_ok('Jedzenie. Pij', start=start, timeout=18, spoken='Jedzenie. Pij')
            send(0x74, 2)
        if mode == 'dock-cook-controls':
            wait_log('Miejsce. Plaża z przystanią.')
            choose_fruit_ingredient()
            tap_menu(0x28)
            start = log.stat().st_size
            send(0x20, .7)
            wait_with_ok('Jedzenie. Pij', start=start, timeout=16)
            row = select_action_category()
            seek_action(hwnd, 'Pij. Jedzenie.', row)
            start = log.stat().st_size
            send(0x79, .45)
            wait_log('Dodano czynność. Pij. Jedzenie.', start=start)
            wait_with_ok('Jedzenie. Upuść', start=start, timeout=17)
            row = select_action_category()
            seek_action(hwnd, 'Upuść. Jedzenie.', row)
            start = log.stat().st_size
            send(0x79, .45)
            wait_log('Dodano czynność. Upuść. Jedzenie.', start=start)
            wait_with_ok('Jedzenie. Podnieś', start=start, timeout=14)
            send(0x54, .55)
            send(0x73, .5)
            send(0x74, .8)
            start = log.stat().st_size
            send(0x1b, 2.75, explain=True)
            wait_log('Pauza.', start=start, timeout=7)
            send(0x54, 1.8)
            start = log.stat().st_size
            send(0x45, 2.5, explain=True)
            wait_log('Wyposażenie.', start=start, timeout=7)
        if mode == 'dock-reopen-menus':
            wait_log('Miejsce. Plaża z przystanią.')
            start = log.stat().st_size
            send(0x1b, 2.6, explain=True)
            wait_log('Pauza.', start=start, timeout=6)
            send(0x54, 1.8)
            start = log.stat().st_size
            send(0x45, 2.5, explain=True)
            wait_log('Wyposażenie.', start=start, timeout=6)
        if mode == 'dock-drink':
            wait_log('Miejsce. Plaża z przystanią.')
            row = select_action_category()
            row = seek_action(hwnd, 'Pij. Jedzenie.', row)
            distance = re.search(r'Odległość (\d+,\d+)', row)
            if distance and float(distance[1].replace(',', '.')) > 1.75:
                relocate('Jedzenie')
            start = log.stat().st_size
            send(0x79, .6)
            wait_log('Dodano czynność. Pij. Jedzenie.', start=start)
            settle_action(hwnd, 14, start=start)
            send(0x73, .5)
            send(0x74, 2)
        if mode == 'roof-build':
            wait_log('Miejsce. Plaża z przystanią.')
            place_roofs(1)
            send(0x74, 2)
        if mode == 'roof-finish':
            wait_log('Miejsce. Plaża z przystanią.')
            finish_roof()
            send(0x74, 2)
        if mode == 'roof-materials':
            wait_log('Miejsce. Plaża z przystanią.')
            eat_from_inventory('Banan')
            eat_from_inventory('Banan')
            send(0x73, .5)
            send(0x74, .65)
            harvest('Zbieraj liście. Palma bananowa.', 5)
            travel('Głęboka dżungla', from_actions=True)
            settle_action(hwnd, 4)
            row = select_action_category()
            harvest('Zbieraj pnącza.', 6, row)
            travel('Plaża z przystanią', from_actions=True)
            settle_action(hwnd, 4)
            send(0x74, 2)
        if mode == 'roof-training':
            wait_log('Miejsce. Plaża z przystanią.')
            send(0x73, .5)
            place_roofs(2)
            send(0x74, .6)
            finish_roof()
            send(0x74, .6)
            finish_roof()
            send(0x74, .6)
            settle_action(hwnd, 5)
            sleep_on_ground(use_scanner=True)
            send(0x74, 2)
        if mode == 'dock-fire':
            wait_log('Miejsce. Plaża z przystanią.')
            if not checkpoint:
                eat_from_inventory('Banan')
                send(0x74, .65)
            start = log.stat().st_size
            send(0x73, .45)
            needs = wait_log('Energia', start=start)
            if int(re.search(r'Energia (\d+) procent', needs)[1]) < 65:
                sleep_on_ground(use_scanner=True)
                send(0x74, .65)
            place_blueprints(1, 'Plany palenisk i pieców', 'Palenisko improwizowane', 5,
                             {'Plany narzędzi': (0x27,), 'Plany dachu': (0x26, 0x27, 0x26, 0x27)})
            send(0x74, .65)
            finish_construction('Zbuduj palenisko', 'Palenisko')
            send(0x74, 2)
        if mode == 'dock-roof':
            wait_log('Miejsce. Plaża z przystanią.')
            eat_from_inventory('Banan')
            harvest('Zbieraj liście. Palma bananowa.', 2)
            travel('Głęboka dżungla', from_actions=True)
            settle_action(hwnd, 3)
            row = select_action_category()
            harvest('Zbieraj pnącza.', 4, row)
            travel('Plaża z przystanią', from_actions=True)
            settle_action(hwnd, 3)
            send(0x74, .8)
            place_roofs(1)
            send(0x74, .8)
            finish_roof()
            send(0x74, 2)
        if mode == 'map-dock':
            send(0x1b, 2)
            for _ in range(3):
                send(0x27, .55, extended=True)
            wait_log('Pauza. Mapa wyspy')
            send(0x20, 2)
            wait_log('Czy na pewno chcesz przejść na mapę wyspy?')
            send(0x28, .8, extended=True)
            wait_log('Wybrano. Tak')
            send(0x20, 6, explain=True)
            send(0x74, 2)
        if mode == 'map-step':
            start = log.stat().st_size
            send(0x22, 2.5, extended=True)
            wait_log('Mapa wyspy. Pierwsza plaża', start=start)
            start = log.stat().st_size
            send(0x22, 2.5, extended=True)
            wait_log('Mapa wyspy. Głęboka dżungla', start=start)
            send(0x20, 1)
            settle_action(hwnd, 12)
            wait_log('Miejsce. Głęboka dżungla.', timeout=20)
            send(0x74, 2)
        if mode == 'pause-inventory':
            send(0x1b, 2)
            send(0x27, 1, extended=True)
            wait_log('Pauza. Wyposażenie')
            send(0x20, 3, explain=True)
            for button in (0x46, 0x46, 0x46, 0x46, 0x28, 0x27, 0x28):
                send(button, .6, extended=button != 0x46, explain=True)
            send(0x74, 2)
        if mode == 'raft-materials':
            wait_log('Miejsce. Plaża z przystanią.')
            send(0x73, .4)
            send(0x72, .4)
            start = log.stat().st_size
            switch_category(hwnd, 0x22)
            row = wait_log('Czynności.', start=start)
            seek_action(hwnd, 'Zbieraj liście palmowe. Palma kokosowa.', row)
            take_action(hwnd, 'Zbieraj liście palmowe. Palma kokosowa.')
            settle_action(hwnd, 28)
            send(0x75, .5)
            send(0x54, 2)
            send(0x74, 2)
        if mode in {'jungle-materials', 'jungle-remaining'}:
            wait_log('Miejsce. Głęboka dżungla.')
            if mode == 'jungle-remaining':
                wait_log('Udało Ci się rozwinąć umiejętność!', timeout=12)
                time.sleep(1.25)
                send(0x20, 1.25)
            send(0x54, 1)
            send(0x72, .4)
            start = log.stat().st_size
            switch_category(hwnd, 0x22)
            wait_log('Czynności.', start=start)
            harvest('Zbieraj pnącza.', 30 if mode == 'jungle-materials' else 8)
            harvest('Zbieraj bambus.', 49)
            harvest('Zbieraj liście palmowe.', 10)
            travel('Plaża z przystanią', from_actions=True)
            settle_action(hwnd, 8)
            send(0x74, 2)
        if mode in {'native-save', 'campaign-save'}:
            if mode == 'campaign-save':
                wait_log('Miejsce. Zachodnia plaża.')
                wait_for_idle()
                pause_seek('Plany', direction=0x27)
                for duration in (.16, .075, .025, .195, .105):
                    start = log.stat().st_size
                    tap_menu(0x28, duration)
                    send(0x75, .3)
                    row = wait_log('Pauza.', start=start)
                    if any(label in row for label in ('Cele', 'Zbiory', 'Moda i uroda', 'Zapisz / Wyjdź')):
                        break
                else:
                    raise RuntimeError('The second pause row did not retain focus')
                for _ in range(4):
                    if 'Zapisz / Wyjdź' in row:
                        break
                    start = log.stat().st_size
                    tap_menu(0x27)
                    send(0x75, .3)
                    row = wait_log('Pauza.', start=start)
                assert 'Zapisz / Wyjdź' in row, row
                start = log.stat().st_size
                send(0x20, 1, explain=True)
                wait_log('Co chcesz zrobić? Wybrano. Zapisz', start=start)
            else:
                wait_log('Zapisz / Wyjdź.')
            send(0x75, .4)
            start = log.stat().st_size
            send(0x20, 1)
            wait_log('Gniazdo MEMORY CARD 1', start=start)
            send(0x75, .25)
            start = log.stat().st_size
            send(0x20, .5)
            wait_log('Czy chcesz sformatować', start=start)
            send(0x26, .4, extended=True)
            wait_log('Wybrano. Tak', start=start)
            start = log.stat().st_size
            send(0x20, .4)
            wait_log('Czy na pewno chcesz sformatować', start=start)
            send(0x26, .4, extended=True)
            wait_log('Wybrano. Tak', start=start)
            send(0x20, 1)
            wait_log('Formatowanie zakończone.')
            start = log.stat().st_size
            send(0x20, .5)
            wait_log('Zapis zakończony', start=start, timeout=30)
            assert (folder/'card.ps2').stat().st_size == 8650752
            send(0x20, 1)
        if mode == 'jungle-plant':
            wait_log('Miejsce. Głęboka dżungla.')
            send(0x72, .4)
            start = log.stat().st_size
            switch_category(hwnd, 0x22)
            row = wait_log('Czynności.', start=start)
            seek_action(hwnd, 'Zbieraj bambus.', row)
            relocate('Zbieraj bambus.')
            send(0x79, 6)
            send(0x74, .7)
            settle_action(hwnd, 20)
            send(0x74, 2)
        if mode == 'jungle-bamboo-leaves':
            wait_log('Miejsce. Głęboka dżungla.')
            send(0x72, .4)
            start = log.stat().st_size
            switch_category(hwnd, 0x22)
            row = wait_log('Czynności.', start=start)
            harvest('Zbieraj bambus.', 22, row)
            harvest('Zbieraj liście palmowe.', 10)
            travel('Plaża z przystanią', from_actions=True)
            settle_action(hwnd, 8)
            send(0x74, 2)
        if mode == 'jungle-recover':
            wait_log('Miejsce. Głęboka dżungla.')
            send(0x73, .7)
            wait_log('Energia')
            sleep_on_ground(use_scanner=True)
            send(0x74, .45)
            send(0x72, .4)
            harvest('Zbieraj bambus.', 11)
            harvest('Zbieraj liście palmowe.', 10)
            travel('Plaża z przystanią', from_actions=True)
            settle_action(hwnd, 8)
            send(0x74, 2)
        if mode == 'beach-recovery':
            wait_log('Miejsce. Głęboka dżungla.')
            start = log.stat().st_size
            switch_category(hwnd, 0x22)
            row = wait_log('Czynności.', start=start)
            seek_action(hwnd, 'Jedz. Banan.', row)
            take_action(hwnd, 'Jedz. Banan.')
            settle_action(hwnd, 10)
            send(0x73, .5)
            map_to('Pierwsza plaża')
            settle_action(hwnd, 6)
            send(0x74, 2)
        if mode == 'beach-rest':
            wait_log('Miejsce. Pierwsza plaża.')
            hold('W', 1.65)
            time.sleep(.8)
            sleep_on_ground()
            send(0x74, 2)
        if mode in {'jungle-provisions', 'jungle-to-dock'}:
            wait_log('Miejsce. Głęboka dżungla.')
            send(0x73, .4)
            wait_log('Pożywienie')
            if mode == 'jungle-provisions':
                send(0x72, .4)
                start = log.stat().st_size
                switch_category(hwnd, 0x22)
                row = wait_log('Czynności.', start=start)
                harvest('Zbieraj banany. Palma bananowa.', 1, row)
            eat_from_inventory('Banan')
            start = log.stat().st_size
            send(0x73, .4)
            wait_log('Pożywienie', start=start)
            send(0x74, .7)
            if mode == 'jungle-to-dock':
                send(0x72, .4)
                row = select_action_category()
                harvest('Zbieraj liście. Palma bananowa.', 3, row)
                travel('Plaża z przystanią', from_actions=True)
                settle_action(hwnd, 8)
                send(0x74, 2)
        if mode == 'personal-skills':
            wait_log('Miejsce. Głęboka dżungla.')
            pause_seek('Informacje osobiste')
            send(0x20, 1.1, explain=True)
            wait_log('Związki')
            send(0x46, .7)
            wait_log('Praca')
            start = log.stat().st_size
            send(0x46, .7, explain=True)
            wait_log('Zdolności techniczne', start=start)
            send(0x46, .7, explain=True)
            wait_log('Osobowość')
            send(0x54, 1.2, explain=True)
        if mode == 'jungle':
            wait_log('Miejsce. ')
            start = log.stat().st_size
            switch_category(hwnd, 0x21)
            for i in range(12):
                row = wait_log('Przejścia.', start=start)
                start = log.stat().st_size
                send(0x22, .28, extended=True)
            for i in range(12):
                send(0x22, .22, extended=True)
            send(0x74, 2)
        if mode in {'lagoon', 'dock'}:
            wait_log('Miejsce. Głęboka dżungla.')
            start = log.stat().st_size
            switch_category(hwnd, 0x21)
            row = wait_log('Przejścia.', start=start)
            region = 'Laguna wraku' if mode == 'lagoon' else 'Plaża z przystanią'
            for _ in range(12):
                if 'Przejdź. ' + region in row:
                    break
                start = log.stat().st_size
                send(0x22, .28, extended=True)
                row = wait_log('Przejścia.', start=start)
            else:
                raise RuntimeError('No passive exit toward the shipwreck')
            send(0x2e, .25, extended=True)
            wait_log('Przeniesiono Sima.')
            send(0x79, .25)
            wait_log('Wchodzę do przejścia.')
            wait_log('Miejsce. ' + region, timeout=30)
            settle_action(hwnd, 12)
            send(0x75, 2)
            send(0x74, 2)
        if mode == 'scanner-stab':
            switch_category(hwnd, 0x22)
            wait_log('Czynności. Dźgnij rybę')
            for _ in range(6):
                send(0x79, 1.8)
            settle_action(hwnd, 12)
            send(0x54, 2)
            send(0x45, 2)
            send(0x46, 2, explain=True)
            send(0x75, 2)
            send(0x74, 2)
        if mode == 'catch-inv':
            send(0x54, 1.5)
            send(0x45, 2)
            send(0x46, 2, explain=True)
            for button in (0x28, 0x28, 0x28, 0x28, 0x26, 0x27, 0x26):
                send(button, 1, extended=True)
            send(0x74, 2)
        if mode == 'tool-plans':
            send(0x1b, 2.5)
            wait_log('Pauza. Plany')
            send(0x20, 3)
            last = next(line for line in reversed(log.read_text(encoding='utf-8', errors='replace').splitlines())
                        if line.startswith('[prism] NVDA status=0 Plany i pomysły.'))
            if 'Plany palenisk' in last:
                send(0x25, extended=True)
            wait_log('Plany i pomysły. Plany narzędzi')
            send(0x20, 3, explain=True)
            for button in (0x27, 0x28, 0x25, 0x26, 0x27, 0x27):
                send(button, 1.25, extended=True)
            send(0x74, 2)
        if mode == 'map':
            for button in (0x27, 0x27, 0x27):
                send(button, extended=True)
            wait_log('Pauza. Mapa wyspy')
            send(0x20, 2)
            wait_log('Czy na pewno chcesz przejść na mapę wyspy?')
            send(0x28, extended=True)
            wait_log('Wybrano. Tak')
            send(0x20, 6, explain=True)
            for button in (0x27, 0x28, 0x25, 0x46):
                send(button, extended=button != 0x46, explain=True)
        if mode == 'collect':
            send(0x5a, 1.5)
            send(0x73)
            wait_log('Potrzeby.')
            start = log.stat().st_size
            switch_category(hwnd, 0x22)
            row = wait_log('Czynności.', start=start)
            seek_action(hwnd, 'Jedz. Kokos.', row)
            take_action(hwnd, 'Jedz. Kokos.')
            wait_log('Wskazówka dla rozbitka 4', timeout=40, start=start)
            send(0x20, 2)
            send(0x5a, 1.5)
            send(0x73)
            wait_log('Energia', start=start)
            send(0x45, 2)
            wait_log('Mata do spania', start=start)
            send(0x20, 2, explain=True)
            send(0x74, 2)
        if mode == 'sleep':
            start = log.stat().st_size
            switch_category(hwnd, 0x22)
            row = wait_log('Czynności.', start=start)
            seek_action(hwnd, 'Śpij na ziemi.', row)
            send(0x79, .75)
            wait_log('Dodano czynność. Śpij na ziemi.')
            settle_action(hwnd, 15)
            send(0x73)
            send(0x74, 2)
        if mode == 'skip':
            send(0x75)
            wait_log('Twój Sim się rozbił!')
            send(0x20, 2, explain=True)
            wait_log('Czy chcesz skorzystać z samouczka?', timeout=16)
            start = log.stat().st_size
            send(0x28, 1, extended=True, explain=True)
            wait_log('Wybrano. Nie', start=start)
            send(0x20, 5, explain=True)
            send(0x74, 2)
        if mode == 'crew':
            send(0x75)
            send(0x20, 2)
            send(0x28, 2, extended=True, explain=True)
            send(0x20, 2, explain=True)
            for button in (0x28, 0x28, 0x26, 0x28, 0x27):
                send(button, extended=True, explain=True)
        if mode == 'crew-two':
            create_second_crew_member()
        if mode == 'crew-start':
            start = log.stat().st_size
            send(0x75, .9)
            row = wait_log('Wybierz początkowego członka załogi.', start=start)
            if 'Marek Kowalski' not in row:
                start = log.stat().st_size
                send(0x27, .8, extended=True, explain=True)
                wait_log('Marek Kowalski. 2 z 2', start=start)
            start = log.stat().st_size
            send(0x20, 2, explain=True)
            row = wait_log('Czy chcesz rozpocząć grę z wybranym Simem?', start=start, timeout=16)
            if 'Wybrano. Tak' not in row:
                start = log.stat().st_size
                send(0x28, .8, extended=True, explain=True)
                wait_log('Wybrano. Tak', start=start)
            start = log.stat().st_size
            send(0x20, 2.2, explain=True)
            row = wait_log('Czy chcesz zapisać grę przed kontynuacją?', start=start, timeout=16)
            if 'Wybrano. Nie' not in row:
                start = log.stat().st_size
                send(0x28, .8, extended=True, explain=True)
                wait_log('Wybrano. Nie', start=start)
            start = log.stat().st_size
            send(0x20, 2.2, explain=True)
            wait_log('Miejsce. Pierwsza plaża.', start=start, timeout=55)
            assert 'Marek Kowalski' in needs_readout()
        if mode == 'crew-gender':
            open_second_crew_editor()
            for button in (0x20, 0x25, 0x20, 0x27, 0x20):
                send(button, .7, extended=button != 0x20, explain=True)
                quick_save()
        if mode == 'crew-cosmetic':
            send(0x28, .8, extended=True, explain=True)
            wait_log('Wybrano. Moda.')
            send(0x20, .9, explain=True)
            wait_log('Wybrano. Głowa.')
            send(0x28, .8, extended=True, explain=True)
            wait_log('Wybrano. Góra.')
            start = log.stat().st_size
            send(0x20, 1.1, explain=True)
            row = wait_log('Góra. Wariant', start=start)
            initial = re.search(r'Wariant (\d+) z (\d+)', row)
            assert initial, row
            start = log.stat().st_size
            send(0x28, .8, extended=True, explain=True)
            row = wait_log('Wariant', start=start)
            selected = re.search(r'Wariant (\d+) z (\d+)', row)
            assert selected and selected[1] != initial[1], row
            start = log.stat().st_size
            send(0x54, .85, explain=True)
            wait_log('Moda. Wybrano. Góra', start=start)
        if mode == 'name':
            for button in (0x28, 0x28, 0x28, 0x20):
                send(button, extended=button == 0x28)
            wait_log('Imię. Sim')
            for ch in 'Łucja':
                assert u.PostMessageW(hwnd, 0x102, ord(ch), 1)
            wait_log('Imię. Łucja')
            start = log.stat().st_size
            send(0x08)
            wait_log('Imię. Łucj', start=start)
            assert u.PostMessageW(hwnd, 0x102, ord('a'), 1)
            send(0x0d)
            wait_log('Nazwisko. Nowak')
            for ch in 'Żurawska':
                assert u.PostMessageW(hwnd, 0x102, ord(ch), 1)
            wait_log('Nazwisko. Żurawska')
            send(0x0d, 2)
            send(0x75)
            send(0x74)
        if mode == 'cas':
            for button in (0x28, 0x28, 0x20, 0x27, 0x28, 0x27, 0x28, 0x27, 0x54):
                send(button, extended=button in [0x27, 0x28], explain=True)
            for button in (0x26, 0x20, 0x27, 0x28, 0x20, 0x27, 0x28, 0x54, 0x54):
                send(button, extended=button in [0x26, 0x27, 0x28], explain=True)
        time.sleep(1)
    finally:
        if hwnd and p.poll() is None:
            u.PostMessageW(hwnd, 0x0010, 0, 0)
        try:
            p.wait(8)
        except TimeoutExpired:
            p.terminate()
            p.wait()
        if previous:
            u.SetForegroundWindow(previous)
if p.returncode:
    raise SystemExit(p.returncode)
