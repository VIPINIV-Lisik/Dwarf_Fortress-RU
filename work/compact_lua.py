"""Reduce both source and ZIP sizes for release builds. Never execute the input."""
import re
import zlib
from collections import Counter

from common import PAYLOAD_COMPRESSION


# Game text is already encoded. Protect strings, long brackets and DFHack
# annotations as opaque bytes. Keep line numbers useful in crash reports.
_LITERAL = re.compile(
    rb"""--\[(=*)\[.*?\]\1\]|--[^\n]*|\[(=*)\[.*?\]\2\]|"""
    rb""""(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""", re.S)
_IDENT = re.compile(rb'\b[A-Za-z_]\w*\b')
_LOCAL = re.compile(rb'\blocal\s+(?:function\s+)?([A-Za-z_]\w{3,})\b')
_VISIBLE = re.compile(rb'(?:[.:]\s*|[{,]\s*)([A-Za-z_]\w*)\b')


def packed_size(data):
    """Raw DEFLATE, matching zipfile_data in launcher/pack.py."""
    stream = zlib.compressobj(PAYLOAD_COMPRESSION, zlib.DEFLATED, -15)
    return len(stream.compress(data)) + len(stream.flush())


def compact(data, fingerprint):
    """Conservative candidates only. A changed instruction or constant rejects the edit."""
    original = fingerprint(data)
    if original is None:
        raise ValueError('Invalid Lua source')
    if b'\0' in data:
        return data
    literals = []

    def protect(match):
        token = match[0]
        if token.startswith(b'--') and not token.startswith(b'--@'):
            return b' ' + b'\n' * token.count(b'\n')
        literals.append(token)
        return b'\0'

    text = _LITERAL.sub(protect, data)
    text = re.sub(rb'^[ \t]+|[ \t]+$', b'', text, flags=re.M)
    counts = Counter(_IDENT.findall(text))
    private = set(_LOCAL.findall(text)) - set(_VISIBLE.findall(text)) - {b'_ENV'}
    names = (f'_{i}'.encode('ascii') for i in range(len(counts) + len(private)))
    free = (name for name in names if name not in counts)
    mapping = {}
    for key in sorted(private, key=lambda k: (-counts[k], k)):
        name = next(free)
        if len(name) < len(key):
            mapping[key] = name
    short = _IDENT.sub(lambda m: mapping.get(m[0], m[0]), text)
    best = data
    size = packed_size(data)
    # Prefer readable names. Shortening them must save additional ZIP bytes.
    for candidate in dict.fromkeys((text, short)):
        parts = iter(literals)
        output = re.sub(rb'\0', lambda _: next(parts), candidate)
        if len(output) >= len(best):
            continue
        compressed = packed_size(output)
        if compressed < size and fingerprint(output) == original:
            best, size = output, compressed
    return best
