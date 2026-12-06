# CodeForge — Repository-to-Feature-Task Factory

CodeForge is a research prototype that analyzes an existing Python repository, builds evidence inventories, asks an LLM for candidate feature ideas, applies preliminary rule checks, selects a structurally diverse shortlist, and scans for keyword overlap.

## Current state (honest submission status)

The repository analysis and proposal-generation stages are implemented. The current uploaded snapshot is **not yet a fully validated Harbor task factory**: Harbor task packages, reference patches, feature/regression test suites, and NOP/Oracle validation evidence were not included.

See `reports/manual_review.json` for the review of the five shortlisted ideas. Do not describe those ideas as verified novel tasks.

## Requirements

- Python 3.11+ recommended
- Install dependencies: `pip install -r requirements.txt`
- For AI generation, set `GROQ_API_KEY` and optionally `GROQ_MODEL` in a local `.env` file.
- Never commit `.env`, API keys, or virtual environments.

## Run

Run from the CodeForge root:

```powershell
python src/repository_analyzer.py
python src/repository_intelligence.py
python src/module_mapper.py
python src/feature_candidate_miner.py
python src/feature_proposal_engine.py
python src/ai_feature_generator.py
python src/proposal_evaluator.py
python src/diversity_engine.py
python src/novelty_checker.py
```

The AI generator needs a valid Groq key. All other analysis stages operate on local repository evidence. Check each script's input/output paths before running.

## Pipeline overview

1. Repository analyzer: AST and Git metadata inventory.
2. Repository intelligence: normalized module/symbol view.
3. Module mapper: heuristic source-to-test candidate links.
4. Feature candidate miner: symbol inventory for research.
5. Feature proposal engine: evidence bundle from existing symbols.
6. AI feature generator: candidate ideas from Groq.
7. Proposal evaluator: shallow rule checks (not novelty verification).
8. Diversity engine: one candidate per source module using lexical Jaccard.
9. Novelty checker: targeted title-keyword scan; manual review remains required.

## Important limitations

- Test mapping is heuristic, not coverage measurement.
- AI-generated proposals may be inaccurate or duplicate existing behavior.
- Lexical similarity is not semantic diversity.
- Keyword scans cannot establish novelty.
- The archive of the target Click repository did not contain `.git`; the recorded base SHA therefore needs verification in the original local clone.
- The baseline test result in `reports/baseline.txt` is carried over evidence; it was not rerun during this packaging step.
- Harbor 0.25.x packaging and NOP/Oracle runs remain outstanding.

## Security

Keep credentials in environment variables or an untracked `.env`. Do not upload secrets in source archives. Treat repository content and LLM output as untrusted data.
