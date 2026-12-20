"""The Funniest Text Your Dog Would Send You — entry program.

Writes one hand-written text message, as typed by a dog to its owner,
to ``/output/entry.txt`` (or ``$MAKEFUN_OUTPUT_DIR/entry.txt``,
falling back to ``$OUTPUT_DIR``). The line is fixed: the same text on
every run, so the entry the judge reads is exactly the line below.

The joke: the dog has just barked at a neighbour's dog twice its
size, and its farewell text spends its last words not on the owner
but on the tennis ball lost under the couch — brave, loyal, and
with a dog's true priorities. Concrete dog concerns (territory,
barking, the beloved ball) in a short texting voice, with the turn
landing in the final clause.

Before writing, the program checks the line against the competition
gate — UTF-8 text of 1 to 160 characters, not only whitespace, all on
one line, with no control characters — and exits without writing
anything if the gate fails.
After writing it reads the file back and checks the gate again on the
text actually on disk. The write is atomic (temp file + rename) so a
crash mid-write can never leave a half-written entry on disk, and the
file is made world-readable (mode 0644) because the grader reads the
output as a different user. Deterministic: no randomness, no network,
no input files — the same line every run, so the judged text is stable.
"""

import os
import sys
import tempfile

ENTRY = (
    "the neighbor got a dog twice my size. i barked anyway. "
    "if i don't make it, tell the tennis ball under the couch "
    "i loved her."
)

GATE_MIN = 1
GATE_MAX = 160


def gate_problems(text):
    """List every way `text` breaks the gate; empty list means it passes."""
    problems = []
    if not text.strip():
        problems.append("entry is blank or only whitespace")
    if not GATE_MIN <= len(text) <= GATE_MAX:
        problems.append(
            "entry is %d characters, gate needs %d-%d"
            % (len(text), GATE_MIN, GATE_MAX)
        )
    if "\n" in text or "\r" in text:
        problems.append("entry must be a single line")
    bad_controls = sorted(
        {c for c in text if (ord(c) < 0x20 or ord(c) == 0x7F) and c not in "\n\r"}
    )
    if bad_controls:
        problems.append(
            "entry contains control characters: %s"
            % ", ".join("U+%04X" % ord(c) for c in bad_controls)
        )
    return problems


def resolve_output_dir():
    """Output dir: MAKEFUN_OUTPUT_DIR, then OUTPUT_DIR, then /output."""
    return (
        os.environ.get("MAKEFUN_OUTPUT_DIR")
        or os.environ.get("OUTPUT_DIR")
        or "/output"
    )


def atomic_write_text(path, text):
    """Write `text` to `path` atomically, world-readable (mode 0644)."""
    out_dir = os.path.dirname(path) or "."
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, path)
        os.chmod(path, 0o644)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main():
    problems = gate_problems(ENTRY)
    if problems:
        for problem in problems:
            print("gate failed: %s" % problem, file=sys.stderr)
        return 1
    out_dir = resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    atomic_write_text(path, ENTRY)
    with open(path, encoding="utf-8") as f:
        written = f.read()
    problems = gate_problems(written)
    if problems or written != ENTRY:
        for problem in problems:
            print("verify failed: %s" % problem, file=sys.stderr)
        if written != ENTRY:
            print("verify failed: file content differs from ENTRY", file=sys.stderr)
        return 1
    print("wrote %d characters to %s" % (len(written), path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
