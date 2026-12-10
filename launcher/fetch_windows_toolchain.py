#!/usr/bin/env python3
# Country-Box: downloads what the Windows release is built from and carries, each pinned by SHA-256 (a changed or
# swapped file stops the build): llvm-mingw (the compiler the game is built with on the player's PC), SDL 3's
# mingw development package, and ninja. Nothing here is committed to the repository.
#
#   python launcher/fetch_windows_toolchain.py [--out DIR]     ->  DIR/llvm-mingw, DIR/SDL3, DIR/ninja/ninja.exe
#
# To move to a newer version: change the URL and the hash here, nothing else (docs/RELEASING.md).
import argparse
import hashlib
import shutil
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PINS = {
    'llvm-mingw': (
        'https://github.com/mstorsjo/llvm-mingw/releases/download/20261020/llvm-mingw-20261020-ucrt-x86_64.zip',
        'fd5462b7f5d93b2ff981fcd3f9c7e427e47f3203c64ea91c27bcc444eebd74cd'),
    'SDL3': (
        'https://github.com/libsdl-org/SDL/releases/download/release-3.4.18/SDL3-devel-3.4.18-mingw.tar.gz',
        '049b9dd711e3fb3f8d84feb998dfec54a75e17cf539c4a80ff4d058d839771cf'),
    'ninja': (
        'https://github.com/ninja-build/ninja/releases/download/v1.13.2/ninja-win.zip',
        '07fc8261b42b20e71d1720b39068c2e14ffcee6396b76fb7a795fb460b78dc65'),
}

def download(url: str, dest: Path, sha256: str) -> None:
    h = hashlib.sha256()
    with urllib.request.urlopen(url) as r, open(dest, 'wb') as f:
        while chunk := r.read(1 << 20):
            h.update(chunk)
            f.write(chunk)
    if h.hexdigest() != sha256:
        dest.unlink()
        sys.exit(f'{url}\n  sha256 {h.hexdigest()}\n  expected {sha256}')


def extract(archive: Path, into: Path) -> Path:
    """Extracts into `into` and returns the single top-level folder the archive holds (or `into`)."""
    if into.exists():
        shutil.rmtree(into)
    into.mkdir(parents=True)
    if archive.suffix == '.zip':
        with zipfile.ZipFile(archive) as z:
            z.extractall(into)
    else:
        with tarfile.open(archive) as t:
            t.extractall(into, filter='data')
    tops = list(into.iterdir())
    return tops[0] if len(tops) == 1 and tops[0].is_dir() else into


def main() -> None:
    ap = argparse.ArgumentParser(description='Download the pinned llvm-mingw, SDL 3 and ninja the Windows release is made from.')
    ap.add_argument('--out', type=Path, default=ROOT / 'build' / 'windows-toolchain')
    a = ap.parse_args()
    out = a.out.resolve()
    dl = out / 'downloads'
    dl.mkdir(parents=True, exist_ok=True)
    for name, (url, sha) in PINS.items():
        archive = dl / url.rsplit('/', 1)[1]
        if not archive.is_file() or hashlib.sha256(archive.read_bytes()).hexdigest() != sha:
            print(f'downloading {archive.name}')
            download(url, archive, sha)
        top = extract(archive, out / ('_' + name))
        final = out / name
        if final.exists():
            shutil.rmtree(final)
        if name == 'ninja':
            final.mkdir()
            shutil.copy2(top / 'ninja.exe', final / 'ninja.exe')
        else:
            shutil.move(str(top), str(final))
        shutil.rmtree(out / ('_' + name), ignore_errors=True)
        print(f'{name}: {final}')


if __name__ == '__main__':
    main()
