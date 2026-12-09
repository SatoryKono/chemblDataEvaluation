import ast
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "src" / "chembl_data_evaluation"


def violations(paths: list[str]) -> set[str]:
    allowed_files = set((ROOT / ".github/root-allowlist.txt").read_text().splitlines())
    catalog = json.loads((ROOT / "configs/quality/repo_structure_catalog.json").read_text())
    allowed_dirs = set(catalog["approved_roots"])
    bad = set()
    for path in paths:
        first, separator, tail = path.partition("/")
        if (not separator and first not in allowed_files) or (
            separator and first not in allowed_dirs
        ):
            bad.add(path)
        if first == "src" and not tail.startswith("chembl_data_evaluation/"):
            bad.add(path)
        if path.endswith(".py") and not re.fullmatch(
            r"(?:__[a-z]+__|[a-z][a-z0-9_]*)\.py", Path(path).name
        ):
            bad.add(path)
    return bad


def test_tracked_paths() -> None:
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    assert not violations([p for p in tracked.decode().split("\0") if p])


def test_rejects_bad_root_and_paths() -> None:
    paths = ["dump.xlsx", "misc/item.txt", "src/other/module.py", "tests/TestBad.py"]
    assert violations(paths) == set(paths)


ALLOWED_SUFFIXES = {
    "domain": {"Port", "Protocol", "ABC", "Schema", "ValueObject"},
    "application": {"Service", "Runner", "Coordinator", "Handler"},
    "infrastructure": {"Adapter", "Client", "Factory", "Reader", "Writer"},
    "composition": {"Factory", "Builder", "Module", "Registry"},
    "interfaces": {"Command", "Handler", "Adapter", "Registry"},
}
ALL_SUFFIXES = set().union(*ALLOWED_SUFFIXES.values())
DOMAIN_IMPORTS = {"__future__", "collections", "dataclasses", "decimal", "enum", "typing"}


def wrong_suffix(layer: str, name: str) -> bool:
    return any(name.endswith(s) and s not in ALLOWED_SUFFIXES[layer] for s in ALL_SUFFIXES)


def forbidden_domain_imports(tree: ast.AST) -> set[str]:
    result = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [item.name for item in node.names]
        elif isinstance(node, ast.ImportFrom) and not node.level:
            names = [node.module or ""]
        else:
            continue
        for name in names:
            if name.split(".")[0] not in DOMAIN_IMPORTS and not (
                name == "chembl_data_evaluation.domain"
                or name.startswith("chembl_data_evaluation.domain.")
            ):
                result.add(name)
    return result


def test_domain_guard_rejects_external_adapter_and_wrong_suffix() -> None:
    assert forbidden_domain_imports(ast.parse("from deltalake import DeltaTable")) == {"deltalake"}
    assert wrong_suffix("domain", "AssayAdapter")


def test_application_source_policies() -> None:
    for layer in ALLOWED_SUFFIXES:
        for path in (PACKAGE / layer).rglob("*.py"):
            tree = ast.parse(path.read_text())
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    assert not wrong_suffix(layer, node.name), (path, node.name)
                if isinstance(node, ast.ImportFrom) and layer != "domain":
                    assert not (node.module or "").startswith(
                        "chembl_data_evaluation.domain.ports."
                    ), path
            if layer == "domain":
                assert not forbidden_domain_imports(tree), path
                for node in ast.walk(tree):
                    if isinstance(node, ast.Call):
                        if isinstance(node.func, ast.Name):
                            assert node.func.id not in {"open", "hash", "__import__"}, path
                        if isinstance(node.func, ast.Attribute):
                            assert node.func.attr not in {"now", "utcnow", "uuid4"}, path
