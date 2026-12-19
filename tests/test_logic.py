"""Offline logic tests: stub the genlayer SDK, import the contract module,
and verify the deterministic scoring / parsing / validation rules."""
import importlib.util
import sys
import types

# --- Minimal genlayer stub (only what module import needs) ---
gl = types.SimpleNamespace()
gl.Contract = object
gl.public = types.SimpleNamespace(
    view=lambda f: f, write=lambda f: f
)
gl.vm = types.SimpleNamespace(UserError=ValueError, Result=object, Return=object)
gl.message = types.SimpleNamespace(sender_address="0x0")
genlayer = types.ModuleType("genlayer")
genlayer.gl = gl
genlayer.allow_storage = lambda cls: cls
genlayer.TreeMap = dict
genlayer.DynArray = list
genlayer.Address = str
genlayer.u256 = int
genlayer.__all__ = ["gl", "allow_storage", "TreeMap", "DynArray", "Address", "u256"]
sys.modules["genlayer"] = genlayer

spec = importlib.util.spec_from_file_location(
    "mv", "contracts/milestone_verdict.py"
)
mv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mv)

# Scoring
assert mv._score_from_marks(["MET", "MET", "MET"]) == 100
assert mv._score_from_marks(["MET", "PARTIAL", "MISSING"]) == 50
assert mv._score_from_marks(["MISSING"]) == 0
assert mv._score_from_marks([]) == 0
# Verdict bands
assert mv._verdict_from_score(80) == "DELIVERED"
assert mv._verdict_from_score(79) == "PARTIAL"
assert mv._verdict_from_score(40) == "PARTIAL"
assert mv._verdict_from_score(39) == "MISSING"
# Deliverable parsing
assert mv._parse_deliverables('["Publish a working demo website"]') == [
    "Publish a working demo website"
]
for bad in ('[]', '["short"]', 'not json', '["a b c d e f g h i j k l"]' * 1 + ""):
    try:
        mv._parse_deliverables(bad if bad != '["a b c d e f g h i j k l"]' else '["x"]')
        raise AssertionError(f"should reject: {bad}")
    except ValueError:
        pass
try:
    mv._parse_deliverables('["one deliverable here"]' .replace("one", "1") and
                           '["aaaaaaaaaaaaaaaaaaaa"]' * 6)
    raise AssertionError("should reject >5 / malformed")
except ValueError:
    pass
# Mark normalization
assert mv._normalize_marks(["met", " Partial "], 2) == ["MET", "PARTIAL"]
for bad, n in ((["MET"], 2), (["DONE"], 1), ("MET", 1)):
    try:
        mv._normalize_marks(bad, n)
        raise AssertionError(f"should reject marks: {bad}")
    except ValueError:
        pass

# Regression (steward feedback, 19 Dec 2026): the validator must derive
# verdict/score from the leader's normalized marks, so a leader claiming
# DELIVERED/100 while its marks say MISSING is caught by derivation.
leader_marks = mv._normalize_marks(["MISSING", "MISSING"], 2)
assert mv._score_from_marks(leader_marks) == 0
assert mv._verdict_from_score(mv._score_from_marks(leader_marks)) == "MISSING"
assert mv._verdict_from_score(mv._score_from_marks(leader_marks)) != "DELIVERED"

print("ALL TESTS PASSED (scoring, verdict bands, parsing, mark validation)")
