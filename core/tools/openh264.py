#!/usr/bin/env python3
# Country-Box (Windows): gets Cisco's OpenH264 binary onto the player's PC during Prepare. No release carries it:
# Cisco's patent licence asks for a separate download to the end user's device (openh264-BINARY_LICENSE.txt).
#
#   python openh264.py DIR     ->  DIR/openh264.dll (checked by SHA-256) and DIR/BINARY_LICENSE.txt
#
# A good DIR/openh264.dll is kept. A file the player downloaded by hand into DIR is used instead of the network.
import bz2
import hashlib
import os
import shutil
import sys
import urllib.request
from pathlib import Path

NAME = 'openh264-2.6.0-win64.dll'
URLS = [f'{scheme}://ciscobinary.openh264.org/{NAME}.bz2' for scheme in ('https', 'http')]  # the hash covers both
SHA256 = '2076cb5675ec6c1a4c70e7a2a322552f547b6eeed649d6dfcd9e02a543b24691'   # of the decompressed DLL


def good(data: bytes) -> bool:
    return hashlib.sha256(data).hexdigest() == SHA256


def unpack(data: bytes) -> bytes:
    return bz2.decompress(data) if data[:3] == b'BZh' else data


def find(folder: Path):
    """The DLL's bytes from the folder or from Cisco, and where they came from."""
    for name in ('openh264.dll', NAME, NAME + '.bz2'):
        p = folder / name
        if p.is_file():
            try:
                data = unpack(p.read_bytes())
            except (OSError, ValueError):
                data = b''
            if good(data):
                return data, p.name
            print(f'openh264: {p.name} is damaged or is not {NAME}; ignored', flush=True)
    error = ''
    for url in URLS:
        print(f'downloading {url} (OpenH264 Video Codec provided by Cisco Systems, Inc.)', flush=True)
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                data = unpack(r.read())
            if good(data):
                return data, url
            error = 'the downloaded file failed the SHA-256 check'
        except Exception as e:   # no network, DNS, TLS, HTTP or a truncated file: all end the same way
            error = str(e)
    sys.exit(f'openh264: {error}')


def main() -> None:
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path(__file__).with_name('openh264-BINARY_LICENSE.txt'), folder / 'BINARY_LICENSE.txt')
    data, source = find(folder)
    if source != 'openh264.dll':
        tmp = folder / 'openh264.dll.tmp'
        tmp.write_bytes(data)
        os.replace(tmp, folder / 'openh264.dll')
    print(f'openh264: ready (from {source})', flush=True)


if __name__ == '__main__':
    main()
