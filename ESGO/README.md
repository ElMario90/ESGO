# ESGO — Escritorio Seguro
AI-generated project scaffold
Local synthetic-data application only. Do not expose to the internet. Demo credentials: alice / alice-Demo-2026, bob / bob-Demo-2026, admin / admin-Demo-2026. Never use real passwords.

## Run on macOS
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
Open http://127.0.0.1:5000

## Version history
`git branch` lists v0 and v1. `git diff v0 v1` shows hardening. Stop server before switching branches. v2 must follow your own verification and justified remediation; it is deliberately not fabricated.

## Verification plan (not executed)
SEC-01: owner access. Alice creates a ticket and edits it; Bob attempts direct GET and POST to its URL (expect 403); admin can access. Compare v0 and v1. Capture actual HTTP requests/responses.
SEC-02: CSRF. Submit valid form with token (expect redirect); remove or change token in Burp Repeater (expect 403). Test login, create, edit, delete, logout.
SEC-03: input bounds. Submit valid title/body; submit title longer than 120 characters (expect 400). Test HTML markup renders as text.
SEC-04: password storage and sessions. Inspect SQLite password column and cookie attributes; verify logout and test session expiration. Demo credentials are intentionally public and must never be deployed.
SAST: pip install bandit; bandit -r app.py -f json -o bandit.json. Review findings manually.
DAST: use OWASP ZAP against localhost:5000 only; explore authenticated routes with synthetic accounts; record scope and limitations.
For each test record tester, date, version/commit, objective, expected and actual results, evidence, verdict. Do not claim verified until personally tested. Fix confirmed issues on a new v2 branch, retest, and commit.
AI usage: ChatGPT GPT-6.2 generated this scaffold from the CA3 brief and proposed controls. Representative prompt: “please do” following the SecureDesk project proposal. Affected commits: v0 and v1. Independent checks: pending. Cite AI output in report and record later prompts and checks.

Branding update: user requested “escritorio seguro --- name the app ESGO please”. Current v1 branding updated; historical v0 retained unchanged for provenance. No security controls changed.
