from pathlib import Path

import pyarrow as pa
from deltalake import DeltaTable, write_deltalake


def test_pinned_version_is_read_while_later_version_exists(tmp_path: Path) -> None:
    uri = str(tmp_path / "synthetic_source")
    write_deltalake(uri, pa.table({"assay_id": ["SYNTH-1"]}))
    version_zero = DeltaTable(uri, version=0)
    write_deltalake(uri, pa.table({"assay_id": ["SYNTH-2"]}), mode="append")
    assert version_zero.to_pyarrow_table()["assay_id"].to_pylist() == ["SYNTH-1"]
    assert DeltaTable(uri).version() == 1
