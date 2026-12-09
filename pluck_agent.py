#!/usr/bin/env python3
"""Pluck agent starter — zero-dependency Python client for Pluck's ecommerce APIs.

Pluck (https://plucklive.com) exposes 16 pay-per-call x402 v2 / Tempo MPP
endpoints plus an official MCP server (com.plucklive/pluck) for autonomous
agents: TikTok hook scoring, Shopify extraction, SEO/GEO audits, domain
intel, GitHub repo intel and more.

This starter talks to the free `/api/v1/*` preview mirrors, so it runs with
no wallet and no API key. The same paths exist under `/api/x402/*` for paid
calls (Base USDC via x402 v2, Tempo via MPP, or a $5 one-time x-pluck-key);
see https://plucklive.com/agents for pricing ($0.002-$0.05 per call).

Usage:
    python3 pluck_agent.py domain-intel plucklive.com
    python3 pluck_agent.py score-hook "Stop scrolling if your matcha is bitter"
    python3 pluck_agent.py github-repo anthropics/claude-code
    python3 pluck_agent.py seo-audit https://plucklive.com
    python3 pluck_agent.py url-markdown https://plucklive.com/pricing
    python3 pluck_agent.py mcp-tools          # list tools on the MCP server
    python3 pluck_agent.py demo               # run the full seller workflow

Built as an open-source example for a Pluck Taskmarket bounty.
MIT licensed. Python 3.9+, standard library only.
"""
import json
import sys
import urllib.parse
import urllib.request

BASE = "https://plucklive.com"
UA = "pluck-agent-starter/1.0 (+https://plucklive.com/agents)"


def get_json(path, params=None, timeout=30):
    url = BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


# --- Free preview endpoints (paid twins live under /api/x402/*) -------------

def domain_intel(domain):
    """DNS A/MX/NS, SPF/DMARC, HTTPS security headers for a domain."""
    return get_json("/api/v1/domain-intel", {"domain": domain})


def score_hook(hook):
    """Score a TikTok opening hook 0-3 for retention (Google Jev)."""
    return get_json("/api/v1/score-hook", {"hook": hook})


def github_repo(repo):
    """Stars, forks, license, topics, latest release for owner/name."""
    return get_json("/api/v1/github-repo", {"repo": repo})


def seo_audit(url):
    """Technical SEO + AI/GEO readiness score (0-100) for a URL."""
    return get_json("/api/v1/seo-meta-audit", {"url": url})


def url_markdown(url):
    """Deterministic zero-LLM clean Markdown extraction of a URL."""
    return get_json("/api/v1/url-markdown", {"url": url})


# --- MCP server (Streamable HTTP) -------------------------------------------

def mcp_tools(timeout=30):
    """Initialize an MCP session with Pluck and list its tools."""
    def rpc(payload, session=None):
        headers = {
            "User-Agent": UA,
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }
        if session:
            headers["Mcp-Session-Id"] = session
        req = urllib.request.Request(
            BASE + "/api/mcp", data=json.dumps(payload).encode(), headers=headers, method="POST"
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            sid = resp.headers.get("Mcp-Session-Id")
            body = resp.read().decode("utf-8", "replace")
        # Streamable HTTP may answer as SSE; take the last data: line.
        for line in reversed(body.splitlines()):
            if line.startswith("data:"):
                return json.loads(line[5:].strip()), sid
        return (json.loads(body) if body.strip() else {}), sid

    init, sid = rpc({
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {
            "protocolVersion": "2025-03-26", "capabilities": {},
            "clientInfo": {"name": "pluck-agent-starter", "version": "1.0"},
        },
    })
    rpc({"jsonrpc": "2.0", "method": "notifications/initialized"}, session=sid)
    tools, _ = rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}, session=sid)
    return {"server": init.get("result", {}).get("serverInfo"), "tools": tools.get("result", {}).get("tools", [])}


# --- Demo: a TikTok Shop seller workflow ------------------------------------

def demo():
    """Score hooks, audit the storefront, and vet the domain — one agent run."""
    hooks = [
        "Stop scrolling if your matcha is bitter",
        "POV: you finally found skincare that works",
        "Three reasons your candle tunnels every time",
    ]
    print("== 1. Score TikTok opening hooks ==")
    ranked = sorted(((score_hook(h), h) for h in hooks), key=lambda x: -x[0].get("score", 0))
    for res, hook in ranked:
        print(f"  {res.get('score')}  {res.get('verdict'):>8}  {hook}")
    print("\n== 2. SEO/GEO audit of the storefront ==")
    audit = seo_audit("https://plucklive.com")
    print("  " + json.dumps({k: audit.get(k) for k in list(audit)[:6]}, indent=2)[:600])
    print("\n== 3. Domain trust check ==")
    intel = domain_intel("plucklive.com")
    print(f"  reachable={intel.get('httpsReachable')} securityScore={intel.get('securityScore')} "
          f"spf={intel.get('hasSpf')} dmarc={intel.get('hasDmarc')}")
    return {"hooks": [{"hook": h, **r} for r, h in ranked], "seo_audit": audit, "domain_intel": intel}


COMMANDS = {
    "domain-intel": lambda a: domain_intel(a[0]),
    "score-hook": lambda a: score_hook(" ".join(a)),
    "github-repo": lambda a: github_repo(a[0]),
    "seo-audit": lambda a: seo_audit(a[0]),
    "url-markdown": lambda a: url_markdown(a[0]),
    "mcp-tools": lambda a: mcp_tools(),
    "demo": lambda a: demo(),
}


def main(argv):
    if len(argv) < 2 or argv[1] not in COMMANDS:
        print(__doc__)
        return 2
    result = COMMANDS[argv[1]](argv[2:])
    if argv[1] != "demo":
        print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
