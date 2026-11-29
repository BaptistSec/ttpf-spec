"""Decodes a .ttpf with the layout in SPEC.md and prints a summary. Self-test: python check.py --selftest"""
import struct, sys

def summary(d):
    assert d[:4] == b"RDS5", "bad magic"
    n, _size_low, _size_high = struct.unpack_from("<III", d, 4)
    ents = [struct.unpack_from("<II", d, 0x10 + 8 * i) for i in range(n)]
    ends = [(lo & 0x3FFFFFF) * 0x100 for lo, _ in ents]
    assert ends == sorted(ends), "chunk ends out of order"
    assert ends[-1] == len(d), f"last chunk end {ends[-1]} != file size {len(d)}"
    assert d[ends[0]:ends[0] + 4] == b"ETPF", "no ETPF at chunk 0's file end"
    a, b, c = struct.unpack_from("<III", d, ends[0] + 4)
    tex = []
    for i in range(b):
        u0, u1, u2, u3 = struct.unpack_from("<IIII", d, ends[0] + 0x10 + 16 * i)
        tex.append(((u0 & 0x3FFF) + 1, ((u0 >> 14) & 0x3FFF) + 1, (u1 & 0x3FF) >> 3, u0 >> 28, u2 & 0x1FFFFF))
    return {"chunks": n, "A": a, "descriptors": tex}

def selftest():
    # tiny synthetic file built here, independent of any other project
    etpf = b"ETPF" + struct.pack("<III", 634, 1, 0x4290) + struct.pack("<IIII", 7 | (7 << 14), 7 | (98 << 3) | (1 << 24), 1, 0)
    etpf = etpf.ljust(0x100, b"\0")
    table = struct.pack("<II", 1 | (7 << 26) | (2 << 30), 3) + struct.pack("<II", 3 | (8 << 26), 5)
    head = (b"RDS5" + struct.pack("<III", 2, 0, 0)).ljust(0x10, b"\0") + table
    d = head.ljust(0x100, b"\0") + etpf + bytes(range(16)).ljust(0x100, b"\0")
    s = summary(d)
    assert s["chunks"] == 2 and s["A"] == 634 and s["descriptors"] == [(8, 8, 98, 0, 1)], s
    print("selftest ok")

if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]: selftest()
    else: print(summary(open(sys.argv[1], "rb").read()))
