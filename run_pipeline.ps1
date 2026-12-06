$ErrorActionPreference = "Stop"
python src/repository_analyzer.py
python src/repository_intelligence.py
python src/module_mapper.py
python src/feature_candidate_miner.py
python src/feature_proposal_engine.py
Write-Host "Local deterministic analysis stages completed."
Write-Host "AI generation is separate: python src/ai_feature_generator.py"
Write-Host "Then run evaluator, diversity, and novelty scripts."
