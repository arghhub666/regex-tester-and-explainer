#!/usr/bin/env python3
"""Test a regular expression against sample text and explain the pattern.

Uses only the Python standard library (re module), so results follow
Python regex rules. JavaScript differs in a few places; see SKILL.md.

Examples:
    python3 regex_test.py --pattern "\\d{4}-\\d{2}-\\d{2}" --text "Due 2026-12-19 and 2027-01-05"
    python3 regex_test.py --pattern "(?P<user>[\\w.]+)@(?P<domain>[\\w.]+)" --text "mail sam.lee@example.com" --explain
    python3 regex_test.py --pattern "(a+)+$" --text "aaaaaaaaaaaaaaaaaaaaaaaaaaaaab"
"""

import argparse
import re
import sys
import time

FLAG_MAP = {
    "i": re.IGNORECASE,
    "m": re.MULTILINE,
    "s": re.DOTALL,
    "x": re.VERBOSE,
}

TOKEN_NOTES = [
    (r"\^", "start of the text (or of a line with the m flag)"),
    (r"\$", "end of the text (or of a line with the m flag)"),
    (r"\\d", "a digit, 0 to 9"),
    (r"\\D", "anything that is not a digit"),
    (r"\\w", "a word character: letter, digit, or underscore"),
    (r"\\W", "anything that is not a word character"),
    (r"\\s", "whitespace: space, tab, or newline"),
    (r"\\S", "anything that is not whitespace"),
    (r"\\b", "a word boundary, where a word starts or ends"),
    (r"\.", "any single character except a newline (any at all with the s flag)"),
    (r"\*", "the part before it, zero or more times"),
    (r"\+", "the part before it, one or more times"),
    (r"\?", "the part before it, zero or one time (optional)"),
    (r"\|", "or: match the left side or the right side"),
]


def risk_warnings(pattern):
    """Heuristic warnings for patterns that can run very slowly."""
    warnings = []
    if re.search(r"\((?:\?:)?(?:\\.|\[[^\]]+\]|.)[+*]\)[+*]", pattern):
        warnings.append(
            "Nested quantifiers like (a+)+ can backtrack badly on text that "
            "almost matches. This is the classic slow pattern. Rewrite it so "
            "each character can only be matched one way."
        )
    if re.search(r"\.\*.*\.\*", pattern):
        warnings.append(
            "Two .* in one pattern can also backtrack a lot. Anchor the "
            "pattern or use a tighter character class such as [^,]* instead."
        )
    if re.search(r"\(\?\<\=|\(\?\<\!", pattern):
        warnings.append(
            "Lookbehind (?<= or (?<! works in Python only with fixed width, "
            "and older Safari does not support it at all in JavaScript."
        )
    if "(?P<" in pattern:
        warnings.append(
            "Named groups use (?P<name>...) in Python. JavaScript writes "
            "them as (?<name>...). Change the syntax when moving the pattern."
        )
    return warnings


def explain(pattern):
    lines = []
    seen = set()
    for token, note in TOKEN_NOTES:
        if re.search(token, pattern) and note not in seen:
            seen.add(note)
            shown = token.replace("\\\\", "\\").replace("\\^","^").replace("\\$","$").replace("\\.",".").replace("\\*","*").replace("\\+","+").replace("\\?","?").replace("\\|","|")
            lines.append("  %-4s %s" % (shown, note))
    for m in re.finditer(r"\{(\d+)(?:,(\d*))?\}", pattern):
        if m.group(2) is None:
            lines.append("  {%s}  exactly %s times" % (m.group(1), m.group(1)))
        elif m.group(2) == "":
            lines.append("  {%s,} at least %s times" % (m.group(1), m.group(1)))
        else:
            lines.append(
                "  {%s,%s} between %s and %s times"
                % (m.group(1), m.group(2), m.group(1), m.group(2))
            )
    for m in re.finditer(r"\[\^?([^\]]{1,20})\]", pattern):
        negated = m.group(0).startswith("[^")
        lines.append(
            "  %s one character %s this set: %s"
            % (m.group(0), "not in" if negated else "from", m.group(1))
        )
    for m in re.finditer(r"\(\?P<(\w+)>", pattern):
        lines.append("  (?P<%s>...) capture group named '%s'" % (m.group(1), m.group(1)))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pattern", required=True, help="the regular expression")
    parser.add_argument("--text", help="sample text to test against")
    parser.add_argument("--file", help="read sample text from this file instead")
    parser.add_argument("--flags", default="", help="any of i, m, s, x")
    parser.add_argument("--explain", action="store_true", help="explain the pattern parts")
    parser.add_argument("--full", action="store_true",
                        help="require the whole text to match (fullmatch)")
    args = parser.parse_args()

    if args.file:
        with open(args.file, encoding="utf-8") as fh:
            text = fh.read()
    elif args.text is not None:
        text = args.text
    else:
        parser.error("give --text or --file")

    flags = 0
    for ch in args.flags:
        if ch not in FLAG_MAP:
            parser.error("unknown flag %r, use i, m, s, or x" % ch)
        flags |= FLAG_MAP[ch]

    try:
        compiled = re.compile(args.pattern, flags)
    except re.error as exc:
        print("Pattern does not compile: %s" % exc)
        return 2

    for warning in risk_warnings(args.pattern):
        print("Warning: " + warning)

    if args.explain:
        print("Pattern parts:")
        for line in explain(args.pattern):
            print(line)
        print()

    start = time.perf_counter()
    if args.full:
        match = compiled.fullmatch(text)
        matches = [match] if match else []
    else:
        matches = list(compiled.finditer(text))
    elapsed_ms = (time.perf_counter() - start) * 1000

    if not matches:
        print("No match in the sample text. (%.2f ms)" % elapsed_ms)
        return 1

    print("%d match(es) in %.2f ms:" % (len(matches), elapsed_ms))
    for i, m in enumerate(matches, 1):
        print("  %d. %r at position %d-%d" % (i, m.group(0), m.start(), m.end()))
        for idx, group in enumerate(m.groups(), 1):
            print("     group %d: %r" % (idx, group))
        for name, value in m.groupdict().items():
            print("     named group %s: %r" % (name, value))
    return 0


if __name__ == "__main__":
    sys.exit(main())
