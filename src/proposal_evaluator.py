
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "reports" / "ai_feature_proposals.json"
OUTPUT_FILE = ROOT / "reports" / "evaluated_proposals.json"


BUG_FIX_WORDS = {
    "fix", "bug", "broken", "crash",
    "incorrect", "repair", "regression",
}


def load_proposals():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(INPUT_FILE)

    return json.loads(
        INPUT_FILE.read_text(encoding="utf-8")
    )


def normalize(text):

    return re.sub(
        r"[^a-z0-9]+",
        " ",
        text.lower()
    ).strip()


def evaluate_proposal(proposal):

    issues = []

    title = proposal.get("title", "")
    problem = proposal.get("problem", "")
    behavior = proposal.get("proposed_behavior", "")
    targets = proposal.get("target_symbols", [])

    full_text = normalize(
        f"{title} {problem} {behavior}"
    )

    words = set(full_text.split())

    # Check whether the proposal looks like a bug fix.
    if words & BUG_FIX_WORDS:
        issues.append("Possible bug-fix task")

    # Check whether target symbols were supplied.
    if not targets:
        issues.append("No target symbols specified")

    # Check whether the proposal has enough detail.
    if len(behavior.strip()) < 40:
        issues.append("Insufficient behavior description")

    # Check whether a testing explanation exists.
    if len(
        proposal.get("testability", "").strip()
    ) < 20:
        issues.append("Insufficient testability explanation")

    # Check required novelty declaration.
    novelty = proposal.get("novelty_status")

    if novelty != "requires_upstream_verification":
        issues.append("Unexpected novelty status")

    return {
        "title": title,
        "target_symbols": targets,
        "issues": issues,
        "rule_check_status": (
            "candidate_pass"
            if not issues
            else "needs_review"
        ),
        "novelty_verified": False,
    }


def main():

    data = load_proposals()

    proposals = data.get("proposals", [])

    evaluated = [
        evaluate_proposal(item)
        for item in proposals
    ]

    result = {
        "module": data.get("module"),
        "total_proposals": len(proposals),
        "candidate_pass_count": sum(
            item["rule_check_status"] == "candidate_pass"
            for item in evaluated
        ),
        "needs_review_count": sum(
            item["rule_check_status"] == "needs_review"
            for item in evaluated
        ),
        "evaluated_proposals": evaluated,
        "warning": (
            "Rule checks are preliminary. "
            "They do not establish novelty, correctness, "
            "or hackathon eligibility."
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

    print("Proposal evaluation completed!")
    print("Total proposals:", len(proposals))
    print("Candidate pass:", result["candidate_pass_count"])
    print("Needs review:", result["needs_review_count"])
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
