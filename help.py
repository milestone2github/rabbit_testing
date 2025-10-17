# tests/test_calculator_security.py
import pytest
from your_calculator_module import create_state, evaluate_expression, CalculatorError

@pytest.fixture
def state():
    return create_state(mode="rad")

def test_reject_attribute_access(state):
    # attribute access like ().__class__ or object.__subclasses__ should be rejected
    with pytest.raises(CalculatorError):
        evaluate_expression("().__class__.__mro__", state)

    with pytest.raises(CalculatorError):
        evaluate_expression("object.__subclasses__()", state)

def test_reject_import_and_exec_like_calls(state):
    # ensure attempts to import or call builtins that are not allowed are rejected
    malicious_examples = [
        "__import__('os').system('ls')",
        "eval('2+2')",
        "exec('print(1)')",
        "open('/etc/passwd')",
        "subprocess.run(['ls'])",
    ]
    for expr in malicious_examples:
        with pytest.raises(CalculatorError, match="Unknown function|Invalid function call|Only numeric"):
            evaluate_expression(expr, state)

def test_reject_name_nodes_not_in_env(state):
    # names not present in env should fail
    with pytest.raises(CalculatorError):
        evaluate_expression("some_unknown_identifier", state)

def test_allowed_math_expressions(state):
    # sanity check that valid math still works
    assert evaluate_expression("2 + 3 * 4", state) == 14.0
    assert pytest.approx(evaluate_expression("sin(pi/2)", state), rel=1e-12) == 1.0

def test_no_side_effects_on_rejected_input(state):
    # ensure last_ans isn't updated for rejected inputs
    state["last_ans"] = 123.0
    with pytest.raises(CalculatorError):
        evaluate_expression("__import__('os').system('echo x')", state)
    assert state["last_ans"] == 123.0
