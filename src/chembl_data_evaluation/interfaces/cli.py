"""Bootstrap CLI; no live source actions at this stage."""

import argparse


def main() -> int:
    """Expose command help without connecting to production."""
    parser = argparse.ArgumentParser(
        prog="chembl-data-evaluation",
        description="ASSAY bootstrap; no publishing or live evaluation configured.",
    )
    parser.parse_args()
    return 0
