# Syntax trees and tokens

Inspect how pycalc reads an expression without calculating the answer.

## Inspect the syntax tree

Pass `--ast` to see how pycalc groups an expression before evaluation.

```text
$ uv run pycalc --ast '2 + 3 * 4'
BinaryNode("+")
├── LiteralNode(2)
└── BinaryNode("*")
    ├── LiteralNode(3)
    └── LiteralNode(4)
```

The two children of a binary operator are its left and right operands.
Brackets affect the tree shape without adding nodes. Syntax errors still
produce diagnostics, but `1 / 0` prints a tree because no arithmetic runs.

Pipe an expression to `uv run pycalc --ast` or use `uv run pycalc -i --ast`
to inspect each expression at the prompt. See [Architecture](architecture.md)
for how the evaluator walks the tree.

## Choose an output format

Use `--ast --format NAME` or `--ast -f NAME`. These formats require `--ast`.
For scripts, use one-shot mode so prompts and the welcome banner stay out
of the output.

| Format | Output |
| --- | --- |
| `tree` | Indented Unicode tree (default) |
| `json` | Nested JSON object |
| `yaml` | YAML block mapping |
| `xml` | XML document with an `<ast>` root |
| `dot` | Graphviz directed graph |
| `mermaid` | Top-down flowchart for a Mermaid code block |
| `sexpr` | Prefix S-expression, such as `(+ 2 (* 3 4))` |

```sh
uv run pycalc --ast --format json '2 + 3 * 4'
echo '1 / 0' | uv run pycalc --ast -f yaml
uv run pycalc --ast -f mermaid '2^3^4' > tree.mmd
uv run pycalc -i --ast -f sexpr
```

With Graphviz installed, pipe DOT output into its renderer to create an SVG.

```sh
uv run pycalc --ast -f dot '2 + 3 * 4' | dot -Tsvg > tree.svg
```

## Read structured output

JSON, YAML, and XML share the same fields. A literal has `type` and `value`.
A unary node has `type`, `operator`, and `operand`. A binary node has `type`,
`operator`, `left`, and `right`. JSON and YAML reject non-finite numbers.
Both diagram formats label edges with the operand role.

A named constant appears as a `name` node. A function call has type `call`
and fields `name` and `arguments`, which is a list. XML wraps each item in an
`<argument>` element.

## Inspect tokens

`--tokens` prints the tokenizer's output as a JSON array without parsing
or evaluating it. It preserves unknown characters for debugging.

```text
$ uv run pycalc --tokens 'sin(pi/2)'
["sin", "(", "pi", "/", "2", ")"]
```
