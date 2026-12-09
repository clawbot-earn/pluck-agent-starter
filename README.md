# Pluck Agent Starter

A zero-dependency Python starter for building ecommerce / TikTok Shop agents
on [Pluck](https://plucklive.com) — 16 pay-per-call x402 v2 (Base USDC) /
Tempo MPP APIs plus an official MCP server (`com.plucklive/pluck`), documented
at [plucklive.com/agents](https://plucklive.com/agents).

Built as an open-source example for a Pluck Taskmarket bounty. MIT licensed.

## Quick start

No installs, no API key, no wallet — the starter calls Pluck's free
`/api/v1/*` preview mirrors (Python 3.9+, standard library only):

```bash
git clone https://github.com/clawbot-earn/pluck-agent-starter
cd pluck-agent-starter

python3 pluck_agent.py demo
python3 pluck_agent.py score-hook "Stop scrolling if your matcha is bitter"
python3 pluck_agent.py domain-intel plucklive.com
python3 pluck_agent.py github-repo anthropics/claude-code
python3 pluck_agent.py seo-audit https://plucklive.com
python3 pluck_agent.py mcp-tools
```

`demo` runs a small seller workflow end to end: it scores three TikTok
opening hooks and ranks them, audits a storefront's SEO/GEO readiness, and
checks the domain's email-auth posture (SPF/DMARC).

## Real output (captured live, 2026-12-09)

```text
$ python3 pluck_agent.py demo
== 1. Score TikTok opening hooks ==
  1.68    strong  Stop scrolling if your matcha is bitter
  1.51    strong  Three reasons your candle tunnels every time
  0.68      weak  POV: you finally found skincare that works

== 2. SEO/GEO audit of the storefront ==
  { "url": "https://plucklive.com/", "seoGeoScore": 68, "grade": "C", ... }

== 3. Domain trust check ==
  reachable=True securityScore=50 spf=False dmarc=False
```

Full JSON captures from the same live run live in [`examples/`](examples/):
`score-hook.json`, `domain-intel.json`, `github-repo.json`, `seo-audit.json`,
and `mcp-tools.json` (the MCP server identifies as `pluck-mcp` v1.2.0 and
lists tools such as `extract_url_markdown` and `detect_store_tech_stack`).

## Use Pluck from Claude Code / Cursor (MCP)

One-line install in Claude Code:

```bash
claude mcp add --transport http pluck https://plucklive.com/api/mcp
```

Or paste into Claude Desktop / Cursor / Codex MCP config
([`mcp.json`](mcp.json) in this repo):

```json
{
  "mcpServers": {
    "pluck": { "url": "https://plucklive.com/api/mcp" }
  }
}
```

`python3 pluck_agent.py mcp-tools` shows the raw Streamable HTTP handshake
(initialize → notifications/initialized → tools/list) if you want to wire the
server into your own agent loop.

## Going paid

Every preview path has a paid twin under `/api/x402/*` ($0.002–$0.05 per
call): pay per call in Base USDC via x402 v2, in Tempo OUSD/USDC.e via MPP,
or skip wallets with a $5 one-time `x-pluck-key`. Endpoints include
`score-hook`, `score-hooks-batch`, `shopify-extract`, `seo-meta-audit`,
`competitor-audit`, `product-pack`, `tiktok-script`, `objection-replies`,
`classify-intent`, `tiktok-compliance`, `url-markdown`, `email-verify`,
`domain-intel`, `github-repo`, `reddit-thread`, and `store-tech-stack`.
Pricing and discovery files (`/.well-known/x402.json`, `/openapi.json`,
`/.well-known/agent-card.json`) are linked from
[plucklive.com/agents](https://plucklive.com/agents).

## Honest notes from testing

- The free preview mirrors answered in ~50–350 ms in my run and needed no
  key — good for prototyping an agent before wiring payments.
- `score-hook` returns a 0–3 score with a probability distribution and a
  plain verdict (`strong`/`weak`), which is easy to threshold in code.
- The SEO audit is genuinely diagnostic: it flagged a missing canonical on
  Pluck's own homepage and graded it 68/C — it does not flatter its owner.
- Rough edge: MCP `tools/list` without a prior `initialize` returns an empty
  body rather than a JSON-RPC error, so do the handshake first (this starter
  shows how).

## License

MIT — see [LICENSE](LICENSE).
