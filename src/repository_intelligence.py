import json
from pathlib import Path


ANALYSIS_FILE = Path(
    r"C:\CodeForge\reports\repository_analysis.json"
)

OUTPUT_FILE = Path(
    r"C:\CodeForge\reports\repository_intelligence.json"
)


def load_analysis():
    if not ANALYSIS_FILE.exists():
        raise FileNotFoundError(
            "Repository analysis file not found. "
            "Run repository_analyzer.py first."
        )

    return json.loads(
        ANALYSIS_FILE.read_text(encoding="utf-8")
    )


def build_intelligence(analysis):

    file_summaries = []

    for file_info in analysis["file_analysis"]:

        summary = {
            "path": file_info["path"],
            "module_docstring": file_info["module_docstring"],
            "imports": file_info["imports"],
            "functions": [
                function["name"]
                for function in file_info["functions"]
            ],
            "classes": [],
            "test_functions": [
                test["name"]
                for test in file_info["test_functions"]
            ],
        }

        for class_info in file_info["classes"]:

            summary["classes"].append({
                "name": class_info["name"],
                "methods": [
                    method["name"]
                    for method in class_info["methods"]
                ],
            })

        file_summaries.append(summary)

    intelligence = {
        "repository": analysis["repository"],
        "git": analysis["git"],
        "statistics": analysis["statistics"],
        "files": file_summaries,
    }

    return intelligence


def main():

    analysis = load_analysis()

    intelligence = build_intelligence(analysis)

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    OUTPUT_FILE.write_text(
        json.dumps(
            intelligence,
            indent=2,
        ),
        encoding="utf-8",
    )

    print("Repository intelligence generated!")

    print(
        json.dumps(
            intelligence["statistics"],
            indent=2,
        )
    )

    print(
        f"\nSaved to: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()