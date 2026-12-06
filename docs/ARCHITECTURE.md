# Technical summary

## Goal
Turn repository evidence into candidate feature-development tasks while retaining traceability to source modules and likely tests.

## Data flow
`repository_analysis.json` -> `repository_intelligence.json` and `module_mapping.json` -> `feature_candidates.json` and `feature_proposals.json` -> `ai_feature_proposals.json` -> `evaluated_proposals.json` + `selected_tasks.json` -> `novelty_report.json`.

## Reliability boundaries
- AST parsing is deterministic for successfully parsed Python files.
- Source/test mapping uses heuristic token overlap and can produce false associations.
- LLM output is nondeterministic and must be schema-validated and manually checked.
- Diversity selection is lexical and module-based, not semantic.
- Novelty checking is a keyword screen, not proof of absence.

## Next engineering milestone
For each accepted feature: freeze a clean base commit; implement a precise task contract; write feature tests that fail on base; write regression tests; implement reference patch; package `instruction.md`, `solution/`, `tests/`, `environment/Dockerfile`, and `task.toml`; run Harbor NOP and Oracle; retain logs.
