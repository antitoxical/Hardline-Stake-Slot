import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CONTRACT = json.loads((ROOT / "contracts" / "stake-rgs-v1.json").read_text())


def test_rgs_contract_preserves_transaction_safety():
    assert CONTRACT["amounts"]["representation"] == "integer-minor-units"
    assert CONTRACT["operations"]["play"]["retry"] == "reconcile-before-retry"
    assert CONTRACT["operations"]["checkpoint"]["retry"] == "ordered-idempotent"

    invariants = CONTRACT["invariants"]
    assert invariants["singleInFlightPlay"]
    assert invariants["newPlayBlockedDuringActiveRound"]
    assert invariants["checkpointMonotonic"]
    assert invariants["checkpointAwaited"]
    assert invariants["balanceOnlyFromRgs"]
    assert invariants["blindPlayRetryForbidden"]
    assert invariants["serverSeedInPackageForbidden"]
