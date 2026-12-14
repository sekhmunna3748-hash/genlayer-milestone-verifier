"""Unit tests for the verdict rules used by contract validators.

The GenLayer module only exists inside GenVM, so a minimal stub is
installed before importing the contract. Run with: python tests/test_verdict_rules.py
"""

import importlib.util
import pathlib
import sys
import types


def _identity(fn):
    return fn


genlayer = types.ModuleType("genlayer")
gl = types.SimpleNamespace(
    Contract=object,
    public=types.SimpleNamespace(write=_identity, view=_identity),
    vm=types.SimpleNamespace(UserError=Exception, Return=object),
    message=types.SimpleNamespace(sender_address="0x0"),
    nondet=types.SimpleNamespace(exec_prompt=lambda *a, **k: {}),
)
genlayer.gl = gl
genlayer.Address = str
genlayer.u256 = int
genlayer.__all__ = ["gl", "Address", "u256"]
sys.modules["genlayer"] = genlayer

path = pathlib.Path(__file__).resolve().parents[1] / "contracts" / "milestone_verifier.py"
spec = importlib.util.spec_from_file_location("milestone_verifier", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
validate = module.validate_verdict

REASON = "The evidence covers the stated acceptance criteria."


def test_valid_verdicts():
    assert validate({"verdict": "APPROVED", "score": 70, "reason": REASON})
    assert validate({"verdict": "APPROVED", "score": 100, "reason": REASON})
    assert validate({"verdict": "NEEDS_MORE_EVIDENCE", "score": 50, "reason": REASON})
    assert validate({"verdict": "NEEDS_MORE_EVIDENCE", "score": 69, "reason": REASON})
    assert validate({"verdict": "REJECTED", "score": 0, "reason": REASON})
    assert validate({"verdict": "REJECTED", "score": 49, "reason": REASON})


def test_inconsistent_bands_are_rejected():
    assert not validate({"verdict": "APPROVED", "score": 69, "reason": REASON})
    assert not validate({"verdict": "REJECTED", "score": 50, "reason": REASON})
    assert not validate({"verdict": "NEEDS_MORE_EVIDENCE", "score": 70, "reason": REASON})


def test_malformed_verdicts_are_rejected():
    assert not validate(None)
    assert not validate({"verdict": "MAYBE", "score": 80, "reason": REASON})
    assert not validate({"verdict": "APPROVED", "score": True, "reason": REASON})
    assert not validate({"verdict": "APPROVED", "score": 101, "reason": REASON})
    assert not validate({"verdict": "APPROVED", "score": 90, "reason": "ok"})


if __name__ == "__main__":
    test_valid_verdicts()
    test_inconsistent_bands_are_rejected()
    test_malformed_verdicts_are_rejected()
    print("All verdict-rule tests passed.")
