#!/usr/bin/env python3
"""archive.py REAL OURS: grep in en_US.UTF-8 while /usr/lib/locale/locale-archive is cut off or has wrong numbers in its tables. As
root, in a container or chroot of its own that has this locale: it changes the archive, and puts it back at the end."""
import collections, os, struct, subprocess, sys

A = '/usr/lib/locale/locale-archive'; good = open(A, 'rb').read(); n = len(good); h = struct.unpack('<14I', good[:56]); seen = collections.Counter(); bad = []
open('/tmp/at', 'wb').write('\u00e9\n'.encode())


def run(exe): p = subprocess.run([exe, '-o', '.', '/tmp/at'], env={'LC_ALL': 'en_US.UTF-8', 'PATH': '/usr/bin'}, capture_output=True); return p.returncode, p.stdout, p.stderr.replace(exe.encode(), b'grep')


def check(what, b):
    open(A, 'wb').write(b); a, o = run(sys.argv[1]), run(sys.argv[2])
    if a[0] < 0: seen['the original dies'] += 1; return
    seen['UTF-8' if a[1] else 'plain C'] += 1
    if a != o: bad.append((what, a, o))


def put(at, v): b = bytearray(good); b[at:at + 4] = struct.pack('<I', v & 0xffffffff); return b


try:
    at, rec = next((h[2] + 12 * i, r) for i in range(h[4]) for _, s, r in [struct.unpack('<3I', good[h[2] + 12 * i:h[2] + 12 * i + 12])] if r and good[s:s + 11] == b'en_US.utf8\0')
    r = struct.unpack('<27I', good[rec:rec + 108]); ends = {r[1 + 2 * k] + r[2 + 2 * k] for k in range(13)}
    for c in sorted({0, 1, 56, 200, 4096, h[2] + 12 * h[4], h[5] + h[7], h[8] + h[10] * 108, n // 4, n // 2, n - 4097, n - 1, n} | ends | {e - 1 for e in ends}): check(f'cut at {c}', good[:c])
    for f in range(14):
        for v in (0, 1, 255, 65535, 1 << 24, n, 2**32 - 1): check(f'header field {f} = {v}', put(4 * f, v))
    for f in range(27):
        for v in (0, 1, n - 1, n, n + 1, 2**32 - 1): check(f'record field {f} = {v}', put(rec + 4 * f, v))
    for f in range(3):
        for v in (0, 1, n - 1, n): check(f'entry field {f} = {v}', put(at + 4 * f, v))
finally: open(A, 'wb').write(good)
for b in bad[:12]: print(*b)
print(sum(seen.values()), 'archives', dict(seen), len(bad), 'differ'); sys.exit(bool(bad))
