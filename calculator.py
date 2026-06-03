from __future__ import annotations

import ast
import operator
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Modern Calculator")

STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def eval_node(node: ast.AST) -> float | int:
    if isinstance(node, ast.Expression):
        return eval_node(node.body)

    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Only numeric values are allowed.")

    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in ALLOWED_OPERATORS:
            raise ValueError("Operator not allowed.")
        left = eval_node(node.left)
        right = eval_node(node.right)
        return ALLOWED_OPERATORS[op_type](left, right)

    if isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in ALLOWED_OPERATORS:
            raise ValueError("Operator not allowed.")
        operand = eval_node(node.operand)
        return ALLOWED_OPERATORS[op_type](operand)

    raise ValueError("Unsupported expression.")


def calculate_expression(expression: str) -> float | int:
    expression = expression.strip()
    if not expression:
        raise ValueError("Expression is required.")

    tree = ast.parse(expression, mode="eval")
    return eval_node(tree)


@app.get("/")
def home() -> RedirectResponse:
    return RedirectResponse(url="/static/index1.html")


@app.get("/api/calc")
def calc(expr: str = Query(..., min_length=1, description="Math expression to evaluate")) -> dict[str, object]:
    try:
        result = calculate_expression(expr)
        return {"expression": expr, "result": result}
    except ZeroDivisionError:
        raise HTTPException(status_code=400, detail="Division by zero is not allowed.")
    except (SyntaxError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
