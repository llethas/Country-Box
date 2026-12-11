#!/usr/bin/env python3
# Country-Box under RecompLauncher (relocate.h): the data folder is RECOMPLAUNCHER_DATA ({data}), and a game's saves
# that 1.0.7 to 1.0.9 kept in the old Country-Box-data beside the game's folder are brought over once ({data} has none
# of its own), never replacing anything and never touching the old folder. Run the way RecompLauncher runs it: the
# package folder is the game's folder ({install}), started as
# `env -u APPIMAGE RECOMPLAUNCHER=1 RECOMPLAUNCHER_DATA={install}/recompdata {install}/AppRun`, on scratch HOMEs —
# never the real one. The launcher runs through the real AppRun in a fake package folder, as portable_test.py does.
# No game needed: the old data is a stand-in with saves, settings, a build, logs and caches.
#
#   python3 launcher/tests/recomplauncher_test.py LAUNCHER
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
failures = 0


def check(cond, what):
    global failures
    print(('ok    ' if cond else 'FAIL  ') + what)
    failures += not cond


def install(case, exe):
    """The game's folder as RecompLauncher leaves it: AppRun + the launcher, in a library folder."""
    lib = case / 'Games'
    game = lib / 'Country-Box'
    (game / 'usr' / 'bin').mkdir(parents=True)
    shutil.copy(ROOT / 'launcher' / 'appimage' / 'AppRun', game / 'AppRun')
    (game / 'AppRun').chmod(0o755)
    os.symlink(exe, game / 'usr' / 'bin' / 'country-box-launcher')
    home = case / 'home'
    home.mkdir()
    return lib, game, game / 'recompdata', home


def env_for(home, data=None, **extra):
    env = {k: v for k, v in os.environ.items()
           if k not in ('XDG_DATA_HOME', 'XDG_CACHE_HOME', 'XDG_CONFIG_HOME', 'CB_LAUNCHER_HOME', 'CB_DESKTOP_DIR',
                        'APPIMAGE', 'APPDIR', 'TMPDIR', 'RECOMPLAUNCHER', 'RECOMPLAUNCHER_DATA')}
    env.update(HOME=str(home), CB_LAUNCHER_NO_UPDATE='1', SDL_VIDEO_DRIVER='dummy', CB_DESKTOP_DIR=str(home / 'Desktop'))
    if data is not None:
        env.update(RECOMPLAUNCHER='1', RECOMPLAUNCHER_DATA=str(data))
    env.update(extra)
    return env


def start(game, env, *args):
    """One start of Country-Box (--status by default): rc, the status, stderr."""
    p = subprocess.run([str(game / 'AppRun'), *(args or ('--status',))], env=env, capture_output=True, text=True,
                       timeout=600, cwd=str(game.parent.parent))
    try:
        return p.returncode, json.loads(p.stdout), p.stderr
    except ValueError:
        return p.returncode, {}, p.stderr + p.stdout


SAVE = {'dkctf': b'dkctf save \x00\x01', 'dkcrhd': b'dkcrhd save \x00\x01'}
INI = {'dkctf': 'fullscreen = 1\n', 'dkcrhd': 'fps_limit = display\n'}


def old_data(d, games=('dkctf', 'dkcrhd'), tag=b''):
    """What 1.0.9 left in <library>/Country-Box-data: saves and settings, a build, logs, caches, library.ini."""
    for g in games:
        b = d / 'games' / g
        (b / 'profile' / 'save').mkdir(parents=True)
        (b / 'profile' / 'save' / 'slot0.bin').write_bytes(SAVE[g] + tag)
        (b / 'mp4.ini').write_text(INI[g])
    exe = d / 'games' / games[0] / 'country-box'
    exe.write_bytes(b'\x7fELF' + b'\0' * 4096)
    exe.chmod(0o755)
    (d / 'logs').mkdir()
    (d / 'logs' / 'play.log').write_text('log\n')
    (d / 'cache').mkdir()
    (d / 'cache' / 'junk').write_text('x')
    (d / 'library.ini').write_text(f'[{games[0]}]\nbuild = {d}/games/{games[0]}\n')


def snapshot(d):
    return {str(p.relative_to(d)): (p.read_bytes() if p.is_file() else None) for p in sorted(d.rglob('*'))}


def slot(data, g):
    return data / 'games' / g / 'profile' / 'save' / 'slot0.bin'


def leftovers(d):
    return [str(p.relative_to(d)) for p in d.rglob('*.adopting')]


def main():
    exe = Path(sys.argv[1]).resolve()
    tmp = Path(tempfile.mkdtemp(prefix='cb-recomplauncher-test-'))
    try:
        # 1. a new player: everything in {data}, nothing beside the game's folder or in the home
        lib, game, data, home = install(tmp / 'fresh', exe)
        rc, st, err = start(game, env_for(home, data))
        check(rc == 0 and st.get('home') == str(data), f'new player: the library is {{data}} ({err.strip() or "ok"})')
        check((data / 'tmp').is_dir() and not (lib / 'Country-Box-data').exists() and not (home / '.local').exists(),
              'new player: temporary files in {data}; nothing beside the game\'s folder or in the home')
        check(not (data / 'games').exists() and 'came over' not in err, 'new player: nothing to bring over, no games/ made')

        # 2. 1.0.9's folder beside the game's folder, empty {data}: both games' saves and settings come over
        lib, game, data, home = install(tmp / 'old', exe)
        old = lib / 'Country-Box-data'
        old_data(old)
        before = snapshot(old)
        rc, st, err = start(game, env_for(home, data))
        check(rc == 0 and st.get('home') == str(data), f'1.0.9 data: the library is {{data}} ({err.strip()[-120:] or "ok"})')
        check(all(slot(data, g).read_bytes() == SAVE[g] and (data / 'games' / g / 'mp4.ini').read_text() == INI[g]
                  for g in SAVE), '1.0.9 data: both games\' saves and settings are in {data}, byte for byte')
        check(err.count('your saves came over') == 2 and 'dkctf: profile, mp4.ini' in err and 'dkcrhd: profile, mp4.ini' in err,
              '1.0.9 data: one line per game says what came over')
        check(snapshot(old) == before, '1.0.9 data: the old folder is left exactly as it was')
        check(not (data / 'games' / 'dkctf' / 'country-box').exists() and not (data / 'library.ini').exists()
              and not (data / 'logs').exists() and not leftovers(data),
              '1.0.9 data: the build, library.ini and logs stay behind; no .adopting left')

        # 3. the next start does nothing: what changed in {data} stays, what changed in the old folder stays there
        slot(data, 'dkctf').write_bytes(b'played since')
        (old / 'games' / 'dkctf' / 'profile' / 'save' / 'slot1.bin').write_bytes(b'old, later')
        shutil.rmtree(data / 'games' / 'dkcrhd' / 'profile')   # a new game started in {data} since: its own profile
        (data / 'games' / 'dkcrhd' / 'profile').mkdir()
        (data / 'games' / 'dkcrhd' / 'profile' / 'mine').write_text('x')
        snap = snapshot(data)
        rc, st, err = start(game, env_for(home, data))
        snap_after = snapshot(data)
        snap_after.pop('tmp', None)
        snap.pop('tmp', None)
        check(rc == 0 and 'came over' not in err and slot(data, 'dkctf').read_bytes() == b'played since'
              and not (data / 'games' / 'dkctf' / 'profile' / 'save' / 'slot1.bin').exists()
              and {k: v for k, v in snap_after.items() if k.startswith('games')} == {k: v for k, v in snap.items() if k.startswith('games')},
              'second start: nothing is brought over again, {data}\'s own saves stay')

        # 4. {data} already has its own saves: never replaced; only what is missing comes over
        lib, game, data, home = install(tmp / 'partial', exe)
        old = lib / 'Country-Box-data'
        old_data(old)
        (data / 'games' / 'dkctf' / 'profile').mkdir(parents=True)
        (data / 'games' / 'dkctf' / 'profile' / 'own.bin').write_bytes(b'new in 1.0.11')
        (data / 'games' / 'dkctf' / 'mp4.ini').write_text('fullscreen = 0\n')   # RecompLauncher's own, before the first start
        before = snapshot(old)
        rc, st, err = start(game, env_for(home, data))
        check(rc == 0 and (data / 'games' / 'dkctf' / 'profile' / 'own.bin').read_bytes() == b'new in 1.0.11'
              and not slot(data, 'dkctf').exists() and (data / 'games' / 'dkctf' / 'mp4.ini').read_text() == 'fullscreen = 0\n',
              'own saves in {data}: that game\'s profile and settings are not replaced or mixed with the old ones')
        check(slot(data, 'dkcrhd').read_bytes() == SAVE['dkcrhd'] and (data / 'games' / 'dkcrhd' / 'mp4.ini').read_text() == INI['dkcrhd']
              and snapshot(old) == before, 'own saves in {data}: the other game still comes over; the old folder is untouched')

        # 5. 1.0.10 already copied everything (its marker is in {data}): the old folder is stale, nothing comes over
        lib, game, data, home = install(tmp / 'copied', exe)
        old = lib / 'Country-Box-data'
        old_data(old, tag=b' stale')
        shutil.copytree(old, data, ignore=shutil.ignore_patterns('cache'))
        (data / '.country-box-data-copied').write_text('copied from ... by 1.0.10\n')
        slot(data, 'dkctf').write_bytes(SAVE['dkctf'] + b' played in 1.0.10')
        shutil.rmtree(data / 'games' / 'dkcrhd' / 'profile')
        (data / 'games' / 'dkcrhd' / 'profile').mkdir()   # a profile with nothing in it counts as none
        rc, st, err = start(game, env_for(home, data))
        check(rc == 0 and slot(data, 'dkctf').read_bytes() == SAVE['dkctf'] + b' played in 1.0.10',
              '1.0.10 copied it: {data}\'s saves are kept as they are')
        check(slot(data, 'dkcrhd').read_bytes() == SAVE['dkcrhd'] + b' stale' and 'dkcrhd: profile' in err
              and 'dkctf' not in err, 'an empty profile folder in {data} is filled from the old one; nothing else is touched')

        # 6. no old folder: nothing to bring, nothing made
        lib, game, data, home = install(tmp / 'no-old', exe)
        (data / 'games' / 'dkctf' / 'profile').mkdir(parents=True)
        (data / 'games' / 'dkctf' / 'profile' / 'own.bin').write_bytes(b'own')
        rc, st, err = start(game, env_for(home, data))
        check(rc == 0 and 'came over' not in err and 'failed' not in err and not (lib / 'Country-Box-data').exists()
              and (data / 'games' / 'dkctf' / 'profile' / 'own.bin').read_bytes() == b'own' and not (data / 'games' / 'dkcrhd').exists(),
              'no old folder: nothing happens')

        # 7. a copy cut short earlier (its temporary name is left) and a copy that fails: {data} never gets half a profile
        lib, game, data, home = install(tmp / 'failing', exe)
        old = lib / 'Country-Box-data'
        old_data(old)
        g = data / 'games' / 'dkctf'
        (g / 'profile.adopting' / 'save').mkdir(parents=True)
        (g / 'profile.adopting' / 'save' / 'half').write_text('half')
        g.chmod(0o555)
        before = snapshot(old)
        rc, st, err = start(game, env_for(home, data))
        g.chmod(0o755)
        check(rc == 0 and st.get('home') == str(data) and 'bringing them over failed' in err and 'dkctf' in err
              and not (g / 'profile').exists() and not (g / 'mp4.ini').exists() and snapshot(old) == before,
              f'a failing copy: the start goes on and says so, {{data}} has no half profile, the old folder is untouched ({err.strip()[-110:]})')
        check(slot(data, 'dkcrhd').read_bytes() == SAVE['dkcrhd'], 'a failing copy: the other game still came over')
        rc, st, err = start(game, env_for(home, data))
        check(rc == 0 and slot(data, 'dkctf').read_bytes() == SAVE['dkctf'] and (g / 'mp4.ini').read_text() == INI['dkctf']
              and not leftovers(data) and not (g / 'profile.adopting').exists() and 'failed' not in err,
              'the next start: the leftover is cleaned and the saves come over')

        # 8. a library still to be moved from the old default place (~/.local/share/country-box): {data} is not the
        #    library yet, so no games/ is made there (it would hide that move); once moved, the old folder fills the gaps
        lib, game, data, home = install(tmp / 'legacy', exe)
        old = lib / 'Country-Box-data'
        old_data(old, games=('dkcrhd',))
        legacy = home / '.local' / 'share' / 'country-box'
        old_data(legacy, games=('dkctf',), tag=b' legacy')
        rc, st, err = start(game, env_for(home, data))
        check(rc == 0 and st.get('home') == str(legacy) and not (data / 'games').exists() and 'came over' not in err,
              'a library still to be moved: nothing is brought over yet, {data} gets no games/')
        rc, st, err = start(game, env_for(home, data), '--status', '--library-choice', 'here')
        check(rc == 0 and st.get('home') == str(data) and slot(data, 'dkctf').read_bytes() == SAVE['dkctf'] + b' legacy'
              and slot(data, 'dkcrhd').read_bytes() == SAVE['dkcrhd'] and 'dkcrhd: profile' in err and 'dkctf: profile' not in err,
              f'the library moved into {{data}}: its saves win, the old folder fills in the other game ({err.strip()[-100:]})')

        # 9. not under RecompLauncher: the folder beside the game IS the data folder; nothing is adopted anywhere
        lib, game, data, home = install(tmp / 'portable', exe)
        old = lib / 'Country-Box-data'
        old_data(old)
        before = snapshot(old)
        rc, st, err = start(game, env_for(home))
        snap = snapshot(old)
        snap.pop('tmp', None)
        before.pop('tmp', None)
        check(rc == 0 and st.get('home') == str(old) and not data.exists() and 'came over' not in err
              and {k: v for k, v in snap.items() if k.startswith('games')} == {k: v for k, v in before.items() if k.startswith('games')},
              'without RecompLauncher: Country-Box-data stays the data folder, no recompdata, nothing brought over')

        # 10. Move library: RecompLauncher keeps the library in {data} (its own Move moves the whole game)
        lib, game, data, home = install(tmp / 'move', exe)
        rc, out, err = start(game, env_for(home, data), '--move-library', str(tmp / 'elsewhere'))
        check(rc == 1 and 'RecompLauncher' in err and not (tmp / 'elsewhere').exists(),
              'Move library under RecompLauncher: refused, nothing moved')
    finally:
        for p in tmp.rglob('*'):
            if p.is_dir() and not p.is_symlink():
                p.chmod(0o755)
        shutil.rmtree(tmp, ignore_errors=True)
    print('recomplauncher test:', 'passed' if not failures else f'{failures} failed')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
