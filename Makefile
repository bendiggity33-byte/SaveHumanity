# Common entry points. Mirrors .github/workflows/ci.yml — CI is the gate,
# this is for local convenience. Assumes deps are installed
# (see CONTRIBUTING.md); override PYTHON if your venv lives elsewhere.
PYTHON ?= python3

.PHONY: test test-fast lint roi-check seed-smoke

test:
	$(PYTHON) -m pytest tests/ -q

# The canonical guards + core suites only (a few seconds-ish, no DB drift checks)
test-fast:
	$(PYTHON) -m pytest tests/test_no_secrets.py tests/test_repo_security_hygiene.py \
		tests/test_gates.py tests/test_ledger.py tests/test_signing.py tests/test_pipeline.py -q

lint:
	$(PYTHON) -m ruff check savehumanity/

roi-check:
	$(PYTHON) -m savehumanity.roi_rank__sh6cae3694 --check

seed-smoke:
	$(PYTHON) -m savehumanity.pipeline --mode seed --db /tmp/ci_seed_smoke.db \
		--artifact-root /tmp/ci_seed_artifacts
