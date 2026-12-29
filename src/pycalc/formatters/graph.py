from itertools import count

from ..ast import BinaryNode, LiteralNode, Node


def _diagram(root: Node, *, mermaid: bool) -> str:
    lines = ["flowchart TD" if mermaid else "digraph AST {"]
    ids = count()

    def visit(node: Node) -> str:
        name = f"n{next(ids)}"
        label = repr(node.value) if isinstance(node, LiteralNode) else node.op
        if mermaid:
            lines.append(f'    {name}["{label}"]')
        else:
            lines.append(f'    {name} [label="{label}"];')

        if isinstance(node, LiteralNode):
            return name
        if isinstance(node, BinaryNode):
            children: tuple[tuple[str, Node], ...] = (
                ("left", node.left),
                ("right", node.right),
            )
        else:
            children = (("operand", node.operand),)
        for role, child in children:
            target = visit(child)
            if mermaid:
                lines.append(f"    {name} -->|{role}| {target}")
            else:
                lines.append(f'    {name} -> {target} [label="{role}"];')
        return name

    visit(root)
    if not mermaid:
        lines.append("}")
    return "\n".join(lines)


def format_dot(node: Node) -> str:
    return _diagram(node, mermaid=False)


def format_mermaid(node: Node) -> str:
    return _diagram(node, mermaid=True)
