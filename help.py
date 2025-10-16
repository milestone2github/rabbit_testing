#!/usr/bin/env python3
# -*- coding: utf-8 -*-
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
    python3 sci_calculator.py
"""

import ast
import math
import operator

class CalculatorError(Exception):
    pass

class ScientificCalculator:
    def __init__(self):
        self.mode = 'rad'
        self.last_ans = 0.0
        self.memory = 0.0
        self._build_env()

    def set_mode(self, mode: str):
        mode = mode.lower()
        if mode not in ('deg', 'rad'):
            raise CalculatorError("Mode must be 'deg' or 'rad'.")
        self.mode = mode
        self._build_env()

    def evaluate(self, expr: str):
        expr = expr.replace('^', '**').replace('×', '*').replace('÷', '/')
        try:
            tree = ast.parse(expr, mode='eval')
            return self._eval_ast(tree.body)
        except Exception as e:
            raise CalculatorError(f"Invalid expression: {e}")

    def _build_env(self):
        def _to_angle(x): return math.radians(x) if self.mode == 'deg' else x
        def _from_angle(x): return math.degrees(x) if self.mode == 'deg' else x

        def sin(x): return math.sin(_to_angle(x))
        def cos(x): return math.cos(_to_angle(x))
        def tan(x): return math.tan(_to_angle(x))
        def asin(x): return _from_angle(math.asin(x))
        def acos(x): return _from_angle(math.acos(x))
        def atan(x): return _from_angle(math.atan(x))

        def sinh(x): return math.sinh(_to_angle(x))
        def cosh(x): return math.cosh(_to_angle(x))
        def tanh(x): return math.tanh(_to_angle(x))
        def asinh(x): return _from_angle(math.asinh(x))
        def acosh(x): return _from_angle(math.acosh(x))
        def atanh(x): return _from_angle(math.atanh(x))

        def ln(x): return math.log(x)
        def log10(x): return math.log10(x)
        def log(x, base=math.e): return math.log(x, base)
        def cbrt(x): return math.copysign(abs(x)**(1/3), x)
        def nth_root(x, n): return math.copysign(abs(x)**(1/float(n)), x)

        def fact(n): return math.factorial(int(n))
        def nCr(n, r): return math.comb(int(n), int(r))
        def nPr(n, r): return math.perm(int(n), int(r))

        def ms(): self.memory = self.last_ans; return self.memory
        def mr(): return self.memory
        def mc(): self.memory = 0; return self.memory
        def m_add(x=0): self.memory += x; return self.memory
        def m_sub(x=0): self.memory -= x; return self.memory

        self.env = {
            'pi': math.pi, 'e': math.e, 'tau': math.tau, 'inf': math.inf,
            'ans': lambda: self.last_ans,
            'sin': sin, 'cos': cos, 'tan': tan,
            'asin': asin, 'acos': acos, 'atan': atan,
            'sinh': sinh, 'cosh': cosh, 'tanh': tanh,
            'asinh': asinh, 'acosh': acosh, 'atanh': atanh,
            'ln': ln, 'log10': log10, 'log': log, 'sqrt': math.sqrt, 'cbrt': cbrt, 'nth_root': nth_root,
            'fact': fact, 'nCr': nCr, 'nPr': nPr,
            'abs': abs, 'round': round, 'floor': math.floor, 'ceil': math.ceil,
            'ms': ms, 'mr': mr, 'mc': mc, 'm+': m_add, 'm-': m_sub
        }

        self.bin_ops = {
            ast.Add: operator.add, ast.Sub: operator.sub,
            ast.Mult: operator.mul, ast.Div: operator.truediv,
            ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
            ast.Pow: operator.pow,
        }
        self.unary_ops = {ast.UAdd: operator.pos, ast.USub: operator.neg}

    def _eval_ast(self, node):
        if isinstance(node, ast.Constant): return float(node.value)
        if isinstance(node, ast.BinOp):
            left = self._eval_ast(node.left); right = self._eval_ast(node.right)
            return self.bin_ops[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp):
            return self.unary_ops[type(node.op)](self._eval_ast(node.operand))
        if isinstance(node, ast.Call):
            func_name = node.func.id
            if func_name not in self.env: raise CalculatorError(f"Unknown function: {func_name}")
            args = [self._eval_ast(a) for a in node.args]
            result = self.env[func_name](*args)
            if isinstance(result, (int, float)): self.last_ans = result
            return result
        if isinstance(node, ast.Name):
            val = self.env[node.id]
            return float(val()) if callable(val) else float(val)
        raise CalculatorError("Invalid syntax")

def repl():
    calc = ScientificCalculator()
    print("Scientific Calculator — type :help for commands.")
    while True:
        try:
            raw = input(f"[{calc.mode}] > ").strip()
            if not raw: continue
            if raw.startswith(':'):
                cmd = raw[1:].lower()
                if cmd == 'quit': break
                elif cmd in ('deg', 'rad'): calc.set_mode(cmd); print(f"Mode: {cmd}")
                elif cmd == 'help':
                    print(":deg / :rad to switch mode, :quit to exit")
                else:
                    print("Unknown command.")
                continue
            if raw in ('ms', 'mr', 'mc'): print(calc.env[raw]()); continue
            if raw.startswith('m+') or raw.startswith('m-'):
                op = 'm+' if raw.startswith('m+') else 'm-'
                val = float(raw[2:].strip() or 0)
                print(calc.env[op](val)); continue
            result = calc.evaluate(raw)
            print(result)
        except CalculatorError as ce:
            print("Error:", ce)
        except (EOFError, KeyboardInterrupt):
            print("\nExiting...")
            break

if __name__ == "__main__":
    repl()
