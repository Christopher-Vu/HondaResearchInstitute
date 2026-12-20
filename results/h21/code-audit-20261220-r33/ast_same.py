"""True when each file parses to the same tree as at REF once docstrings are removed: python ast_same.py REF FILE..."""
import ast, subprocess, sys

def stripped(source: str) -> str:
    tree = ast.parse(source)
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str):
            node.body = body[1:] or [ast.Pass()]
    return ast.dump(tree)

ref = sys.argv[1]
for path in sys.argv[2:]:
    old = subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True, text=True, check=True).stdout
    print(path, stripped(old) == stripped(open(path).read()))
