"""Harbor's per-development verifier. Formal scores come from the match coordinator."""
import json
from pathlib import Path

out = Path("/logs/verifier")
out.mkdir(parents=True, exist_ok=True)
record = {"development_complete": 1}
(out / "reward.json").write_text(json.dumps(record) + "\n")
