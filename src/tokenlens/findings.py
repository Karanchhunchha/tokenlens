"""Rule-based findings and savings suggestions.

Rules are deliberately simple, factual and honest. A suggestion may say
"up to ~X tokens per session" ONLY where X is a measured file size from
the audit — never an invented percentage of anyone's bill.
"""

from __future__ import annotations

from dataclasses import dataclass

from .context_audit import ContextAudit
from .usage import UsageReport

# A single context file above this size is worth a human look.
LARGE_FILE_TOKENS = 2000
# Total always-loaded context above this is a heavy per-session tax.
HEAVY_TOTAL_TOKENS = 10000


@dataclass
class Finding:
    severity: str  # "high" | "medium" | "info"
    title: str
    detail: str
    saving_tokens_per_session: int = 0  # measured, 0 = not quantifiable


def build_findings(audit: ContextAudit, usage: UsageReport | None = None) -> list[Finding]:
    findings: list[Finding] = []

    for f in audit.top_offenders():
        if f.tokens >= LARGE_FILE_TOKENS:
            findings.append(
                Finding(
                    severity="high" if f.tokens >= 2 * LARGE_FILE_TOKENS else "medium",
                    title=f"Large always-loaded file: {f.path}",
                    detail=(
                        f"{f.path} is {f.tokens:,} tokens and is loaded into every "
                        "session. Trimming or splitting it saves up to "
                        f"~{f.tokens:,} tokens per session (its full measured size)."
                    ),
                    saving_tokens_per_session=f.tokens,
                )
            )

    for group in audit.duplicates():
        paths = ", ".join(f.path for f in group)
        size = group[0].tokens
        findings.append(
            Finding(
                severity="medium",
                title=f"Duplicated instruction files: {paths}",
                detail=(
                    f"{len(group)} files carry byte-identical content ({size:,} tokens). "
                    "Tools that load more than one of them pay for the same text twice; "
                    f"keeping one canonical copy saves up to ~{size:,} tokens per session."
                ),
                saving_tokens_per_session=size,
            )
        )

    if audit.total_tokens >= HEAVY_TOTAL_TOKENS:
        findings.append(
            Finding(
                severity="high",
                title="Heavy total context tax",
                detail=(
                    f"Always-loaded context totals {audit.total_tokens:,} tokens across "
                    f"{len(audit.files)} files — that amount is loaded into EVERY session "
                    "before any work starts."
                ),
            )
        )

    if audit.total_mcp_servers:
        names = [n for m in audit.mcp_servers for n in m.server_names]
        findings.append(
            Finding(
                severity="info",
                title=f"{audit.total_mcp_servers} MCP server(s) configured",
                detail=(
                    "Servers: " + ", ".join(names) + ". Each configured MCP server "
                    "typically adds its tool schemas to the session context; "
                    "TokenLens counts configured servers but does not measure "
                    "per-server schema tokens in Phase 1."
                ),
            )
        )

    if usage is not None and usage.totals.records:
        cache = usage.totals.cache_read_input_tokens
        fresh = usage.totals.input_tokens
        if fresh and cache < fresh:
            findings.append(
                Finding(
                    severity="info",
                    title="Cache reads are lower than fresh input tokens",
                    detail=(
                        f"Across parsed logs: {fresh:,} fresh input tokens vs "
                        f"{cache:,} cache-read tokens. Low cache reuse means the "
                        "always-loaded context above is re-processed more often; "
                        "this is an observation from your logs, not a savings claim."
                    ),
                )
            )

    order = {"high": 0, "medium": 1, "info": 2}
    findings.sort(key=lambda x: (order[x.severity], -x.saving_tokens_per_session))
    return findings
