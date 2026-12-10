#!/usr/bin/env python3
# Country-Box: checks the Windows package (the extracted Country-Box folder) before it is published, so a release that
# would not start, or could not build a game, never reaches the Releases page.
#
#   python launcher/check_windows_package.py DIR            on Windows: all of it, running the tools
#   python launcher/check_windows_package.py DIR --no-run   anywhere: layout, DLL imports, compile and link
#                                                           (--clang / --clangxx: other compilers than the package's)
#
# 1. Everything the launcher and the build look for is there.
# 2. Every DLL each program of the package imports is next to it or one that Windows has. (A package built with
#    MSYS2's GCC run-time asked for libstdc++-6.dll and libwinpthread-1.dll and did not start.)
# 3. The tools run: clang, clang++, ld.lld, ninja, and Python importing capstone, numpy and unicorn.
# 4. A small program is compiled and linked with the game's own link line (core/tools/build_linux.py) against
#    deps-mingw: SDL 3, opus, libvpx, zlib, the Vulkan import library, static libc++. The one without Vulkan is run.
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import winpkg  # noqa: E402

failures = []


def ok(msg):
    print(f'  ok    {msg}')


def bad(msg):
    failures.append(msg)
    print(f'  FAIL  {msg}')


def section(title):
    print(f'\n{title}')


def need(path: Path, what=None):
    if path.exists():
        ok(what or str(path.name))
    else:
        bad(f'missing: {path}')
    return path.exists()


def check_layout(pkg: Path):
    section('layout')
    tools = pkg / 'toolchain' / 'llvm' / 'bin'
    deps = pkg / 'prep' / 'toolchain' / 'deps-mingw'
    for p in (pkg / 'country-box-launcher.exe', pkg / 'SDL3.dll', pkg / 'README.txt',
              pkg / 'prep' / 'requirements.txt', pkg / 'prep' / 'core' / 'tools' / 'build_linux.py',
              pkg / 'prep' / 'build' / 'xlate' / 'mp4_xlate.exe', pkg / 'prep' / 'build' / 'xlate' / 'mp4_xlate.id',
              tools / 'clang.exe', tools / 'clang++.exe', tools / 'ld.lld.exe',
              pkg / 'toolchain' / 'llvm' / 'include' / '_mingw.h',
              pkg / 'toolchain' / 'python' / 'python.exe',
              deps / 'bin' / 'ninja.exe', deps / 'bin' / 'SDL3.dll',
              deps / 'include' / 'SDL3' / 'SDL.h', deps / 'include' / 'opus' / 'opus.h',
              deps / 'include' / 'vpx' / 'vpx_decoder.h', deps / 'include' / 'vpx' / 'vp8dx.h',
              deps / 'include' / 'wels' / 'codec_api.h', deps / 'include' / 'vulkan' / 'vulkan.h',
              deps / 'include' / 'zlib.h', deps / 'lib' / 'libSDL3.dll.a', deps / 'lib' / 'libvulkan-1.dll.a',
              deps / 'lib' / 'libvpx.a', deps / 'lib' / 'libz.a'):
        need(p, str(p.relative_to(pkg)).replace('\\', '/'))
    if not ((deps / 'lib' / 'libopus.a').is_file() or (deps / 'lib' / 'libopus.dll.a').is_file()):
        bad('missing: prep/toolchain/deps-mingw/lib/libopus.a (or libopus.dll.a)')
    else:
        ok('libopus')
    for cfg in ('x86_64-w64-windows-gnu.cfg', 'mingw32-common.cfg'):
        need(tools / cfg, f"clang's defaults ({cfg}: libc++, compiler-rt, lld)")
    if list(pkg.rglob('*openh264*.dll*')):
        bad("an OpenH264 binary is in the package (Cisco's licence: the player's PC downloads it)")
    else:
        ok('no OpenH264 binary in the package')
    for p in (pkg / 'OpenH264-LICENSE.txt', pkg / 'prep' / 'core' / 'tools' / 'openh264.py',
              pkg / 'prep' / 'core' / 'tools' / 'openh264-BINARY_LICENSE.txt'):
        need(p, str(p.relative_to(pkg)).replace('\\', '/'))
    real = list(tools.glob('clang-[0-9]*.exe'))
    if real:
        ok(f'the compiler the clang.exe wrapper starts ({real[0].name})')
    else:
        bad(f'missing: {tools}/clang-<version>.exe (clang.exe is only a wrapper that starts it)')
    if not list((pkg / 'toolchain' / 'llvm' / 'lib' / 'clang').glob('*/lib/windows/libclang_rt.builtins-x86_64.a')):
        bad("missing: clang's runtime library (toolchain/llvm/lib/clang/<version>/lib/windows/libclang_rt.builtins-x86_64.a)")
    else:
        ok("clang's runtime library")


def check_imports(pkg: Path):
    section('DLL imports (every program, against what is next to it and what Windows has)')
    dirs = [pkg, pkg / 'toolchain' / 'llvm' / 'bin', pkg / 'prep' / 'toolchain' / 'deps-mingw' / 'bin',
            pkg / 'toolchain' / 'python']
    programs = []
    for d in dirs:
        if d.is_dir():
            programs += [p for p in sorted(d.iterdir()) if p.suffix.lower() in ('.exe', '.dll')]
    problems = 0
    for p in programs:
        have = {q.name.lower() for q in p.parent.iterdir()}
        for dll in winpkg.pe_imports(p):
            if dll.lower() in have or winpkg.is_system_dll(dll):
                continue
            problems += 1
            bad(f'{p.relative_to(pkg)} needs {dll}, which is neither next to it nor a Windows DLL')
    if not problems:
        ok(f'{len(programs)} programs, every import found')
    launcher = pkg / 'country-box-launcher.exe'
    if launcher.is_file():
        runtimes = {'libc++.dll', 'libunwind.dll', 'libstdc++-6.dll', 'libgcc_s_seh-1.dll', 'libwinpthread-1.dll'}
        loose = sorted(d for d in winpkg.pe_imports(launcher) if d.lower() in runtimes)
        if loose:
            bad(f'the launcher is not linked statically: it imports {", ".join(loose)}')
        else:
            ok('the launcher carries its C++ runtime (static)')


SMOKE_C = r'''
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <zlib.h>
#include <opus/opus.h>
#include <vpx/vpx_decoder.h>
#include <vpx/vp8dx.h>
#include <wels/codec_api.h>
#include <SDL3/SDL.h>
#define VK_USE_PLATFORM_WIN32_KHR
#include <vulkan/vulkan.h>
#include <vulkan/vulkan_win32.h>
int cxx_smoke(void);
int main(void) {
    printf("zlib %s\n", zlibVersion());
    printf("opus %s\n", opus_get_version_string());
    printf("vpx %s\n", vpx_codec_version_str());
    printf("sdl %d\n", (int)SDL_GetVersion());
#ifdef WITH_VULKAN
    printf("vulkan %p\n", (void *)vkGetInstanceProcAddr(NULL, "vkCreateInstance"));
#endif
    return cxx_smoke();
}
'''
SMOKE_CXX = r'''
#include <cstdio>
#include <mutex>
#include <string>
#include <thread>
#include <vector>
extern "C" int cxx_smoke(void) {
    std::vector<std::string> v{"libc++", "threads"};
    std::mutex m;
    int n = 0;
    std::thread t([&] { std::lock_guard<std::mutex> g(m); n = (int)v.size(); });
    t.join();
    std::printf("c++ %d\n", n);
    return n == 2 ? 0 : 1;
}
'''

# core/tools/build_linux.py, Windows: the libraries of the game's link line (win_libs), less what only the game needs
LINK_LIBS = ['-Wl,--stack,16777216', '-lsynchronization', '-lpsapi', '-lbcrypt', '-luser32', '-lgdi32', '-ldwmapi',
             '-lwinmm', '-lSDL3', '-lopus', '-l:libvpx.a', '-l:libz.a',
             '-l:libc++.a', '-l:libc++abi.a', '-l:libunwind.a', '-l:libwinpthread.a']


def run(cmd, env=None, cwd=None, timeout=300):
    r = subprocess.run([str(c) for c in cmd], env=env, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr).strip()


def check_tools(pkg: Path, env):
    section('tools (run)')
    tools = pkg / 'toolchain' / 'llvm' / 'bin'
    deps_bin = pkg / 'prep' / 'toolchain' / 'deps-mingw' / 'bin'
    py = pkg / 'toolchain' / 'python' / 'python.exe'
    for name, cmd in (('clang', [tools / 'clang.exe', '--version']), ('clang++', [tools / 'clang++.exe', '--version']),
                      ('ld.lld', [tools / 'ld.lld.exe', '--version']), ('ninja', [deps_bin / 'ninja.exe', '--version'])):
        rc, out = run(cmd, env)
        if rc == 0:
            ok(f'{name}: {out.splitlines()[0][:80]}')
        else:
            bad(f'{name} does not run (exit {rc}): {out[:300]}')
    pins = read_pins(pkg / 'prep' / 'requirements.txt')
    code = ('import importlib.metadata as m, capstone, unicorn, numpy; '
            f'print(*[n + "==" + m.version(n) for n in {sorted(pins)!r}])')
    rc, out = run([py, '-c', code], env)
    if rc != 0:
        bad(f"the package's Python cannot import capstone, unicorn and numpy (exit {rc}): {out[-400:]}")
        return
    wrong = compare_pins(pins, out.splitlines()[-1])
    if wrong:
        bad('the package\'s Python has other versions than prep/requirements.txt pins: ' + ', '.join(wrong))
    else:
        ok('python imports capstone, unicorn and numpy, at the pinned versions: ' + out.splitlines()[-1])


def read_pins(path: Path) -> dict:
    """{'capstone': '5.0.9', ...} from the `name==version` lines of a requirements file."""
    pins = {}
    for line in path.read_text().splitlines():
        line = line.split('#')[0].strip()
        if '==' in line:
            name, version = line.split('==', 1)
            pins[name.strip().lower()] = version.strip()
    return pins


def compare_pins(pins: dict, installed_line: str) -> list:
    """What differs between the pins and the `name==version` words a Python printed (empty: it matches)."""
    have = dict(w.split('==', 1) for w in installed_line.split() if '==' in w)
    return [f'{n} {have.get(n, "missing")} (pinned {v})' for n, v in sorted(pins.items()) if have.get(n.lower()) != v]


def smoke_build(pkg: Path, env, clang, clangxx, can_run: bool):
    section('smoke build (the game\'s libraries and link line)' + (' and run' if can_run else ''))
    deps = pkg / 'prep' / 'toolchain' / 'deps-mingw'
    work = Path(tempfile.mkdtemp(prefix='cb-smoke-'))
    try:
        (work / 'smoke.c').write_text(SMOKE_C)
        (work / 'smoke_cxx.cpp').write_text(SMOKE_CXX)
        inc = ['-I', deps / 'include', '-D_WIN32_WINNT=0x0A00', '-O1']
        for variant, define in (('plain', []), ('vulkan', ['-DWITH_VULKAN'])):
            objs = []
            for src, cc, std in (('smoke.c', clang, '-std=gnu17'), ('smoke_cxx.cpp', clangxx, '-std=c++20')):
                o = work / f'{variant}_{src}.o'
                rc, out = run([cc, std, *define, *inc, '-c', work / src, '-o', o], env)
                if rc != 0:
                    bad(f'{variant}: compiling {src} failed:\n{out[-1500:]}')
                    break
                objs.append(o)
            else:
                libs = ['-L' + str(deps / 'lib')] + (['-lvulkan-1'] if variant == 'vulkan' else []) + LINK_LIBS
                exe = work / f'smoke_{variant}.exe'
                rc, out = run([clangxx, '-fuse-ld=lld', *objs, *libs, '-o', exe], env)
                if rc != 0:
                    bad(f'{variant}: linking failed:\n{out[-1500:]}')
                    continue
                ok(f'{variant}: compiled and linked')
                imports = [d.lower() for d in winpkg.pe_imports(exe)]
                loose = sorted(d for d in imports if d in ('libc++.dll', 'libunwind.dll', 'libwinpthread-1.dll', 'libopus-0.dll')
                               and not (deps / 'bin' / d).is_file())
                if loose:
                    bad(f'{variant}: the program needs {", ".join(loose)}, which the package does not carry')
                if variant == 'vulkan':
                    if 'vulkan-1.dll' in imports:
                        ok('the Vulkan import library points at vulkan-1.dll (the loader the GPU driver provides)')
                    else:
                        bad(f'the Vulkan import library does not point at vulkan-1.dll: {[d for d in imports if "vulkan" in d]}')
                elif can_run:
                    shutil.copy2(deps / 'bin' / 'SDL3.dll', work / 'SDL3.dll')
                    rc, out = run([exe], env, cwd=work)
                    if rc == 0 and 'c++ 2' in out:
                        ok('ran: ' + ' | '.join(out.splitlines()))
                    else:
                        bad(f'the smoke program failed (exit {rc}): {out[-400:]}')
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description='Check a Windows package before it is published.')
    ap.add_argument('package', type=Path, help='the extracted Country-Box folder')
    ap.add_argument('--no-run', action='store_true', help="do not run the package's programs (not on Windows)")
    ap.add_argument('--clang', type=Path, default=None)
    ap.add_argument('--clangxx', type=Path, default=None)
    a = ap.parse_args()
    pkg = a.package.resolve()
    can_run = sys.platform == 'win32' and not a.no_run

    print(f'checking {pkg}')
    check_layout(pkg)
    check_imports(pkg)
    # the environment the launcher gives a build: the tools and the deps on PATH, nothing else of this machine's
    sysroot = os.environ.get('SystemRoot', r'C:\Windows')
    env = dict(os.environ)
    env['PATH'] = os.pathsep.join([str(pkg / 'toolchain' / 'llvm' / 'bin'),
                                   str(pkg / 'prep' / 'toolchain' / 'deps-mingw' / 'bin'),
                                   os.path.join(sysroot, 'System32'), sysroot])
    if a.clang or a.clangxx:       # another compiler than the package's (a Linux one, to check from anywhere): it needs its own PATH
        env['PATH'] += os.pathsep + os.environ['PATH']
    if can_run:
        check_tools(pkg, env)
    clang = a.clang or pkg / 'toolchain' / 'llvm' / 'bin' / 'clang.exe'
    clangxx = a.clangxx or pkg / 'toolchain' / 'llvm' / 'bin' / 'clang++.exe'
    if can_run or a.clang:
        smoke_build(pkg, env, clang, clangxx, can_run)
    else:
        print('\n(tools and smoke build skipped: not on Windows and no --clang given)')

    size = sum(p.stat().st_size for p in pkg.rglob('*') if p.is_file())
    print(f'\npackage: {size / 1e6:,.0f} MB unpacked')
    if failures:
        print(f'\n{len(failures)} problem(s):')
        for f in failures:
            print(f'  - {f.splitlines()[0]}')
        sys.exit(1)
    print('\nall checks passed')


if __name__ == '__main__':
    main()
