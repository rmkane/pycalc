# Batch mode

Use `--lines` to evaluate each line of standard input as a separate expression.

## Evaluate each line

```sh
printf 'sqrt(9)\nsin(pi/2)\n' | uv run pycalc --lines
```

Batch mode skips blank lines and prints each result immediately. It reports
errors to standard error and continues with the next line. The exit status is 1
if any calculation failed. Each line has its own
[input limit](python-api.md#resource-limits).

Lines are independent, so `ans` is unavailable. `--lines` cannot be combined
with `-i`, `--tokens`, or `--ast`.

## Get structured results

Add `-f jsonl` for JSON Lines output. It includes a record for each nonblank
input line, with the original line number.

```sh
printf '3+4\n1/0\n' | uv run pycalc --lines -f jsonl
```

```jsonl
{"line": 1, "result": 7}
{"line": 2, "error": "division by zero"}
```

## Save the results

With `-o FILE`, a failed plain batch preserves the original file. JSON Lines
writes the complete report, including error records, even on status 1.
See [Write results to a file](command-line.md#write-results-to-a-file) for how
files are replaced.
