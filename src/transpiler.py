"""CRM to C transpiler

Reads a .crm program, applies a simple optimization (constant folding) and
writes an equivalent C file. The CRM SIEGE/RALLY loop maps to a C do/while
which is the closest C construct to a label plus a backward jump.

Usage:
    python transpiler.py ../src/example.crm ../output/example.c
"""

import sys
from crm_core import load_program, fold_constants


def emit_expr(node):
    kind = node["node"]
    if kind == "Num":
        return str(node["value"])
    if kind == "Var":
        return node["name"]
    return f"({emit_expr(node['left'])} {node['op']} {emit_expr(node['right'])})"


def emit_condition(node):
    return f"{emit_expr(node['left'])} {node['op']} {emit_expr(node['right'])}"


def collect_vars(statements, names):
    for stmt in statements:
        if stmt["node"] == "Assign":
            names.add(stmt["name"])
        elif stmt["node"] in ("If", "Loop"):
            collect_vars(stmt["body"], names)


def emit_block(statements, indent):
    pad = "    " * indent
    lines = []
    for stmt in statements:
        kind = stmt["node"]
        if kind == "Assign":
            lines.append(f"{pad}{stmt['name']} = {emit_expr(stmt['expr'])};")
        elif kind == "Emote":
            lines.append(f'{pad}printf("%d\\n", {emit_expr(stmt["expr"])});')
        elif kind == "If":
            lines.append(f"{pad}if ({emit_condition(stmt['cond'])}) {{")
            lines.extend(emit_block(stmt["body"], indent + 1))
            lines.append(f"{pad}}}")
        elif kind == "Loop":
            lines.append(f"{pad}do {{")
            lines.extend(emit_block(stmt["body"], indent + 1))
            lines.append(f"{pad}}} while ({emit_condition(stmt['cond'])});")
    return lines


def transpile(program):
    names = set()
    collect_vars(program, names)

    header = ["#include <stdio.h>", "", "int main(void) {"]
    if names:
        header.append("    int " + ", ".join(sorted(names)) + ";")
    body = emit_block(program, 1)
    footer = ["    return 0;", "}", ""]
    return "\n".join(header + body + footer)


def main():
    in_path = sys.argv[1] if len(sys.argv) > 1 else "../src/example.crm"
    out_path = sys.argv[2] if len(sys.argv) > 2 else "../output/example.c"

    program = fold_constants(load_program(in_path))
    code = transpile(program)
    with open(out_path, "w") as f:
        f.write(code)
    print("wrote", out_path)


if __name__ == "__main__":
    main()