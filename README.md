# jgrep

Filter JSON Lines (JSONL) using JSONPath-like expressions and logical operators.

Example:

```
cat data.jsonl | ./jgrep '$.result != $.result1'
```

This prints all lines where the `result` field is not equal to the `result1` field.

## Install / Run

- Directly from repo:
  - Make sure the script is executable: `chmod +x jgrep`
  - Use it: `cat file.jsonl | ./jgrep '<expr>'`

## Expression Syntax

- JSONPath references: `$.a`, `$.a.b`, `$[0]`, `$['key']`, `$.items[0]['name']`
- Operators: `==`, `!=`, `>`, `>=`, `<`, `<=`, `in`, `not in`
- Logical: `and`, `or`, `not`
- Literals: strings `'text'`, numbers, booleans `true/false`, null `null`
- Parentheses are supported to control precedence.

Notes:
- Missing paths evaluate to a special internal value. Comparisons like `$.a != $.b` are `True` when one side is missing.
- Invalid JSON lines are skipped by default. Use `--strict-json` to report errors.

## Options

```
usage: jgrep [-h] [-v] [-q] [-c] [--strict-json] expr

Filter JSON lines using JSONPath expressions and logical operators.

positional arguments:
  expr                Filter expression, e.g. '$.a != $.b and $.x > 3'

optional arguments:
  -v, --invert-match  Invert the sense of matching (like grep -v)
  -q, --quiet         Quiet mode; do not print matching lines, only exit status
  -c, --count         Print count of matching lines instead of the lines
  --strict-json       If set, invalid JSON lines cause an error (default: skip)
```

## Examples

- Not equal fields:
  - `cat x.jsonl | ./jgrep '$.result != $.result1'`

- Numeric comparisons:
  - `cat x.jsonl | ./jgrep '$.score >= 90 and $.passed == true'`

- Membership:
  - `cat x.jsonl | ./jgrep '$.status in ["ok", "ready"]'`

- Count matches:
  - `cat x.jsonl | ./jgrep -c '$.value > 10'`

- Invert match:
  - `cat x.jsonl | ./jgrep -v '$.flag == true'`

## Limitations

- Supports a practical subset of JSONPath (dot access, integer indices, quoted keys).
- No wildcards, filters inside JSONPath, or advanced functions.
