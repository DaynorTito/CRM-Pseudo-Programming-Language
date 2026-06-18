"""CRM interpreter.

Runs a .crm program directly on top of Python and prints an execution trace
that shows how the variables change step by step.

Usage:
    python interpreter.py ../src/example.crm
"""

import sys
from crm_core import load_program


class Tracer:
    def __init__(self):
        self.step = 0
        self.output = []

    def record(self, action, env):
        self.step += 1
        state = "{" + ", ".join(f"{k}: {v}" for k, v in env.items()) + "}"
        print(f"Step {self.step:>2} | {action:<18} | state: {state}")

    def emit(self, action, value):
        self.step += 1
        self.output.append(value)
        print(f"Step {self.step:>2} | {action:<18} | output: {value}")


def eval_expr(node, env):
    kind = node["node"]
    if kind == "Num":
        return node["value"]
    if kind == "Var":
        return env[node["name"]]
    if kind == "BinOp":
        left = eval_expr(node["left"], env)
        right = eval_expr(node["right"], env)
        if node["op"] == "+":
            return left + right
        if node["op"] == "-":
            return left - right
        if node["op"] == "*":
            return left * right
    raise ValueError("cannot evaluate node: " + str(node))


def eval_condition(node, env):
    left = eval_expr(node["left"], env)
    right = eval_expr(node["right"], env)
    if node["op"] == ">":
        return left > right
    if node["op"] == "<":
        return left < right
    if node["op"] == "==":
        return left == right
    raise ValueError("unknown comparison: " + node["op"])


def expr_text(node):
    # Readable form of an expression, used only for the trace label.
    kind = node["node"]
    if kind == "Num":
        return str(node["value"])
    if kind == "Var":
        return node["name"]
    return f"{expr_text(node['left'])} {node['op']} {expr_text(node['right'])}"


def run_block(statements, env, tracer):
    for stmt in statements:
        kind = stmt["node"]

        if kind == "Assign":
            env[stmt["name"]] = eval_expr(stmt["expr"], env)
            tracer.record(f"{stmt['name']} = {expr_text(stmt['expr'])}", env)

        elif kind == "Emote":
            tracer.emit(f"emote {expr_text(stmt['expr'])}", eval_expr(stmt["expr"], env))

        elif kind == "If":
            if eval_condition(stmt["cond"], env):
                run_block(stmt["body"], env, tracer)

        elif kind == "Loop":
            while True:
                run_block(stmt["body"], env, tracer)
                if not eval_condition(stmt["cond"], env):
                    break


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "../src/example.crm"
    program = load_program(path)
    env = {}
    tracer = Tracer()

    print("EXECUTION TRACE")
    print("-" * 52)
    run_block(program, env, tracer)
    print("-" * 52)
    print("PROGRAM OUTPUT:", " ".join(str(v) for v in tracer.output))


if __name__ == "__main__":
    main()