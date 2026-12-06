import json
import re
from pathlib import Path

INPUT_FILE = Path(
    r"C:\CodeForge\reports\repository_intelligence.json"
)

OUTPUT_FILE = Path(
    r"C:\CodeForge\reports\module_mapping.json"
)

IGNORED_IDENTIFIERS = {
    "self",
    "cls",
    "test",
    "tests",
    "click",
    "py",
    "init",
}

def load_intelligence():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            "Repository intelligence file not found."
        )

    return json.loads(
        INPUT_FILE.read_text(encoding="utf-8")
    )

def tokenize(text: str) -> set[str]:

    text = text.replace("\\", "/")
    text = text.replace(".py", "")
    text = text.replace("/", " ")
    text = text.replace("_", " ")
    text = text.replace("-", " ")

    tokens = re.findall(
        r"[a-zA-Z][a-zA-Z0-9]*",
        text,
    )

    return {
        token.lower()
        for token in tokens
        if token.lower() not in IGNORED_IDENTIFIERS
    }

def collect_identifiers(file_info):

    identifiers = set()

    identifiers.update(file_info["functions"])
    identifiers.update(file_info["test_functions"])

    for class_info in file_info["classes"]:

        identifiers.add(class_info["name"])

        identifiers.update(
            class_info["methods"]
        )

    return identifiers

def collect_import_tokens(file_info):

    tokens = set()

    for imported_module in file_info["imports"]:
        tokens.update(
            tokenize(imported_module)
        )

    return tokens

def calculate_match(source, test):

    source_identifiers = collect_identifiers(source)
    test_identifiers = collect_identifiers(test)

    source_import_tokens = collect_import_tokens(source)
    test_import_tokens = collect_import_tokens(test)

    source_path_tokens = tokenize(source["path"])
    test_path_tokens = tokenize(test["path"])

    evidence = []
    score = 0

    # Exact identifier overlap
    shared_identifiers = (
        source_identifiers & test_identifiers
    )

    if shared_identifiers:

        score += min(
            len(shared_identifiers) * 2,
            10,
        )

        evidence.append({
            "type": "shared_identifiers",
            "details": sorted(shared_identifiers),
        })

    # Import token overlap
    shared_import_tokens = (
        source_import_tokens & test_import_tokens
    )

    if shared_import_tokens:

        score += min(
            len(shared_import_tokens),
            5,
        )

        evidence.append({
            "type": "shared_import_tokens",
            "details": sorted(shared_import_tokens),
        })

    # Filename/path token overlap
    shared_path_tokens = (
        source_path_tokens & test_path_tokens
    )

    meaningful_path_tokens = {
        token for token in shared_path_tokens
        if token not in {
            "src",
            "tests",
            "test",
        }
    }

    if meaningful_path_tokens:

        score += min(
            len(meaningful_path_tokens),
            3,
        )

        evidence.append({
            "type": "shared_path_tokens",
            "details": sorted(meaningful_path_tokens),
        })

    return score, evidence

def classify_confidence(score):

    if score >= 8:
        return "high"

    if score >= 4:
        return "medium"

    if score >= 2:
        return "low"

    return "none"

def build_module_mapping(data):

    files = data["files"]

    source_files = [
        file for file in files
        if not file["path"].startswith("tests/")
        and not file["path"].startswith("test")
    ]

    test_files = [
        file for file in files
        if file["path"].startswith("tests/")
        or file["path"].startswith("test")
    ]

    mappings = []

    for source in source_files:

        possible_tests = []

        for test in test_files:

            score, evidence = calculate_match(
                source,
                test,
            )

            if score < 2:
                continue

            possible_tests.append({
                "test_file": test["path"],
                "match_score": score,
                "confidence": classify_confidence(score),
                "evidence": evidence,
            })

        possible_tests.sort(
            key=lambda item: item["match_score"],
            reverse=True,
        )

        mappings.append({

            "source_file": source["path"],

            "functions": source["functions"],

            "classes": [
                class_info["name"]
                for class_info in source["classes"]
            ],

            "possible_test_files": possible_tests[:10],
        })

    return {

        "repository": data["repository"],

        "module_count": len(source_files),

        "test_file_count": len(test_files),

        "mapping_method": (
            "identifier, import-token and path-token evidence"
        ),

        "mappings": mappings,
    }

def main():

    data = load_intelligence()

    mapping = build_module_mapping(data)

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    OUTPUT_FILE.write_text(
        json.dumps(mapping, indent=2),
        encoding="utf-8",
    )

    print("Evidence-based module mapping generated!")

    print(
        f"Source modules: {mapping['module_count']}"
    )

    print(
        f"Test files: {mapping['test_file_count']}"
    )

    print(
        f"Mappings: {len(mapping['mappings'])}"
    )

    print(
        f"\nSaved to: {OUTPUT_FILE}"
    )

if __name__ == "__main__":
    main()