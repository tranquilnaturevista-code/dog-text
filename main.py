"""The Funniest Text Your Dog Would Send You — entry program.

One job, done carefully: write a single hand-written text message,
exactly as a dog would type it to its owner, into
``/output/entry.txt``. When the harness points elsewhere, the
``MAKEFUN_OUTPUT_DIR`` environment variable wins, then
``OUTPUT_DIR``, then the plain ``/output`` default. The line itself
never changes between runs — no randomness, no clock, no network,
no input files — so the text a judge reads is always the text below,
byte for byte, however often the program is run.

Why this line works as a joke, beat by beat:

1. Setup in plain dog logic. A bigger dog has moved in next door.
   To a dog that is not gossip, it is a border incident, and the
   correct response is to announce yourself at full volume.
2. Character in three words. "i barked anyway" is the whole dog:
   outmatched, fully aware of it, and constitutionally unable to
   let size settle the question. Bravery and poor judgement are
   the same trait at dog scale.
3. The turn. A farewell text should spend its last words on the
   owner. This one spends them on the tennis ball lost under the
   couch — the one true love, addressed as "her", mourned like a
   person. The owner is merely the messenger.
4. Voice. Lowercase, short sentences, no punctuation drama: it
   reads like a text thumbed out in a hurry, which is exactly the
   register the premise promises.

Safety rails, because a funny line that fails the gate scores
nothing: before writing, the line is checked against the
competition gate (1 to 160 characters, not only whitespace, a
single line, no control characters) and the program exits without
writing if anything is off. The write itself is atomic — a temp
file in the same folder, renamed over the target — so a crash can
never leave a half-written entry behind. The file is made
world-readable (mode 0644) because the grader may read it as a
different user. Finally the program reads the file back and runs
the gate again on what is actually on disk, comparing it against
the intended line, so a silent short write cannot slip through.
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
    """List every way `text` breaks the gate; empty list means it passes.

    Each rule is checked independently and every failure is reported,
    rather than stopping at the first one, so a single run tells the
    whole story. Length is counted in Unicode code points, which is
    how the 160-character cap is defined; a multi-byte character in
    the line therefore still counts once, as a reader would count it.
    Newlines get their own message instead of being lumped in with
    the other control characters, because "must be a single line" is
    the actionable version of that failure.
    """
    problems = []
    if not text.strip():
        # Covers both the empty string and a line of pure spaces,
        # which would otherwise sneak past the length check.
        problems.append("entry is blank or only whitespace")
    if not GATE_MIN <= len(text) <= GATE_MAX:
        problems.append(
            "entry is %d characters, gate needs %d-%d"
            % (len(text), GATE_MIN, GATE_MAX)
        )
    if "\n" in text or "\r" in text:
        # A trailing newline would also break byte-exactness against
        # ENTRY on the read-back check, but naming the real rule
        # here makes the failure self-explaining.
        problems.append("entry must be a single line")
    bad_controls = sorted(
        {c for c in text if (ord(c) < 0x20 or ord(c) == 0x7F) and c not in "\n\r"}
    )
    if bad_controls:
        # Report code points, not the raw characters: printing a
        # control character into a log helps nobody and can garble
        # the terminal that reads it.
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
    # Fail before touching the filesystem: if the line ever stops
    # passing the gate (an edit that runs long, say), the previous
    # good entry on disk stays untouched instead of being replaced
    # by an invalid one.
    problems = gate_problems(ENTRY)
    if problems:
        for problem in problems:
            print("gate failed: %s" % problem, file=sys.stderr)
        return 1
    out_dir = resolve_output_dir()
    # The harness normally provides the folder, but creating it when
    # missing costs nothing and makes local runs behave identically.
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    atomic_write_text(path, ENTRY)
    # Read back what is really on disk. This catches short writes,
    # encoding surprises, and anything else that would make the
    # judged text differ from the intended line.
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
