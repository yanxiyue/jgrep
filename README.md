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
- **Multi-line processing**: BEGIN/EACH/END blocks for aggregation and state management (like awk)
- **Full Python support**: Use all Python built-in functions, list comprehensions, lambda expressions, imports, etc.
- **Module imports**: Import any Python module (`import math`, `from datetime import datetime`, etc.)
- **Variable assignments**: Store and update state across lines (including dict/list subscript assignments)
- **Arithmetic operations**: Perform calculations on extracted values
- **String methods**: Use string methods like `.upper()`, `.lower()`, `.split()`, etc.
- **Special variables**: `NR` (line number) automatically maintained

### Options

```
usage: jawk [-h] [--strict-json] expr

Process JSON lines using JSONPath and Python built-in functions.

positional arguments:
  expr             Python code to execute for each line, e.g. 'print($.question)'

optional arguments:
  --strict-json    If set, invalid JSON lines cause an error (default: skip)
```

### Multi-line Processing with BEGIN/EACH/END Blocks

jawk supports awk-style block syntax for aggregation and state management across multiple lines:

#### Syntax

```bash
# Using position-based inference (no keywords)
./jawk '{ initialization } { process each line } { finalization }'

# Using explicit keywords (recommended for clarity)
./jawk 'BEGIN { initialization } EACH { process each line } END { finalization }'
```

**Block inference rules** (when no keywords specified):
- 1 block → EACH only
- 2 blocks → BEGIN + EACH
- 3 blocks → BEGIN + EACH + END

#### Block Examples

**Count lines:**
```bash
cat data.jsonl | ./jawk '{ n=0 } { n+=1 } { print(n) }'
# or with keywords:
cat data.jsonl | ./jawk 'BEGIN { n=0 } EACH { n+=1 } END { print(n) }'
```

**Sum values:**
```bash
cat data.jsonl | ./jawk '{ s=0 } { s+=$.amount } { print(f"Total: {s}") }'
```

**Calculate average:**
```bash
cat data.jsonl | ./jawk '{ s=0; c=0 } { s+=$.score; c+=1 } { print(f"Average: {s/c}") }'
```

**Find maximum:**
```bash
cat data.jsonl | ./jawk '{ m=0 } { v=$.value; if v > m: m=v } { print(f"Max: {m}") }'
```

**Collect unique values:**
```bash
cat data.jsonl | ./jawk '{ names=set() } { names.add($.name) } { print(sorted(names)) }'
```

**Use line number (NR):**
```bash
cat data.jsonl | ./jawk '{ x=$.value; print(f"Line {NR}: {x}") }'
```

**Complex aggregation:**
```bash
cat sales.jsonl | ./jawk 'BEGIN {
    total = 0
    print("Sales Report:")
} EACH {
    revenue = $.price * $.quantity
    total += revenue
    prod = $.product
    print(f"  {prod}: ${revenue}")
} END {
    print(f"Total Revenue: ${total}")
}'
```

**Note**: Variables defined in BEGIN are accessible in EACH and END blocks. The namespace is shared across all blocks.

### Single-line Examples

- **Print the entire JSON object** (using `$`):
  ```bash
  cat data.jsonl | ./jawk 'print($)'
  # Or format with json.dumps:
  cat data.jsonl | ./jawk 'import json; print(json.dumps($, indent=2))'
  ```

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

- **Multiple statements** (semicolon separated):
  ```bash
  cat data.jsonl | ./jawk 'x = $.value * 2; print(x)'
  ```

- **Conditional execution**:
  ```bash
  cat data.jsonl | ./jawk 'if $.score > 80: print($.name)'
  ```

- **F-strings with JSONPath** (directly use JSONPath in f-strings):
  ```bash
  cat data.jsonl | ./jawk 'print(f"Name: {$.name}, Age: {$.age}")'
  cat data.jsonl | ./jawk 'print(f"Price: ${$.price:.2f}")'
  ```

- **List comprehensions**:
  ```bash
  cat data.jsonl | ./jawk 'BEGIN { prices = [] } EACH { prices.append($.price) } END { doubled = [p*2 for p in prices]; print(doubled) }'
  ```

- **Lambda expressions**:
  ```bash
  cat data.jsonl | ./jawk 'BEGIN { data = [] } EACH { data.append(($.name, $.age)) } END { sorted_data = sorted(data, key=lambda x: x[1]); print(sorted_data) }'
  ```

- **Dictionary/list assignments**:
  ```bash
  cat data.jsonl | ./jawk 'BEGIN { counts = {} } EACH { p = $.product; counts[p] = counts.get(p, 0) + 1 } END { print(counts) }'
  ```

- **Module imports**:
  ```bash
  # Import math module
  echo '{"value": 10}' | ./jawk 'import math; x = $.value; print(f"Square root: {math.sqrt(x)}")'

  # Import in BEGIN block and use in EACH/END
  cat data.jsonl | ./jawk 'BEGIN { import json; data = [] } EACH { data.append({"product": $.product, "revenue": $.price * $.quantity}) } END { print(json.dumps(data, indent=2)) }'

  # Use from...import
  echo '{"x": 5, "y": 3}' | ./jawk 'from math import pow, sqrt; result = sqrt(pow($.x, 2) + pow($.y, 2)); print(f"Distance: {result:.2f}")'

  # Import regex module
  cat data.jsonl | ./jawk 'BEGIN { import re; pattern = re.compile(r"^[AB]") } EACH { print(f"{$.product}: {bool(pattern.match($.product))}") }'
  ```

### Combining jgrep and jawk

Filter with jgrep and process with jawk:

```bash
# Filter lines where score > 80, then print names in uppercase
cat data.jsonl | ./jgrep '$.score > 80' | ./jawk 'print($.name.upper())'
```

### Security and Limitations

jawk supports full Python syntax with minimal security restrictions:

- **Allowed**: All Python built-in functions, imports, list comprehensions, lambda expressions, dictionary/list assignments, conditional expressions, etc.
- **Blocked for security**:
  - Dunder attribute access (e.g., `__class__`, `__dict__`, `__builtins__`) to prevent class introspection attacks
- **Notes**:
  - You can import any Python module (including `os`, `sys`, file I/O modules, etc.)
  - Use responsibly - this is a powerful tool with minimal restrictions
- **For sorting all lines** by a field, combine with Unix `sort`:
  ```bash
  cat data.jsonl | ./jawk 'print($.score, $.name)' | sort -n
  ```

