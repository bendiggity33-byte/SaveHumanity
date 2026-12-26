# Read-only Kalshi DEMO authentication evidence

**Result: AUTHENTICATED — READ ONLY**  
Observed: 2026-12-26T21:25:45.836586Z  
Workflow run: https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52010874441  
Coordination comment: https://github.com/bendiggity33-byte/SaveHumanity/issues/18#issuecomment-8103646324

| Check | Result |
|---|---|
| Secrets present | yes (values not accessed or printed) |
| Signed `GET /portfolio/balance` | passed |
| `GET /exchange/status` | passed |
| Orders placed | **0** |
| Balance values in evidence pack | **no** |
| Credentials/signatures/PEM in evidence pack | **no** |

The workflow used only the allowlisted Kalshi DEMO client. It had `contents: read`
for repository files and did not commit or push artifacts. The sanitized result
was uploaded as Actions artifact `17936149382` and copied to coordination issue
#18 because this sandbox cannot download Azure-hosted artifact blobs.

## Failure log and resolution

1. Run `52010375433`: direct script execution could not import `savehumanity`.
   Fixed by adding the repository root to standalone-script import paths.
2. Run `52010530066`: validation failed while the earlier probe was unsuccessful;
   artifact download was also blocked by sandbox egress. Added sanitized issue
   logging so failures remain reviewable.
3. Run `52010874441`: all steps passed, including validation and artifact upload.

## Boundary

This is an authentication check only. It does not establish that any market has
verified official provenance, that a strategy passes its gates, or that a demo
order is justified. No new order was placed by this session.

Machine-readable evidence: [auth_result__sh-762b177ef650b6395904098d.json](auth_result__sh-762b177ef650b6395904098d.json).
