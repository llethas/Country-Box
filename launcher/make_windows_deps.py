#!/usr/bin/env python3
# Country-Box: puts together toolchain/deps-mingw, the headers and libraries the game is compiled and linked against on
# the player's PC (core/tools/build_linux.py reads include/, lib/ and bin/ of it):
#
#   include/  SDL3, opus, vpx, wels (OpenH264), vulkan, zlib   (+ licenses/)
#   lib/      libSDL3.dll.a, libvulkan-1.dll.a (import libraries), libopus.a, libvpx.a, libz.a (static)
#   bin/      SDL3.dll, ninja.exe (never openh264.dll: Prepare downloads it, core/tools/openh264.py)
#
# SDL 3 is the upstream mingw package (it needs nothing but Windows' own DLLs); the rest are the MSYS2 UCRT64
# packages. Static libraries mean no further DLLs to carry.
#
#   python launcher/make_windows_deps.py --sdl DIR --msys2 DIR --ninja FILE --out DIR
import argparse
import shutil
import sys
from pathlib import Path


def need(p: Path) -> Path:
    if not p.exists():
        sys.exit(f'make_windows_deps: {p} is missing')
    return p


def main() -> None:
    ap = argparse.ArgumentParser(description='Assemble toolchain/deps-mingw.')
    ap.add_argument('--sdl', type=Path, required=True, help='the extracted SDL3-devel-*-mingw package (or its x86_64-w64-mingw32 folder)')
    ap.add_argument('--msys2', type=Path, required=True, help='the MSYS2 UCRT64 prefix (…/msys64/ucrt64)')
    ap.add_argument('--ninja', type=Path, required=True, help='ninja.exe')
    ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args()

    sdl = a.sdl.resolve()
    if (sdl / 'x86_64-w64-mingw32').is_dir():
        sdl = sdl / 'x86_64-w64-mingw32'
    ms = need(a.msys2.resolve())
    out = a.out.resolve()
    if out.exists():
        shutil.rmtree(out)
    for d in ('include', 'lib', 'bin', 'licenses'):
        (out / d).mkdir(parents=True)

    def put_dir(src: Path, dst: Path) -> None:
        shutil.copytree(need(src), dst, dirs_exist_ok=True)

    def put(src: Path, dst: Path) -> None:
        shutil.copy2(need(src), dst)

    put_dir(sdl / 'include' / 'SDL3', out / 'include' / 'SDL3')
    put(sdl / 'lib' / 'libSDL3.dll.a', out / 'lib')
    put(sdl / 'bin' / 'SDL3.dll', out / 'bin')
    lic = next((p for p in (sdl.parent / 'LICENSE.txt', sdl / 'LICENSE.txt') if p.is_file()), None)
    if lic:
        shutil.copy2(lic, out / 'licenses' / 'SDL3-LICENSE.txt')

    for d in ('opus', 'vpx', 'wels', 'vulkan'):
        put_dir(ms / 'include' / d, out / 'include' / d)
    if (ms / 'include' / 'vk_video').is_dir():
        put_dir(ms / 'include' / 'vk_video', out / 'include' / 'vk_video')
    put(ms / 'include' / 'zlib.h', out / 'include')
    put(ms / 'include' / 'zconf.h', out / 'include')

    put(ms / 'lib' / 'libvpx.a', out / 'lib')
    put(ms / 'lib' / 'libz.a', out / 'lib')
    vk = next((ms / 'lib' / n for n in ('libvulkan-1.dll.a', 'libvulkan.dll.a') if (ms / 'lib' / n).is_file()), None)
    if vk is None:
        sys.exit(f'make_windows_deps: no Vulkan import library (libvulkan-1.dll.a) in {ms / "lib"}')
    shutil.copy2(vk, out / 'lib' / 'libvulkan-1.dll.a')
    if (ms / 'lib' / 'libopus.a').is_file():            # static: nothing more to carry
        put(ms / 'lib' / 'libopus.a', out / 'lib')
    else:                                                # the DLL route, with the DLL
        put(ms / 'lib' / 'libopus.dll.a', out / 'lib')
        put(ms / 'bin' / 'libopus-0.dll', out / 'bin')
    put(a.ninja.resolve(), out / 'bin' / 'ninja.exe')

    # the licences MSYS2 keeps per package
    for pkg in ('opus', 'libvpx', 'zlib', 'openh264', 'vulkan-headers', 'vulkan-loader'):
        src = ms / 'share' / 'licenses' / pkg
        if src.is_dir():
            shutil.copytree(src, out / 'licenses' / pkg, dirs_exist_ok=True)
    print(f'deps-mingw: {out}')
    for p in sorted(out.rglob('*')):
        if p.is_file() and p.parent.name in ('lib', 'bin'):
            print(f'  {p.relative_to(out)}  {p.stat().st_size:,}')


if __name__ == '__main__':
    main()
