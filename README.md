# Composio AI Product Ops Intern — Take-home

## What is here

This repo contains the 100-app research set, an evidence-first retrieval/extraction agent, a stratified verification log, and the single-page case study.

### Run the core research agent

```bash
python agent.py --input research_set.csv --out results.json
```

The core pipeline is intentionally deterministic:

1. seed 100 apps + provider hint URLs
2. retrieve provider documentation concurrently
3. extract evidence signals for OAuth/API keys/admin/review/paid/partner/MCP/REST/GraphQL
4. attach retrieval status, snippets, confidence and review flags
5. preserve the original research row instead of silently replacing it

This avoids turning weak browsing into confident claims.

### Optional Composio SDK/MCP probe

Composio's current Python SDK exposes sessions and an MCP endpoint. With a Composio API key:

```bash
pip install -r requirements.txt
# Windows PowerShell:
$env:COMPOSIO_API_KEY="YOUR_KEY"
python composio_probe.py
```

The probe creates a scoped session with `mcp=True` and prints the MCP URL metadata. The key is read from the environment and is never committed.

Composio docs: https://docs.composio.dev/docs/quickstart and https://docs.composio.dev/docs/sessions-via-mcp

### Verification

`verification_log.csv` contains 80 checks across 20 apps (two per category). The audit compares the first-pass dataset with official provider documentation and records the corrected value and evidence URL.

- First pass: **71/80 hits (88.8%)**
- After audit/corrections: **78/80 verified hits (97.5%)**
- Remaining partials: Devin auth + verdict, because product-account state is required for full end-to-end confirmation.

The goal is not a fake 100% score; it is an explicit error boundary.

## Evidence policy

Provider documentation is the source of truth. Search is used for discovery. Community MCPs are not promoted to "official" without first-party evidence. Account-dependent or ambiguous access states are marked partial/review instead of guessed.

## Files

- `index.html` — submission case study
- `research_set.csv` — 100-app matrix
- `verification_sample.csv` — original sample artifact
- `verification_log.csv` — detailed first-pass → human-check audit trail
- `results.json` — baseline structured output
- `agent.py` — runnable research agent
- `composio_probe.py` — optional Composio SDK/MCP integration seam
- `requirements.txt` — Python dependencies

## Why the human is still needed

The automation is good at retrieval and signal extraction. It is not trusted to decide ambiguous commercial access states, provider-specific approval rules, or MCP provenance. Those are the highest-risk fields, so the workflow deliberately routes them to human review.
