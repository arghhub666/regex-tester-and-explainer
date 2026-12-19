---
name: regex-tester-and-explainer
description: Test a regular expression against sample text, explain each part of the pattern in plain words, show capture groups and match positions, and warn about patterns that can run slowly. Use when someone has a regex that does not match what they expect, wants a pattern for email, dates, slugs, or phone numbers, or needs to understand a pattern they found in code.
---

# Regex Tester and Explainer

A regex either matches or it does not, and guessing why wastes more time
than testing. This skill runs the pattern against real sample text with
the included Python script, shows exactly what matched and where, and
explains the pattern part by part so the fix is obvious.

## What you need from the user

- The pattern, if they have one, or what they want to match.
- Sample text: at least one string that should match and one that
  should not. The second one matters as much as the first.
- Where the pattern will run: Python, JavaScript, or somewhere else.
  The flavors differ, see below.

If they only describe what they want to match, write the pattern, then
test it before handing it over. Never deliver an untested pattern.

## How to work

1. Run the included script. It needs only Python 3, nothing installed:

   ```
   python3 scripts/regex_test.py --pattern '\d{4}-\d{2}-\d{2}' \
       --text 'Due 2026-12-19, review 2027-01-05' --explain
   ```

   Options: `--flags i` for case-insensitive (also `m`, `s`, `x`),
   `--full` to require the whole text to match, `--file` to test
   against a file instead of `--text`.

2. Report what matched, the positions, and each capture group by number
   and name. If nothing matched, say so plainly and show the closest
   reason: wrong anchor, a literal dot that needed escaping, a class
   that excludes a character in the sample.

3. Explain the pattern in plain words, left to right, one part at a
   time. The script's `--explain` output covers the common tokens;
   write the explanation yourself for anything it does not cover, such
   as alternation order or lazy quantifiers.

4. Test the negative case too. A pattern that matches the good sample
   and also matches the bad one is not finished.

5. Pass on every warning the script prints, especially the slow-pattern
   ones, and offer the rewrite.

## Ready patterns, with their honest limits

Full notes in `references/patterns.md`. Short version:

- Email shape check: `^[\w.+-]+@[\w-]+(\.[\w-]+)+$`
  Checks the shape only. It cannot tell whether the mailbox exists,
  and it rejects some rare but valid addresses. For sign-up forms,
  a shape check plus a confirmation email beats a stricter pattern.
- ISO date: `^\d{4}-\d{2}-\d{2}$`
  Matches the format, not the calendar. `2026-13-40` passes. Parse
  the date in code if the value must be real.
- URL slug: `^[a-z0-9]+(?:-[a-z0-9]+)*$`
  Lowercase letters, digits, single hyphens between words. No leading,
  trailing, or double hyphens.
- Phone, loose international: `^\+?[0-9][0-9 .()-]{6,19}$`
  Accepts the common written forms. It does not know country rules,
  so it will accept some numbers that cannot exist. Use a phone
  library when correctness matters, for example for sending messages.

## Slow patterns

Nested quantifiers such as `(a+)+$` can take seconds, then minutes, on
text that almost matches. In testing here, 24 letter a's followed by
one b took about 1.9 seconds to fail, and a few more letters pushed it
past 10 seconds. The script warns about this shape and about repeated
`.*`. The fix is to write the pattern so each character can only be
matched one way: one quantifier, tighter character classes, anchors.

Never run an untrusted pattern against long text without a timeout.
The script reports how long matching took, so a slow result is visible.

## Python and JavaScript differ

The script uses Python's `re`, so results follow Python rules:

- Named groups: Python `(?P<name>...)`, JavaScript `(?<name>...)`.
- Lookbehind: Python requires fixed width. JavaScript allows variable
  width in most engines, but older Safari does not support it at all.
- `\d`, `\w`, `\s` match Unicode text in Python by default. In
  JavaScript they match ASCII only unless the `u` flag changes class
  behavior for some constructs.
- Flags: Python `(?i)` inline works anywhere; JavaScript has no inline
  flag groups in older engines.

When the target is JavaScript, say which parts need changing and test
the closest Python equivalent. Do not claim a Python test proves the
JavaScript behavior.

## Example

Input: "Does `\d{4}-\d{2}-\d{2}` find the dates in 'Due 2026-12-19,
review 2027-01-05, not 19-12-2026'?"

Output from the script, verified in testing:

```
2 match(es) in 0.01 ms:
  1. '2026-12-19' at position 4-14
  2. '2027-01-05' at position 23-33
```

Explanation to give: four digits, a hyphen, two digits, a hyphen, two
digits. The third date is written day first, so it does not match. The
pattern checks shape only, so a date like 2026-13-40 would also pass.

## Troubleshooting

- Nothing matches but it looks right: check anchors. `^` and `$` mean
  start and end of the whole text unless the `m` flag is set. Check
  whether a dot needs escaping: `.` matches any character, `\.` is a
  literal dot.
- It matches too much: `.*` is greedy and takes as much as it can.
  `.*?` takes as little as possible. A tighter class such as `[^"]*`
  is often clearer than either.
- It matched in the test but not in the app: compare flavors and
  flags first, then check whether the app anchors the pattern or
  searches inside the text. Those are different questions; `--full`
  tests the anchored one.
- The pattern does not compile: the script prints the position of the
  problem, for example an unclosed `[`. Fix that before anything else.
- Matching hangs: suspect nested quantifiers or repeated `.*` on
  near-miss text. Shorten the sample, find the shape, rewrite it.

## Honest limits

- Testing proves behavior on the samples given, not on all text.
  Ask for a bad sample as well as a good one.
- The explanation covers common tokens. Unusual constructs get a
  written explanation from the agent, not from the script.
- Ready patterns check shape. Email delivery, real calendar dates,
  and real phone numbers need code or a library, not a longer regex.
