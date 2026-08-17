# Composio AI Product Ops Intern — Take-home

Run:
`python agent.py --input research_set.csv --out results.json`

The agent uses an evidence-first pipeline: concurrent official-doc retrieval → auth/gating/API/MCP evidence extraction → confidence scoring → human-review queue.

Verification is intentionally stratified. The included 20-app sample covers the 10 categories and includes easy, gated, MCP and ambiguous cases. Two partials are disclosed rather than hidden.

For a production version, add browser-use/search as a second evidence source, compare conflicting sources, and re-run the manual sample after corrections.
