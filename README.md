# jgrep & jawk

Two tools for processing JSON Lines (JSONL) files:

- **jgrep**: Filter JSON lines using JSONPath expressions and logical operators
- **jawk**: Process and transform JSON lines using JSONPath and Python built-in functions

## jgrep

Filter JSON Lines (JSONL) using JSONPath-like expressions and logical operators.

Example:

```
cat data.jsonl | ./jgrep '$.result != $.result1'
```

This prints all lines where the `result` field is not equal to the `result1` field.

## Install / Run

- Directly from repo:
  - Make sure the scripts are executable: `chmod +x jgrep jawk`
  - Use jgrep: `cat file.jsonl | ./jgrep '<expr>'`
  - Use jawk: `cat file.jsonl | ./jawk '<code>'`

## jgrep Expression Syntax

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

---

## jawk

Process and transform JSON lines using JSONPath to extract fields and Python built-in functions for processing.

Example:

```bash
cat data.jsonl | ./jawk 'print($.question)'
```

This extracts and prints the `question` field from each JSON line.

### Features

- **JSONPath extraction**: Use `$.field` syntax to access JSON fields
- **Python built-in functions**: Access safe built-in functions like `print`, `len`, `sum`, `sorted`, `max`, `min`, etc.
- **Arithmetic operations**: Perform calculations on extracted values
- **String methods**: Use string methods like `.upper()`, `.lower()`, `.split()`, etc.
- **Line-by-line processing**: Each line is processed independently

### Options

```
usage: jawk [-h] [--strict-json] expr

Process JSON lines using JSONPath and Python built-in functions.

positional arguments:
  expr             Python code to execute for each line, e.g. 'print($.question)'

optional arguments:
  --strict-json    If set, invalid JSON lines cause an error (default: skip)
```

### Examples

- **Print a single field**:
  ```bash
  cat data.jsonl | ./jawk 'print($.question)'
  ```

- **Print multiple fields**:
  ```bash
  cat data.jsonl | ./jawk 'print($.question, $.answer)'
  ```

- **Format output**:
  ```bash
  cat data.jsonl | ./jawk 'print("Q:", $.question, "| A:", $.answer)'
  ```

- **Numeric calculations**:
  ```bash
  cat data.jsonl | ./jawk 'print($.score * 1.5)'
  ```

- **String operations**:
  ```bash
  cat data.jsonl | ./jawk 'print($.name.upper())'
  ```

- **Array/List operations**:
  ```bash
  # Print length of an array field
  cat data.jsonl | ./jawk 'print(len($.items))'

  # Sort and print an array field
  cat data.jsonl | ./jawk 'print(sorted($.tags))'

  # Print max value from a list
  cat data.jsonl | ./jawk 'print(max($.scores))'
  ```

- **Conditional logic**:
  ```bash
  cat data.jsonl | ./jawk 'print($.name) if $.score > 80 else None'
  ```

- **Multiple statements** (on separate lines):
  ```bash
  cat data.jsonl | ./jawk 'x = $.value * 2; print(x)'
  ```

### Available Built-in Functions

Safe Python built-in functions available in jawk:

- **Type conversions**: `int`, `float`, `str`, `bool`, `list`, `dict`, `tuple`, `set`
- **Math**: `abs`, `divmod`, `max`, `min`, `pow`, `round`, `sum`
- **Iteration**: `all`, `any`, `enumerate`, `filter`, `map`, `range`, `reversed`, `sorted`, `zip`
- **Strings**: `chr`, `format`, `ord`, `repr`
- **Other**: `len`, `print`, `type`, `isinstance`, `bin`, `hex`, `oct`

### Combining jgrep and jawk

Filter with jgrep and process with jawk:

```bash
# Filter lines where score > 80, then print names in uppercase
cat data.jsonl | ./jgrep '$.score > 80' | ./jawk 'print($.name.upper())'
```

### Limitations

- Line-by-line processing: Each JSON object is processed independently
- No cross-line operations: Cannot aggregate across multiple lines directly
- Safe execution only: Only whitelisted built-in functions are available
- For sorting all lines by a field, combine with Unix `sort`:
  ```bash
  cat data.jsonl | ./jawk 'print($.score, $.name)' | sort -n
  ```

