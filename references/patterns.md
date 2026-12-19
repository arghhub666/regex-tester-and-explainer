# Ready patterns and when to trust them

Each pattern below was run through `scripts/regex_test.py` on
2026-12-19 against a matching and a non-matching sample. Results are
in `demo-run.md`.

## Email shape

Pattern: `^[\w.+-]+@[\w-]+(\.[\w-]+)+$`

Matches `sam.lee+news@example.co.uk`. Rejects `sam@`, `@example.com`,
and `sam example.com`.

Limits: shape only. It cannot confirm the mailbox exists, and it
rejects some valid but rare forms, such as quoted local parts. The
practical approach for forms is a shape check like this one plus a
confirmation message to the address. A stricter pattern mostly rejects
real users.

## ISO date

Pattern: `^\d{4}-\d{2}-\d{2}$`

Matches `2026-12-19`. Rejects `19-12-2026` and `2026/12/19`.

Limits: format only. `2026-13-40` matches because the pattern counts
digits, it does not know the calendar. Parse with a date library when
the value must be a real date. Capture groups `^(\d{4})-(\d{2})-(\d{2})$`
hand the parts to that parser.

## URL slug

Pattern: `^[a-z0-9]+(?:-[a-z0-9]+)*$`

Matches `my-first-post` and `post2`. Rejects `My Post`, `-leading`,
`trailing-`, and `double--hyphen`.

Limits: ASCII only. Titles with accented letters need transliteration
first, which is a text step, not a regex step.

## Phone number, loose international

Pattern: `^\+?[0-9][0-9 .()-]{6,19}$`

Matches `+1 (415) 555-0132` and `415.555.0132`. Rejects `call me`
and numbers shorter than seven digits.

Limits: written form only. Country numbering plans differ, and this
pattern accepts some numbers that cannot exist. For sending messages
or storing numbers people will dial, use a phone number library that
knows the country rules, and store the normalized form it returns.

## Hex color

Pattern: `^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$`

Matches `#fff` and `#1a2B3c`. Rejects `#ffff` and `fff`.

Limits: the 3 and 6 digit forms only. The 4 and 8 digit forms with
alpha need `{4}` and `{8}` added if the project uses them.

## Time, 24 hour

Pattern: `^([01]\d|2[0-3]):[0-5]\d$`

Matches `09:30` and `23:59`. Rejects `24:00` and `9:30`.

Limits: no seconds, no single digit hour. Add `(?::[0-5]\d)?` for
optional seconds. This one does enforce real ranges, because the
ranges are small enough to write into the pattern.
