"changes 5"
"""
Scientific Calculator (CLI)
--------------------------------
A safe, extensible scientific calculator you can run in the terminal.

Features:
- Safe expression evaluator (AST-based, no builtins)
- Basic ops: +, -, *, /, //, %, ** (also supports ^ as power)
- Trig & inverse trig in degree or radian mode
- Hyperbolic functions
- Logs: ln (natural), log10, log(x, base)
- Roots: sqrt, cbrt, nth_root(x, n)
- Combinatorics: fact, nCr, nPr
- Constants: pi, e, tau, inf
- Memory register: ms, mr, mc, m+, m-, and last answer "ans"
- Commands: :help, :deg, :rad, :mode, :const, :mem, :quit

Usage:
    python3 help.py
"""

    return env


def evaluate_expression(expr: str, state: Dict[str, Any]) -> Any:
    """Parse and evaluate a mathematical expression safely."""
    expr = sanitize_expression(expr)
    try:
        tree = ast.parse(expr, mode="eval")
        result = _eval_ast(tree.body, state)
        if isinstance(result, (int, float)):
            state["last_ans"] = float(result)
        return result
    except Exception as err:  # noqa: BLE001 - wrap any parsing/runtime issues
        raise CalculatorError(f"Invalid expression: {err}") from None


def _eval_ast(node: ast.AST, state: Dict[str, Any]) -> Any:
    """Recursively evaluate supported AST nodes."""
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return float(node.value)
        raise CalculatorError("Only numeric constants are allowed.")

    if isinstance(node, ast.BinOp):
        op = BIN_OPS.get(type(node.op))
        if not op:
            raise CalculatorError("Unsupported operator.")
        left = _eval_ast(node.left, state)
        right = _eval_ast(node.right, state)
        return op(left, right)

    if isinstance(node, ast.UnaryOp):
        op = UNARY_OPS.get(type(node.op))
        if not op:
            raise CalculatorError("Unsupported unary operator.")
        return op(_eval_ast(node.operand, state))

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name):
            raise CalculatorError("Invalid function call.")
        func_name = node.func.id
        env = state["env"]
        if func_name not in env:
            raise CalculatorError(f"Unknown function: {func_name}")
        if node.keywords:
            raise CalculatorError("Keyword arguments are not supported.")
        args = [_eval_ast(arg, state) for arg in node.args]
        result = env[func_name](*args)
        if isinstance(result, (int, float)):
            state["last_ans"] = float(result)
        return result

    if isinstance(node, ast.Name):
        env = state["env"]
        if node.id not in env:
            raise CalculatorError(f"Unknown identifier: {node.id}")
        value = env[node.id]
        if callable(value):
            result = value()
            if isinstance(result, (int, float)):
                state["last_ans"] = float(result)
            return float(result)
        return float(value)

    raise CalculatorError("Invalid syntax.")


def repl() -> None:
    """Interactive read-eval-print loop."""
    state = create_state()
    print("Scientific Calculator - type :help for commands.")
    while True:
        try:
            raw = input(f"[{state['mode']}] > ").strip()
            if not raw:
                continue
            if raw.startswith(":"):
                cmd = raw[1:].lower()
                if cmd == "quit":
                    break
                if cmd in ("deg", "rad"):
                    set_mode(state, cmd)
                    print(f"Mode: {cmd}")
                elif cmd == "help":
                    print(":deg / :rad to switch mode, :quit to exit")
                elif cmd == "mode":
                    print(f"Mode: {state['mode']}")
                else:
                    print("Unknown command.")
                continue
            if raw in {"ms", "mr", "mc"}:
                print(state["env"][raw]())
                continue
            if raw.startswith("m+") or raw.startswith("m-"):
                op = "m+" if raw.startswith("m+") else "m-"
                value_str = raw[2:].strip()
                value = float(value_str) if value_str else 0.0
                print(state["env"][op](value))
                continue
            result = evaluate_expression(raw, state)
            print(result)
        except CalculatorError as err:
            print("Error:", err)
        except (EOFError, KeyboardInterrupt):
            print("\nExiting...")
            break


if __name__ == "__main__":
    repl()
