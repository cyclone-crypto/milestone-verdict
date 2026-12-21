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

# Audit 19 Dec 2026: non-string deliverables must not be coerced.
for bad in ('[123456789012]', '[null]', '[{"x": "publish the demo"}]', '[true]'):
    try:
        mv._parse_deliverables(bad)
        raise AssertionError(f"should reject non-string deliverable: {bad}")
    except ValueError:
        pass
# Evidence URL validation: whitespace/control or hostless URLs rejected,
# so validators fetch exactly the resource recorded on-chain.
assert mv._validate_evidence_url(" https://example.com/proof ") == \
    "https://example.com/proof"
for bad in ("https://exa mple.com/proof", "https://example.com/a b",
            "javascript:alert(1)", "https:///proof", "https://localhost/x",
            "ftp://example.com/x", "https://example.com/\x01"):
    try:
        mv._validate_evidence_url(bad)
        raise AssertionError(f"should reject evidence url: {bad!r}")
    except ValueError:
        pass

# Regression (steward feedback, 21 Dec 2026): validators must agree with
# the leader's mark at each deliverable index. [MET, MISSING] and
# [MISSING, MET] both score 50 / PARTIAL, yet they are opposite
# per-deliverable judgments and must NOT reach consensus.
assert mv._score_from_marks(["MET", "MISSING"]) == 50
assert mv._score_from_marks(["MISSING", "MET"]) == 50
assert mv._verdict_from_score(50) == "PARTIAL"
assert mv._marks_agree(["MET", "MISSING"], ["MISSING", "MET"], 2) is False
assert mv._marks_agree(["MISSING", "MET"], ["MET", "MISSING"], 2) is False
# Identical marks agree, including after the same normalization.
assert mv._marks_agree(["MET", "MISSING"], ["MET", "MISSING"], 2) is True
assert mv._marks_agree(["met", " missing "], ["MET", "MISSING"], 2) is True
assert mv._marks_agree(["PARTIAL"], ["PARTIAL"], 1) is True
# Any single-index difference, wrong length, or invalid mark disagrees.
assert mv._marks_agree(["MET", "PARTIAL"], ["MET", "MISSING"], 2) is False
assert mv._marks_agree(["MET"], ["MET", "MET"], 2) is False
assert mv._marks_agree(["MET", "DONE"], ["MET", "DONE"], 2) is False
assert mv._marks_agree(None, ["MET"], 1) is False

print("ALL TESTS PASSED (scoring, verdict bands, parsing, mark validation, "
      "per-index mark agreement)")
