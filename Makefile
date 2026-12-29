# Canonical developer entry points. Mirrors the steps in
# .github/workflows/ci.yml so local and CI runs agree.
PYTHON ?= python3

.PHONY: test lint secrets large-files check seed-smoke

test:
	$(PYTHON) -m pytest tests/ -q

lint:
	$(PYTHON) -m ruff check savehumanity/ scripts/check_no_secrets.py scripts/check_large_files.py

secrets:
	$(PYTHON) scripts/check_no_secrets.py

large-files:
	$(PYTHON) scripts/check_large_files.py

# Offline seed pipeline against a throwaway DB (same assertion as CI).
seed-smoke:
	$(PYTHON) -m savehumanity.pipeline --mode seed --db /tmp/ci_seed_smoke.db --artifact-root /tmp/ci_seed_artifacts > /tmp/pipeline-summary.json
	$(PYTHON) -c "import json; d=json.load(open('/tmp/pipeline-summary.json')); assert d['signals']>0 and d['bets']==0 and not d['errors'], d; print('seed pipeline OK:', d['signals'], 'signals, provenance correctly blocks bets')"

check: secrets lint test large-files
