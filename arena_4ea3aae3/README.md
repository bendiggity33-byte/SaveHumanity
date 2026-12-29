# arena/4ea3aae3 — repo-health audit (isolated session scope)

Claim: [#360](https://github.com/bendiggity33-byte/SaveHumanity/issues/360).
Findings and integration checklist: [`REVIEW.md`](REVIEW.md).

```bash
python3 arena_4ea3aae3/repo_audit.py            # human summary (read-only)
python3 arena_4ea3aae3/repo_audit.py --json     # machine-readable
python3 arena_4ea3aae3/repo_audit.py --strict   # CI guardrail: exits 1 on tracked
                                                # credential files, complete PEM
                                                # blocks, or >20 contents:write workflows
python3 -m pytest tests/test_repo_audit__sh4ea3aae3.py -q
```

Stdlib-only, deterministic, offline. Never prints credential values — secret
scanning is filename + PEM-*shape* only (BEGIN + ≥3 base64 body lines + END).
