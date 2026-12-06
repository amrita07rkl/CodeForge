
import json
import re
from pathlib import Path
from itertools import combinations


ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "reports" / "ai_feature_proposals.json"
OUTPUT_FILE = ROOT / "reports" / "selected_tasks.json"


STOP_WORDS = {
    "the", "a", "an", "and", "or", "to", "of", "in",
    "for", "with", "on", "is", "are", "be", "by",
    "that", "this", "it", "as", "from", "can", "could",
    "should", "would", "will", "new", "feature",
    "click", "command", "support", "allow"
}


def load_proposals():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(INPUT_FILE)

    data = json.loads(
        INPUT_FILE.read_text(encoding="utf-8")
    )

    return data.get("proposals", [])


def tokenize(proposal):

    text = " ".join([
        proposal.get("title", ""),
        proposal.get("problem", ""),
        proposal.get("proposed_behavior", ""),
        proposal.get("distinctiveness", ""),
    ])

    words = re.findall(
        r"[a-zA-Z0-9]+",
        text.lower()
    )

    return {
        word for word in words
        if word not in STOP_WORDS and len(word) > 2
    }


def similarity(first, second):

    words_a = tokenize(first)
    words_b = tokenize(second)

    if not words_a or not words_b:
        return 0.0

    intersection = len(words_a & words_b)
    union = len(words_a | words_b)

    return intersection / union


def quality_score(proposal):

    score = 0

    required_fields = [
        "title",
        "problem",
        "proposed_behavior",
        "target_symbols",
        "testability",
        "distinctiveness",
    ]

    for field in required_fields:

        value = proposal.get(field)

        if isinstance(value, str) and len(value.strip()) >= 15:
            score += 1

        elif isinstance(value, list) and value:
            score += 1

    if proposal.get("novelty_status") == (
        "requires_upstream_verification"
    ):
        score += 1

    return score


def select_diverse_proposals(proposals):

    # Keep only proposals with a module and a title.
    valid = [
        p for p in proposals
        if p.get("source_module") and p.get("title")
    ]

    # Group proposals by source module.
    modules = {}

    for proposal in valid:

        module = proposal["source_module"]

        modules.setdefault(module, []).append(proposal)

    selected = []
    selection_details = []

    # Begin with the module containing the strongest proposal.
    ordered_modules = sorted(
        modules,
        key=lambda module: max(
            quality_score(p)
            for p in modules[module]
        ),
        reverse=True,
    )

    for module in ordered_modules:

        if len(selected) >= 5:
            break

        candidates = sorted(
            modules[module],
            key=quality_score,
            reverse=True,
        )

        best_candidate = None
        best_similarity = None

        for candidate in candidates:

            if not selected:
                current_similarity = 0.0

            else:
                current_similarity = max(
                    similarity(candidate, chosen)
                    for chosen in selected
                )

            # Prefer candidates with lower lexical similarity.
            # Quality is used as a tie-breaker.
            candidate_rank = (
                -current_similarity,
                quality_score(candidate),
            )

            if (
                best_candidate is None
                or candidate_rank > best_rank
            ):
                best_candidate = candidate
                best_similarity = current_similarity
                best_rank = candidate_rank

        if best_candidate is not None:

            selected.append(best_candidate)

            selection_details.append({
                "title": best_candidate["title"],
                "source_module": module,
                "quality_score": quality_score(
                    best_candidate
                ),
                "maximum_similarity_to_previous": round(
                    best_similarity, 3
                ),
            })

    return selected, selection_details


def main():

    proposals = load_proposals()

    selected, details = select_diverse_proposals(
        proposals
    )

    result = {
        "repository": "pallets/click",
        "input_proposal_count": len(proposals),
        "selected_task_count": len(selected),
        "selection_method": (
            "One proposal per source module, "
            "greedy lexical Jaccard diversity "
            "with completeness scoring."
        ),
        "selected_proposals": selected,
        "selection_details": details,
        "warning": (
            "Lexical similarity is not semantic verification. "
            "Selected proposals still require manual review, "
            "upstream novelty checks, feasibility checks, "
            "and test validation."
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

    print("\nDiversity selection completed!")

    print("Input proposals:", len(proposals))
    print("Selected proposals:", len(selected))

    for index, item in enumerate(details, start=1):

        print(f"\n{index}. {item['title']}")
        print("   Module:", item["source_module"])
        print(
            "   Similarity:",
            item["maximum_similarity_to_previous"]
        )

    if len(selected) < 5:
        print(
            "\nWARNING: Fewer than five proposals selected. "
            "Generate more proposals from additional modules."
        )

    print("\nSaved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
