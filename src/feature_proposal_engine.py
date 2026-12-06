
import ast
import json
from pathlib import Path


REPO_PATH = Path(r"C:\CodeForge\repos\click")

MAPPING_FILE = Path(
    r"C:\CodeForge\reports\module_mapping.json"
)

OUTPUT_FILE = Path(
    r"C:\CodeForge\reports\feature_proposals.json"
)


def load_json(path):
    if not path.exists():
        raise FileNotFoundError(
            f"Required file not found: {path}"
        )

    return json.loads(path.read_text(encoding="utf-8"))


def extract_methods(file_path, mapping):
    source_file = REPO_PATH / file_path

    if not source_file.exists():
        return []

    source = source_file.read_text(encoding="utf-8")
    tree = ast.parse(source)

    module_mapping = next(
        (
            item for item in mapping["mappings"]
            if item["source_file"] == file_path
        ),
        {},
    )

    possible_tests = [
        item["test_file"]
        for item in module_mapping.get(
            "possible_test_files", []
        )
    ]

    results = []

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue

        # Keep methods and public functions for inspection.
        if node.name.startswith("_"):
            continue

        docstring = ast.get_docstring(node)

        results.append({
            "name": node.name,
            "line": node.lineno,
            "parameters": [
                arg.arg for arg in node.args.args
                if arg.arg not in {"self", "cls"}
            ],
            "docstring": docstring,
            "is_async": isinstance(
                node, ast.AsyncFunctionDef
            ),
            "possible_related_tests": possible_tests,
            "evidence_status": "requires_manual_review",
        })

    return results


def generate_evidence_inventory(mapping):

    proposals = []

    for module in mapping["mappings"]:
        file_path = module["source_file"]

        if not file_path.startswith("src/click/"):
            continue

        methods = extract_methods(
            file_path,
            mapping,
        )

        if not methods:
            continue

        proposals.append({
            "target_module": file_path,
            "existing_behavior_evidence": methods,
            "proposal_status": "not_yet_generated",
        })

    return proposals


def main():

    mapping = load_json(MAPPING_FILE)

    inventory = generate_evidence_inventory(mapping)

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    OUTPUT_FILE.write_text(
        json.dumps(inventory, indent=2),
        encoding="utf-8",
    )

    total_methods = sum(
        len(item["existing_behavior_evidence"])
        for item in inventory
    )

    print("Feature proposal evidence inventory created!")
    print(f"Modules inspected: {len(inventory)}")
    print(f"Methods inspected: {total_methods}")
    print("No feature proposals have been approved yet.")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
