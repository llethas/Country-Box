#!/usr/bin/env python3
# Country-Box: packages the Windows release zip, equivalent to make_appimage.sh / make_tarball.sh on Linux.
#
#   Country-Box/country-box-launcher.exe  the launcher window
#   Country-Box/country-box.exe           copy for CLI / shortcut usage
#   Country-Box/SDL3.dll                  SDL 3 runtime
#   Country-Box/prep/                     the Prepare payload (lifter, C sources, build tools, manifests)
#   Country-Box/toolchain/llvm/           llvm-mingw: clang, clang++, ld.lld, headers, libc++ (x86_64 only). Next to the
#                                         launcher, where it looks for it, and not in prep/, which Prepare copies
#   Country-Box/toolchain/python/         CPython with capstone, numpy and unicorn (what the lifter imports)
#   Country-Box/prep/toolchain/deps-mingw SDL 3, Vulkan, opus, libvpx, zlib headers and libraries, ninja.exe: the place
#                                         the build scripts look for them (small, so copying it with prep/ costs nothing)
#
# Everything Country-Box writes goes into Country-Box-data next to the Country-Box folder.
#
#   python launcher/make_windows_zip.py [OUT_DIR] [--xlate DIR] [--llvm-mingw DIR] [--deps DIR] [--bundle-python]
#
# Without --llvm-mingw / --deps / --bundle-python the zip has no toolchain and the player installs their own.
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import winpkg  # noqa: E402


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def find_file(names, dirs):
    for d in dirs:
        if not d:
            continue
        p = Path(d)
        for name in names:
            cand = p / name
            if cand.is_file():
                return cand
    return None


def copy_sysroot(src: Path, dst: Path) -> None:
    """Everything of an llvm-mingw tree except its programs: the headers (with libc++'s), the x86_64 libraries
    (CRT, import libraries, static libc++, libunwind, winpthreads), and clang's own headers and runtime library."""
    shutil.copytree(src / 'include', dst / 'include')
    shutil.copytree(src / 'x86_64-w64-mingw32' / 'lib', dst / 'x86_64-w64-mingw32' / 'lib')
    for res in sorted((src / 'lib' / 'clang').iterdir()):
        shutil.copytree(res / 'include', dst / 'lib' / 'clang' / res.name / 'include')
        rt = dst / 'lib' / 'clang' / res.name / 'lib' / 'windows'
        rt.mkdir(parents=True)
        for f in (res / 'lib' / 'windows').glob('*x86_64*'):
            shutil.copy2(f, rt / f.name)
    for lic in src.glob('LICENSE*'):
        shutil.copy2(lic, dst / lic.name)


def copy_llvm_mingw(src: Path, dst: Path) -> None:
    """The part of an llvm-mingw tree that compiles and links x86_64 C and C++ for Windows (about a third of it):
    clang, clang++ and ld.lld with the DLLs they load, and the sysroot."""
    bindir = src / 'bin'
    # clang.exe and clang++.exe are small wrappers that add -target x86_64-w64-mingw32 and start clang-<version>.exe,
    # the compiler itself. Starting a program is not an import, so it is named here, not found by dll_closure.
    real = [p.name for p in sorted(bindir.glob('clang-[0-9]*.exe'))]
    tools = ['clang.exe', 'clang++.exe', 'ld.lld.exe'] + real
    keep = winpkg.dll_closure(bindir, tools)
    if not real or not {p.name.lower() for p in keep} >= {t.lower() for t in tools}:
        sys.exit(f'{bindir}: no clang.exe, clang++.exe, clang-<version>.exe and ld.lld.exe (is this an llvm-mingw tree?)')
    (dst / 'bin').mkdir(parents=True)
    for f in keep:
        shutil.copy2(f, dst / 'bin' / f.name)
    # The <target>.cfg files next to the compiler hold its defaults (libc++, compiler-rt, libunwind, lld). They are
    # read by name, not imported, so without them clang++ falls back to libstdc++ and finds no <cstdio>.
    cfgs = list(bindir.glob('*.cfg'))
    if not cfgs:
        sys.exit(f'{bindir}: no *.cfg files (clang\'s defaults: libc++, lld; is this an llvm-mingw tree?)')
    for f in cfgs:
        shutil.copy2(f, dst / 'bin' / f.name)
    copy_sysroot(src, dst)


def bundle_python(dst: Path, requirements: Path, src: Path) -> None:
    """A CPython that runs the lifter: the interpreter and its standard library from `src` (an installed Python, as
    actions/setup-python leaves it), without what a player never runs (tests, IDLE, Tk), plus the pinned packages."""
    exe = src / 'python.exe'
    if not exe.is_file():
        sys.exit(f'{src}: no python.exe (an installed Python is needed to bundle one)')
    dst.mkdir(parents=True)
    for pattern in ('python.exe', 'python3*.dll', 'vcruntime*.dll', 'msvcp*.dll', 'LICENSE*'):
        for f in src.glob(pattern):
            shutil.copy2(f, dst / f.name)
    shutil.copytree(src / 'DLLs', dst / 'DLLs', ignore=shutil.ignore_patterns(
        '_tkinter*', 'tcl*', 'tk*', '_test*', '_ctypes_test*', 'xxlimited*', '*.lib'))
    shutil.copytree(src / 'Lib', dst / 'Lib', ignore=shutil.ignore_patterns(
        '__pycache__', 'test', 'tests', 'idlelib', 'tkinter', 'turtledemo', 'ensurepip', 'lib2to3', 'site-packages'))
    site = dst / 'Lib' / 'site-packages'
    site.mkdir()
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--disable-pip-version-check', '--no-compile',
                    '--only-binary=:all:', '--target', str(site), '-r', str(requirements)], check=True)


def main():
    ap = argparse.ArgumentParser(description='Package Country-Box for Windows (zip).')
    ap.add_argument('out', nargs='?', type=Path, default=ROOT / 'build')
    ap.add_argument('--xlate', type=Path, default=None)
    ap.add_argument('--llvm-mingw', type=Path, default=None, help='an extracted llvm-mingw tree (see fetch_windows_toolchain.py)')
    ap.add_argument('--deps', type=Path, default=None, help='the folder make_windows_deps.py made')
    ap.add_argument('--bundle-python', action='store_true', help='carry the Python running this script (with the lifter packages)')
    ap.add_argument('--python', type=Path, default=None, help='carry this installed Python instead')
    a = ap.parse_args()

    out_dir = a.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    version = (ROOT / 'VERSION').read_text().strip() if (ROOT / 'VERSION').is_file() else '1.0.8'
    stage = out_dir / 'windows-stage' / 'Country-Box'
    if stage.parent.exists():
        shutil.rmtree(stage.parent)
    stage.mkdir(parents=True, exist_ok=True)

    # 1. Launcher binary
    launcher_exe = find_file(['country-box-launcher.exe', 'country-box.exe'],
                             [out_dir / 'launcher', ROOT / 'build' / 'launcher', ROOT / 'bin'])
    if not launcher_exe:
        print('Building country-box-launcher.exe...')
        subprocess.run([sys.executable, str(ROOT / 'launcher' / 'build.py'), '--out', str(out_dir / 'launcher')],
                       check=True)
        launcher_exe = out_dir / 'launcher' / 'country-box-launcher.exe'

    shutil.copy2(launcher_exe, stage / 'country-box-launcher.exe')
    shutil.copy2(launcher_exe, stage / 'country-box.exe')

    # 2. Dependency DLL: SDL3.dll. OpenH264 is never bundled: Prepare downloads it.
    search_dirs = [
        a.deps.resolve() / 'bin' if a.deps else None,
        ROOT / 'build' / 'launcher',
        ROOT / 'toolchain' / 'deps-mingw' / 'bin',
        Path(os.environ.get('MINGW_PREFIX', '')) / 'bin' if os.environ.get('MINGW_PREFIX') else None,
        out_dir / 'launcher',
    ]

    sdl3 = find_file(['SDL3.dll'], search_dirs)
    if sdl3:
        shutil.copy2(sdl3, stage / 'SDL3.dll')
    else:
        print('warning: SDL3.dll not found in search paths', file=sys.stderr)

    # 3. Assemble prep/ payload
    prep_dir = stage / 'prep'
    prep_cmd = [sys.executable, str(ROOT / 'launcher' / 'make_prep_payload.py'), str(prep_dir)]
    if a.xlate:
        prep_cmd.extend(['--xlate', str(a.xlate.resolve())])
    subprocess.run(prep_cmd, check=True)

    # 3b. The toolchain that builds the game on the player's PC (prep/toolchain, where the launcher looks for it)
    toolchain = stage / 'toolchain'
    if a.llvm_mingw:
        print('Adding llvm-mingw...')
        copy_llvm_mingw(a.llvm_mingw.resolve(), toolchain / 'llvm')
    if a.bundle_python or a.python:
        print('Adding Python...')
        bundle_python(toolchain / 'python', prep_dir / 'requirements.txt',
                      a.python.resolve() if a.python else Path(sys.base_prefix))
    if a.deps:
        print('Adding deps-mingw...')
        shutil.copytree(a.deps.resolve(), prep_dir / 'toolchain' / 'deps-mingw')
    has_tools = (toolchain / 'llvm' / 'bin' / 'clang.exe').is_file()
    shutil.copy2(ROOT / 'core' / 'tools' / 'openh264-BINARY_LICENSE.txt', stage / 'OpenH264-LICENSE.txt')

    # 4. Metadata and README
    if (ROOT / 'recomplauncher.json').is_file():
        shutil.copy2(ROOT / 'recomplauncher.json', stage / 'recomplauncher.json')

    tools_text = (
        "Nothing to install: the compiler, the libraries and the Python that build the games on your PC are in\n"
        "the toolchain folder next to the launcher. Choose a game in the launcher and press Prepare.\n\n"
        if has_tools else
        "This package has no compiler: install clang, lld, ninja and Python with capstone, unicorn and numpy,\n"
        "or put them in the toolchain folder next to the launcher.\n\n")
    h264_text = (
        "OpenH264 Video Codec provided by Cisco Systems, Inc. It is not in this package: Prepare downloads it\n"
        "from ciscobinary.openh264.org. Turn it off or on in the About tab. Licence: OpenH264-LICENSE.txt.\n")
    readme_text = f"""Country-Box for Windows (version {version}).

Run:   country-box-launcher.exe  (the launcher window)
       country-box.exe --help    (command line options)

{tools_text}Everything Country-Box writes (your library, builds, saves, settings, logs) goes into the folder
Country-Box-data inside this folder, next to country-box-launcher.exe.
To update, extract the new version over this folder; Country-Box-data is not touched.

{h264_text}"""
    (stage / 'README.txt').write_text(readme_text, encoding='utf-8')

    # 5. Create zip archive
    zip_name = f'Country-Box-{version}-windows-x86_64.zip'
    zip_path = out_dir / zip_name
    print(f'Compressing {zip_path.name}...')
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for p in stage.parent.rglob('*'):
            if p.is_file():
                zf.write(p, p.relative_to(stage.parent))

    # Generic unversioned name matching linux tarball convention
    generic_zip = out_dir / 'Country-Box-windows-x86_64.zip'
    shutil.copy2(zip_path, generic_zip)

    # Checksums
    for z in (zip_path, generic_zip):
        csum = sha256_file(z)
        (out_dir / f'{z.name}.sha256').write_text(f'{csum}  {z.name}\n')

    shutil.rmtree(stage.parent, ignore_errors=True)
    print(f'Built {zip_path} ({zip_path.stat().st_size / 1e6:.1f} MB)')
    print(f'Built {generic_zip} ({generic_zip.stat().st_size / 1e6:.1f} MB)')


if __name__ == '__main__':
    main()
