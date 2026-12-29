"""Balanced brackets checker.

Reads the single ``<id>.in`` file in the input directory and writes
``<id>.out`` in the output directory: one lowercase ``true``/``false``
line (LF-terminated) per input line, saying whether that line's
brackets ``()``, ``[]`` and ``{}`` are balanced and properly nested.
Every other character is ignored.

Lines end at LF and nowhere else, so the file is handled as bytes:
splitting on ``b"\\n"`` keeps empty lines (including a trailing empty
line, which ends in two LFs) and never treats VT, FF, U+0085, U+2028
or U+2029 as line breaks.  Working in bytes also means a BOM, NUL
bytes, emoji and look-alike brackets in other scripts simply never
match the six ASCII bracket bytes.
"""

import os

# Expected closer for each opener byte; closers map to themselves so a
# single dict lookup tells openers (value != key) from closers.
_MATCH = {40: 41, 91: 93, 123: 125, 41: 41, 93: 93, 125: 125}

# Every byte except the six brackets and LF, for bytes.translate:
# stripping them in C leaves only what the checker looks at, with the
# line structure (the LFs) untouched.
_DELETE = bytes(b for b in range(256) if b not in _MATCH and b != 10)


def line_is_balanced(brackets):
    """True if the bracket bytes of one line nest properly.

    ``brackets`` holds only the six bracket bytes of the line, in
    order.  An explicit stack (not recursion) keeps 10,800-deep nests
    trivial.
    """
    stack = bytearray()
    match = _MATCH
    for byte in brackets:
        closer = match[byte]
        if closer != byte:
            stack.append(closer)
        elif not stack or stack.pop() != byte:
            return False
    return not stack


def solve(data):
    """Return the output bytes for the whole input file ``data``."""
    lines = data.translate(None, _DELETE).split(b"\n")
    if data.endswith(b"\n"):
        # The LF ending the last line leaves a phantom piece after it;
        # that piece is not a line.  A genuinely empty last line ends
        # in two LFs and survives as an empty piece before this one.
        lines.pop()
    elif not data:
        lines = []
    answers = [
        b"true\n" if line_is_balanced(line) else b"false\n" for line in lines
    ]
    return b"".join(answers)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = [name for name in os.listdir(input_dir) if name.endswith(".in")]
    names.sort()
    for name in names:
        with open(os.path.join(input_dir, name), "rb") as handle:
            data = handle.read()
        os.makedirs(output_dir, exist_ok=True)
        out_name = name[: -len(".in")] + ".out"
        with open(os.path.join(output_dir, out_name), "wb") as handle:
            handle.write(solve(data))


if __name__ == "__main__":
    main()
