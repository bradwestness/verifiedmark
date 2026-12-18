"""Structural parsing of native Python signature headings."""

import ast

from verifiedmark.model import SpecParameter
from verifiedmark.syntax import unwrap_backticks


def parse_python_signature(sig: str) -> tuple[str, list[SpecParameter], str, list[str]] | None:
    """Project a Python signature onto the portable AST's name and type fields."""
    text = unwrap_backticks(sig)
    if text is None:
        return None
    try:
        tree = ast.parse(f"def {text}:\n    pass\n")
        compile(tree, "<VerifiedMark Python signature>", "exec")
    except (SyntaxError, ValueError, RecursionError):
        return None
    if len(tree.body) != 1 or not isinstance(tree.body[0], ast.FunctionDef):
        return None
    fn = tree.body[0]
    if fn.returns is None or fn.args.vararg or fn.args.kwarg or getattr(fn, "type_params", ()):
        return None
    if len(fn.body) != 1 or not isinstance(fn.body[0], ast.Pass):
        return None
    parameters = []
    errors = []
    for arg in (*fn.args.posonlyargs, *fn.args.args, *fn.args.kwonlyargs):
        if arg.annotation is None:
            errors.append(f"missing type annotation for parameter '{arg.arg}'")
            continue
        if arg.arg.lower() == "result":
            errors.append("forbidden reserved parameter name 'result'")
        parameters.append(SpecParameter(name=arg.arg, type=ast.unparse(arg.annotation)))
    return fn.name, parameters, ast.unparse(fn.returns), errors
