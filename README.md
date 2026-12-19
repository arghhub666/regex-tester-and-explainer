# Regex Tester and Explainer

A free AI-agent skill that tests a regular expression against your own
sample text, shows exactly what matched and where, explains each part
of the pattern in plain words, and warns about patterns that can run
slowly.

Get it on Agensi: https://agensi.io/skills/regex-tester-and-explainer

## What it does

- Runs your pattern against sample text and reports matches with
  positions
- Shows capture groups by number and by name
- Explains anchors, classes, and repeats in plain words
- Warns about nested quantifiers such as `(a+)+` that can hang on
  text that almost matches
- Includes ready patterns for email shape, ISO dates, URL slugs,
  phone numbers, hex colors, and 24 hour time, each with its limit
  stated plainly
- Notes where Python and JavaScript regex syntax differ

## Honest limits

Testing proves behavior on your samples, not on all text, so bring a
sample that should not match as well as one that should. Ready
patterns check shape: the date pattern accepts 2026-13-40 because it
counts digits, and the email pattern cannot tell whether a mailbox
exists. Real dates, real phone numbers, and deliverable email need
code or a library.

## Example

Pattern `\d{4}-\d{2}-\d{2}` against
`Due 2026-12-19, review 2027-01-05, not 19-12-2026` finds two
matches, `2026-12-19` at position 4-14 and `2027-01-05` at position
23-33. The day-first date does not match, which is correct for this
pattern.
