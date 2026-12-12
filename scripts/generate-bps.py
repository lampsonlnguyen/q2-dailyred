#!/usr/bin/env python3
"""Generate a BPS patch from a locally supplied clean FireRed and Daily Red build."""
import argparse
import hashlib
import pathlib
import struct
import zlib

BASE_SHA1 = "41cb23d8dccc8ebd7c649cd8fbb58eeace6e2fdc"
SIZE = 16 * 1024 * 1024

def number(n):
    out = bytearray()
    while True:
        b = n & 127
        n >>= 7
        if not n:
            out.append(b | 128)
            return out
        out.append(b)
        n -= 1

def make_patch(source, target):
    # Index sampled source blocks, then prefer long exact matches, including
    # relocated data. SourceRead handles equal-offset ranges. No full ROM is
    # embedded as a standalone payload.
    block = 32
    index = {}
    for pos in range(0, len(source) - block + 1, block):
        key = source[pos:pos+block]
        if key not in index:
            index[key] = [pos]
        elif len(index[key]) < 4:
            index[key].append(pos)
    out = bytearray(b"BPS1")
    out += number(len(source)) + number(len(target)) + number(0)
    pos = relative = 0
    literals = bytearray()

    def flush():
        if literals:
            out.extend(number(((len(literals)-1)<<2)|1))
            out.extend(literals)
            literals.clear()

    def match(a, b):
        # Compare chunks first, then locate the exact end.
        limit = min(len(source)-a, len(target)-b)
        n = 0
        while n+4096 <= limit and source[a+n:a+n+4096] == target[b+n:b+n+4096]:
            n += 4096
        while n < limit and source[a+n] == target[b+n]:
            n += 1
        return n

    while pos < len(target):
        same = match(pos, pos) if pos < len(source) and source[pos] == target[pos] else 0
        best_len, best_pos = same, pos
        if same < block and pos+block <= len(target):
            for candidate in index.get(target[pos:pos+block], ()):
                length = match(candidate, pos)
                if length > best_len:
                    best_len, best_pos = length, candidate
        if best_len >= (4 if best_pos == pos else block):
            flush()
            if best_pos == pos:
                out += number((best_len-1)<<2)
            else:
                out += number(((best_len-1)<<2)|2)
                delta = best_pos-relative
                out += number((abs(delta)<<1) | (delta<0))
                relative = best_pos+best_len
            pos += best_len
        else:
            literals.append(target[pos])
            pos += 1
    flush()
    out += struct.pack("<II", zlib.crc32(source), zlib.crc32(target))
    out += struct.pack("<I", zlib.crc32(out))
    return out

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=pathlib.Path)
    parser.add_argument("target", type=pathlib.Path)
    parser.add_argument("output", type=pathlib.Path)
    args = parser.parse_args()
    source, target = args.base.read_bytes(), args.target.read_bytes()
    if len(source) != SIZE or hashlib.sha1(source).hexdigest() != BASE_SHA1:
        parser.error("Expected an unmodified English FireRed v1.0 ROM.")
    if len(target) != SIZE or any(m not in target for m in (b"DAILYRED-CONF-V2", b"DAILYRED-STATUS1")):
        parser.error("Expected the matching 16 MiB Daily Red build.")
    patch = make_patch(source, target)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(patch)
    print(f"Patch: {len(patch):,} bytes; target SHA-256: {hashlib.sha256(target).hexdigest()}")
    print("Review patch contents and distribution permissions before publishing.")

if __name__ == "__main__":
    main()
