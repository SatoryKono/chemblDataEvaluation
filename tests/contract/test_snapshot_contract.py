import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_snapshot_v0_requires_a_pinned_identity() -> None:
    schema = json.loads((ROOT / "contracts/source-snapshot.v0.schema.json").read_text())
    assert schema["type"] == "object"
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == {
        "source_table_uuid",
        "source_delta_version",
        "release",
    }
    assert schema["properties"]["source_table_uuid"]["format"] == "uuid"
    assert schema["properties"]["source_delta_version"] == {"type": "integer", "minimum": 0}
    assert schema["properties"]["release"]["const"] == "37"
