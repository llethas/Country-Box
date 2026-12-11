# Country-Box: helpers the Windows packaging scripts share (make_windows_zip.py, check_windows_package.py).
# Reads a PE file's imports directly, so neither needs objdump or any other tool.
import mmap
import os
import re
import struct
import sys
from pathlib import Path

# DLLs every Windows has (the list is only a fallback: on Windows itself, "is it in System32" decides).
_SYSTEM = {
    'kernel32', 'kernelbase', 'user32', 'gdi32', 'gdi32full', 'advapi32', 'shell32', 'shlwapi', 'ole32', 'oleaut32',
    'combase', 'ws2_32', 'ntdll', 'msvcrt', 'ucrtbase', 'bcrypt', 'bcryptprimitives', 'version', 'winmm', 'psapi',
    'dbghelp', 'imm32', 'setupapi', 'cfgmgr32', 'comdlg32', 'comctl32', 'crypt32', 'rpcrt4', 'secur32', 'userenv',
    'iphlpapi', 'dwmapi', 'uxtheme', 'shcore', 'hid', 'winspool', 'wininet', 'winhttp', 'netapi32', 'mpr', 'opengl32', 'd3d11',
    'dxgi', 'd3d9', 'dinput8', 'xinput1_4', 'mmdevapi', 'avrt', 'wldap32', 'normaliz', 'wtsapi32', 'powrprof',
    'synchronization', 'dxcore', 'msimg32', 'oleacc', 'ncrypt', 'cabinet', 'mscoree',
}
_SYSTEM_PREFIX = re.compile(r'^(api-ms-win-|ext-ms-win-)', re.I)


def is_system_dll(name: str) -> bool:
    n = name.lower()
    if _SYSTEM_PREFIX.match(n) or (n.endswith('.dll') and n[:-4] in _SYSTEM):
        return True
    if sys.platform == 'win32':
        return os.path.isfile(os.path.join(os.environ.get('SystemRoot', r'C:\Windows'), 'System32', name))
    return False


def pe_imports(path) -> list:
    """The DLL names a PE file imports (import table and delay-load table); [] for anything that is not a PE."""
    with open(path, 'rb') as f:
        if f.read(2) != b'MZ':
            return []
        f.seek(0)
        size = os.fstat(f.fileno()).st_size
        if size < 0x100:
            return []
        with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
            pe = struct.unpack_from('<I', m, 0x3C)[0]
            if m[pe:pe + 4] != b'PE\0\0':
                return []
            nsec, = struct.unpack_from('<H', m, pe + 6)
            optsize, = struct.unpack_from('<H', m, pe + 20)
            opt = pe + 24
            magic, = struct.unpack_from('<H', m, opt)
            if magic == 0x20B:       # PE32+
                count_at, dirs = opt + 108, opt + 112
            elif magic == 0x10B:     # PE32
                count_at, dirs = opt + 92, opt + 96
            else:
                return []
            ndirs, = struct.unpack_from('<I', m, count_at)
            sections = []
            sh = opt + optsize
            for i in range(nsec):
                _, vsize, va, rawsize, rawptr = struct.unpack_from('<8sIIII', m, sh + 40 * i)
                sections.append((va, max(vsize, rawsize), rawptr))

            def off(rva):
                for va, sz, raw in sections:
                    if va <= rva < va + sz:
                        return raw + rva - va
                return None

            names = []
            for idx, step, name_at in ((1, 20, 12), (13, 32, 4)):   # imports; delay-load imports
                if idx >= ndirs:
                    continue
                rva, _ = struct.unpack_from('<II', m, dirs + 8 * idx)
                o = off(rva) if rva else None
                while o is not None and o + step <= len(m):
                    entry = m[o:o + step]
                    if not any(entry):
                        break
                    name_rva, = struct.unpack_from('<I', entry, name_at)
                    no = off(name_rva)
                    if no is not None:
                        names.append(m[no:m.find(b'\0', no)].decode('ascii', 'replace'))
                    o += step
            return names


def dll_closure(bindir, roots) -> list:
    """The files of bindir that `roots` need, directly or through each other (DLLs that are not in bindir are the
    system's and are not followed). Roots included."""
    have = {p.name.lower(): p for p in Path(bindir).iterdir() if p.is_file()}
    seen, todo = {}, [r.lower() for r in roots]
    while todo:
        n = todo.pop()
        if n in seen or n not in have:
            continue
        seen[n] = have[n]
        todo += [d.lower() for d in pe_imports(have[n])]
    return sorted(seen.values())
