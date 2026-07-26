---
slug: brand-compatible-handoff
status: captured
domains:
  - sendbox-protocol
updated_at: 2026-07-26
task_type: feature
merge_target: docs/RepoMem/persist/memory/config-driven-brand-routing.md
---

# Design: runtime brand as validated handoff data

## Decision

For task-executing handoffs, runtime brand is an external input that selects one exact host-configured route policy. It is not narrative context and must never be inferred.

The host owns all vocabulary and routing data:

- which roles execute tasks;
- the closed supported-brand set;
- lane and task-kind keys;
- a unique policy ID, route fragment, agent, and model for every supported tuple.

The public protocol only owns validation semantics. It requires strict same-brand selection, exact tuple lookup with no wildcard fallback, mandatory frontmatter, one body routing block, and re-validation during inherit before execution context is loaded.

An explicit YAML `null` agent or model means the host runtime or project configuration owns that choice. It does not authorize a writer to substitute another policy's provider, agent, or model.

Config location is also an external input rather than framework vocabulary. Handoff and inherit accept an explicit absolute host-config path, with `<project-root>/docs/sendbox/_handoff-config.yaml` as the only default. They do not search host-specific alternate directories. A missing explicit path fails immediately. A missing default cannot prove the recipient is generic: without loaded config, only an explicit, route-clean non-task-executing declaration permits generic behavior.

## Why exact lookup

Fallbacks make malformed configuration look successful. A default brand, nearest lane, wildcard task kind, or model-name inference can all silently route execution through a different runtime. Exact lookup turns those cases into visible configuration errors at the letter boundary.

The body route block is intentionally single-source. Session context remains useful for scope, status, and constraints, but routing prose in that context is untrusted because it may be stale or written for another runtime. Handoff renders only the selected config fragment; inherit checks that no supplemental routing directive escaped elsewhere in the letter.

## Rejected alternatives

- **Infer brand from the author or recipient role** — roles are runtime-neutral and authors may hand work to a different session.
- **Infer provider from agent/model names** — naming is host-specific and can change independently.
- **Copy all hard rules, then flag obvious conflicts** — natural-language conflict detection is incomplete and preserves stale routing as apparent authority.
- **Ship built-in brand/model mappings** — leaks framework policy into a portable protocol and becomes stale.
- **Allow a generic fallback route** — converts missing or unknown brand data into silent cross-runtime execution.
- **Search framework-specific config directories** — couples a portable protocol to one host layout and still leaves discovery order ambiguous.
- **Treat missing config as an empty task-role list** — makes absence of evidence silently disable the routing gate.

## Promotion note

Promote the decision and rejected alternatives after human review. Release notes and fixture details stay in their owning files rather than being duplicated into persistent memory.
