"""The sealed test. Freeze the rules, save the prediction, then open the unseen period one time."""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from . import data
from .settings import MAIN, SEALED_PERIOD

ROOT = Path(__file__).resolve().parent.parent
SEAL, RESULT = ROOT / "SEAL.json", ROOT / "SEALED_RESULT.json"
RULE_FILES = ("settings.py", "factors.py", "backtest.py", "experiments.py")
PREDICTION = [
    "The worst drop is smaller than the worst drop of buy-and-hold.",
    "The worst drop is smaller than in 90% of the runs with shuffled votes.",
    "The profit per year is lower than the profit of buy-and-hold.",
]


def code_hash() -> str:
    code = b"".join((ROOT / "fivevotes" / f).read_bytes() for f in RULE_FILES)
    return hashlib.sha256(code).hexdigest()[:16]


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def freeze() -> None:
    if RESULT.exists():
        raise SystemExit("The seal is already open. The rules cannot be frozen again.")
    seal = {
        "frozen_at": now(),
        "settings": MAIN.fingerprint(),
        "code": code_hash(),
        "period": SEALED_PERIOD,
        "prediction": PREDICTION,
    }
    SEAL.write_text(json.dumps(seal, indent=2) + "\n")
    print("Frozen. Commit SEAL.json and push it before you open the seal.")


def open_seal() -> dict:
    """Return the first result. If the rules changed after the freeze, refuse."""
    if not SEAL.exists():
        raise SystemExit("Freeze the rules first: python -m fivevotes freeze")
    seal = json.loads(SEAL.read_text())
    if (seal["code"], seal["settings"]) != (code_hash(), MAIN.fingerprint()):
        raise SystemExit(
            "The rules changed after the freeze, so this is not a blind test. Refused."
        )
    data.fetch(SEALED_PERIOD[1])
    from .report import study  # here, because report also reads the seal

    result = study(SEALED_PERIOD, note="SEALED")
    if RESULT.exists():
        first = json.loads(RESULT.read_text())
        # Yahoo rounds each download a little differently, so a small difference is normal.
        same = abs(first["main"]["total"] - result["main"]["total"]) < 0.02
        print(f"The seal was opened at {first['opened_at']}. This is a repeat.")
        print(f"The result is {'the same' if same else 'DIFFERENT'}.")
        return first
    result = {"opened_at": now(), **result}
    RESULT.write_text(json.dumps(result, indent=1) + "\n")
    return result
