
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / "repos" / "click"

INPUT_FILE = ROOT / "reports" / "selected_tasks.json"
OUTPUT_FILE = ROOT / "reports" / "novelty_report.json"


STOP_WORDS = {
    "the", "and", "for", "with", "from", "that",
    "this", "into", "when", "where", "which",
    "their", "they", "them", "will", "would",
    "should", "could", "have", "been", "new",
    "feature", "support", "enable", "allow",
    "click", "add", "using", "output",
}


def load_tasks():

    data = json.loads(
        INPUT_FILE.read_text(encoding="utf-8")
    )

    return data["selected_proposals"]


def extract_title_keywords(title):

    words = re.findall(
        r"[a-zA-Z][a-zA-Z0-9]*",
        title.lower()
    )

    return sorted({
        word for word in words
        if len(word) >= 4 and word not in STOP_WORDS
    })


def classify_file(path):

    parts = path.parts

    if "tests" in parts or any(
        part.startswith("test_") for part in parts
    ):
        return "tests"

    if "docs" in parts:
        return "documentation"

    if path.suffix == ".py":
        return "source"

    return "other"


def scan_repository(keywords):

    results = []

    allowed_extensions = {
        ".py", ".rst", ".md", ".txt"
    }

    excluded_dirs = {
        ".git", ".venv", "__pycache__",
        "build", "dist",
    }

    for path in REPO.rglob("*"):

        if not path.is_file():
            continue

        if path.suffix.lower() not in allowed_extensions:
            continue

        if any(
            part in excluded_dirs
            for part in path.parts
        ):
            continue

        try:
            lines = path.read_text(
                encoding="utf-8"
            ).splitlines()

        except (UnicodeDecodeError, OSError):
            continue

        for line_number, line in enumerate(
            lines, start=1
        ):

            line_lower = line.lower()

            matched = [
                word for word in keywords
                if re.search(
                    r"(?<!\w)" + re.escape(word) + r"(?!\w)",
                    line_lower,
                )
            ]

            # Require at least two title keywords.
            if len(matched) < 2:
                continue

            results.append({
                "file": str(path.relative_to(REPO)),
                "category": classify_file(path),
                "line": line_number,
                "matched_keywords": matched,
                "snippet": line.strip()[:250],
            })

    return results


def check_task(proposal):

    title = proposal.get("title", "")

    keywords = extract_title_keywords(title)

    matches = scan_repository(keywords)

    summary = {
        "source": 0,
        "tests": 0,
        "documentation": 0,
        "other": 0,
    }

    for match in matches:
        summary[match["category"]] += 1

    return {
        "title": title,
        "source_module": proposal.get("source_module"),
        "title_keywords": keywords,
        "total_matching_lines": len(matches),
        "category_summary": summary,
        "evidence": matches[:30],
        "novelty_status": "requires_manual_review",
        "warning": (
            "Keyword overlap is not proof of implementation. "
            "Review actual code behavior before deciding novelty."
        ),
    }


def main():

    tasks = load_tasks()

    print("Starting improved novelty scan...")

    reports = []

    for index, task in enumerate(tasks, start=1):

        print(
            f"\nChecking {index}/{len(tasks)}: "
            f"{task.get('title')}"
        )

        report = check_task(task)
        reports.append(report)

        print(
            "Matching lines:",
            report["total_matching_lines"]
        )

        print(
            "Source:",
            report["category_summary"]["source"],
            "| Tests:",
            report["category_summary"]["tests"],
            "| Docs:",
            report["category_summary"]["documentation"],
        )

    result = {
        "repository": "pallets/click",
        "base_commit": (
            "08b803cf32ceb2ae6a772c62d5da42757a897d44"
        ),
        "total_tasks_checked": len(reports),
        "reports": reports,
        "conclusion": (
            "This is a targeted keyword evidence scan, "
            "not an automated proof of novelty."
        ),
    }

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_FILE.write_text(
        json.dumps(result, indent=2),
        encoding="utf-8"
    )

    print("\nImproved novelty scan completed!")
    print("Tasks checked:", len(reports))
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
