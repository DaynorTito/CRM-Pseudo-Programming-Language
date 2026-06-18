KEYWORDS = {"DEPLOY", "EMOTE", "SIEGE", "RALLY", "PUNISH", "RETREAT"}
COMPARISONS = {">", "<", "=="}


def tokenize(line):
    return line.split()


def parse_expr(tokens):
    # term handles +/- factor handles *
    # Returns (node, rest_of_tokens)
    node, tokens = parse_term(tokens)
    while tokens and tokens[0] in ("+", "-"):
        op = tokens[0]
        right, tokens = parse_term(tokens[1:])
        node = {"node": "BinOp", "op": op, "left": node, "right": right}
    return node, tokens


def parse_term(tokens):
    node, tokens = parse_factor(tokens)
    while tokens and tokens[0] == "*":
        right, tokens = parse_factor(tokens[1:])
        node = {"node": "BinOp", "op": "*", "left": node, "right": right}
    return node, tokens


def parse_factor(tokens):
    head = tokens[0]
    if head.lstrip("-").isdigit():
        return {"node": "Num", "value": int(head)}, tokens[1:]
    return {"node": "Var", "name": head}, tokens[1:]


def parse_condition(tokens):
    for i, tok in enumerate(tokens):
        if tok in COMPARISONS:
            left, _ = parse_expr(tokens[:i])
            right, _ = parse_expr(tokens[i + 1:])
            return {"node": "Compare", "op": tok, "left": left, "right": right}
    raise SyntaxError("condition without comparison operator: " + " ".join(tokens))


def parse(source):
    # Builds a list of statements, blocks nest using a stack instead of braces
    root = []
    stack = [root]
    for raw in source.splitlines():
        tokens = tokenize(raw.strip())
        if not tokens:
            continue
        keyword = tokens[0]

        if keyword == "DEPLOY":
            name = tokens[1]
            expr, _ = parse_expr(tokens[3:])
            stack[-1].append({"node": "Assign", "name": name, "expr": expr})

        elif keyword == "EMOTE":
            expr, _ = parse_expr(tokens[1:])
            stack[-1].append({"node": "Emote", "expr": expr})

        elif keyword == "SIEGE":
            loop = {"node": "Loop", "label": tokens[1], "cond": None, "body": []}
            stack[-1].append(loop)
            stack.append(loop["body"])

        elif keyword == "RALLY":
            body = stack.pop()
            loop = stack[-1][-1]
            if loop["label"] != tokens[1]:
                raise SyntaxError("RALLY label does not match SIEGE: " + tokens[1])
            loop["cond"] = parse_condition(tokens[2:])

        elif keyword == "PUNISH":
            block = {"node": "If", "cond": parse_condition(tokens[1:]), "body": []}
            stack[-1].append(block)
            stack.append(block["body"])

        elif keyword == "RETREAT":
            stack.pop()

        else:
            raise SyntaxError("unknown keyword: " + keyword)

    return root


def fold_constants(node):
    # Simple optimization: any BinOp with two literal operands becomes a literal
    if isinstance(node, list):
        return [fold_constants(n) for n in node]
    if not isinstance(node, dict):
        return node

    node = {k: fold_constants(v) for k, v in node.items()}

    if node.get("node") == "BinOp":
        left, right = node["left"], node["right"]
        if left["node"] == "Num" and right["node"] == "Num":
            ops = {"+": lambda a, b: a + b,
                   "-": lambda a, b: a - b,
                   "*": lambda a, b: a * b}
            value = ops[node["op"]](left["value"], right["value"])
            return {"node": "Num", "value": value}
    return node


def load_program(path):
    with open(path, "r") as f:
        return parse(f.read())
