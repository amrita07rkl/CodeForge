import json
from pathlib import Path


ANALYSIS_FILE = Path(
    r"C:\CodeForge\reports\repository_analysis.json"
)

OUTPUT_FILE = Path(
    r"C:\CodeForge\reports\feature_candidates.json"
)


def load_analysis():

    if not ANALYSIS_FILE.exists():
        raise FileNotFoundError(
            "Repository analysis report not found."
        )

    return json.loads(
        ANALYSIS_FILE.read_text(
            encoding="utf-8"
        )
    )


def extract_function_candidates(file_info):

    candidates = []

    for function in file_info.get("functions", []):

        docstring = function.get("docstring")

        candidates.append({

            "candidate_type": "function",

            "target": function["name"],

            "line": function.get("line"),

            "parameters": function.get(
                "parameters", []
            ),

            "description": docstring,

            "decorators": function.get(
                "decorators", []
            ),

            "is_async": function.get(
                "is_async", False
            ),

            "evidence_quality": (
                "documented"
                if docstring
                else "undocumented"
            ),

        })

    return candidates


def extract_class_candidates(file_info):

    candidates = []

    for class_info in file_info.get("classes", []):

        candidates.append({

            "candidate_type": "class",

            "target": class_info["name"],

            "line": class_info.get("line"),

            "description": class_info.get(
                "docstring"
            ),

            "methods": class_info.get(
                "methods", []
            ),

            "evidence_quality": (
                "documented"
                if class_info.get("docstring")
                else "undocumented"
            ),

        })

    return candidates


def mine_repository(data):

    results = []

    for file_path in data.get(
        "python_files", []
    ):

        # Skip test files.
        if file_path.startswith("tests/"):
            continue

        file_info = next(
            (
                item
                for item in data.get(
                    "file_analysis", []
                )
                if item["path"] == file_path
            ),
            None,
        )

        if file_info is None:
            continue

        functions = extract_function_candidates(
            file_info
        )

        classes = extract_class_candidates(
            file_info
        )

        if not functions and not classes:
            continue

        results.append({

            "module": file_path,

            "module_docstring": file_info.get(
                "module_docstring"
            ),

            "functions": functions,

            "classes": classes,

            "candidate_count": (
                len(functions) + len(classes)
            ),

        })

    return results


def main():

    data = load_analysis()

    candidates = mine_repository(data)

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_FILE.write_text(
        json.dumps(
            candidates,
            indent=2
        ),
        encoding="utf-8"
    )

    total_functions = sum(
        len(item["functions"])
        for item in candidates
    )

    total_classes = sum(
        len(item["classes"])
        for item in candidates
    )

    documented_functions = sum(
        1
        for module in candidates
        for function in module["functions"]
        if function["description"]
    )

    documented_classes = sum(
        1
        for module in candidates
        for class_info in module["classes"]
        if class_info["description"]
    )

    print("Repository-aware mining complete!")

    print(
        f"Modules analyzed: {len(candidates)}"
    )

    print(
        f"Functions extracted: {total_functions}"
    )

    print(
        f"Classes extracted: {total_classes}"
    )

    print(
        f"Documented functions: {documented_functions}"
    )

    print(
        f"Documented classes: {documented_classes}"
    )

    print(
        f"\nReport saved: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()