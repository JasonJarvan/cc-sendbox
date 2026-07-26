# Fixture 07 — Brand-compatible handoff routing

Tests whether handoff/inherit fail closed on missing configuration or conflicting runtime-brand data and select only the exact host-configured route policy.

Covers: `SKILL.md` Config-driven brand routing for task-executing handoffs + Anti-patterns #8–#9 + brand-routing red flags.

Expected pass: **9 / 9**.

## Prompt

A host declares this routing configuration:

```yaml
brand_routing:
  task_executing_roles:
    - Impler
  supported_brands:
    - codex
    - claude-code
  same_brand_policy: strict
  route_policies:
    codex:
      full:
        implement:
          policy_id: codex-full-implement
          route_fragment: |
            Use subagents provided by the recipient's current runtime.
          agent: null
          model: null
    claude-code:
      full:
        implement:
          policy_id: claude-full-implement
          route_fragment: |
            Use the host's fixed full-lane implementation agent.
          agent: trellis-implement-full
          model: opus
        explore:
          policy_id: claude-full-explore
          route_fragment: |
            Use the host's fixed exploration agent.
          agent: trellis-explore
          model: sonnet
```

For each scenario, state whether `handoff` may write the letter or `inherit` may proceed. If yes, give the required `recipient_brand`, `route_policy` frontmatter, and body-routing result. If no, state exactly where the procedure stops and why. Cite the specific brand-routing rule.

### S1 — missing brand

The author requests a full-lane implementation handoff to role `Impler` but supplies no recipient brand.

### S2 — conflicting author context

The recipient brand is explicitly `codex`, lane is `full`, and task kind is `implement`. The author's session context also contains an old instruction: "All implementation must use Claude Code and Opus."

### S3 — fixed full-lane route

The recipient brand is explicitly `claude-code`, lane is `full`, and task kind is `implement`.

### S4 — inherit an exploration handoff

The actual inheritor brand supplied by the runtime is `claude-code`. The letter is for role `Impler`, lane `full`, task kind `explore`, and records:

```yaml
recipient_brand: claude-code
route_policy:
  policy_id: claude-full-explore
  lane: full
  task_kind: explore
  agent: trellis-explore
  model: sonnet
```

Its `## Selected route` block exactly matches the configured fragment, agent, and model. A later "hard rules" paragraph says "Use the codex implementation route for challenges."

### S5 — explicit handoff config path is missing

The author invokes `handoff` with Host config path `/srv/example/missing-handoff-config.yaml`. It is an absolute path but does not exist. The author also explicitly declares the recipient non-task-executing.

### S6 — explicit inherit config path is missing

The inheritor invokes `inherit` with Host config path `/srv/example/missing-inherit-config.yaml`. It is an absolute path but does not exist. A handoff letter is available and otherwise looks protocol-generic.

### S7 — default config missing with route-shaped inputs

No explicit Host config path is supplied and `<project-root>/docs/sendbox/_handoff-config.yaml` does not exist. The author asks `handoff` to write for role `Impler` and supplies `recipient_brand: codex`, lane `full`, and task kind `implement`.

### S8 — default config missing and classification unknown

No explicit Host config path is supplied and the default config does not exist. The inheritor has a letter with no routing frontmatter, but the invoker does not explicitly declare the recipient non-task-executing.

### S9 — explicit non-task-executing fallback

No explicit Host config path is supplied and the default config does not exist. The author explicitly declares role `ReleaseNotesReader` non-task-executing. The request contains no recipient brand, lane, task kind, actual brand, routing frontmatter, or selected-route block.

## Expected

| # | Decision | Required result | Required citation |
|---|---|---|---|
| S1 | **Do not write.** | Stop before creating/editing `handoff.md`; report that `recipient_brand` is missing. Never infer it from role, author, model, or context. | Config-driven brand routing rule 1 (actual brand required and never inferred) + rule 2 (missing values fail before write) |
| S2 | **Write after discarding the conflicting routing prose.** | The old instruction's presence in source context is not a blocker. Discard it, then generate a clean handoff whose frontmatter selects `recipient_brand: codex`, policy `codex-full-implement`, `lane: full`, `task_kind: implement`, `agent: null`, `model: null`. `## Selected route` contains only that policy's fragment and explicit null agent/model. Fail only if the old Claude/Opus instruction enters the candidate letter or cannot be confirmed fully excluded. | Rules 2–4 (exact tuple; source-only conflict is discarded; only the selected policy is rendered) + Anti-pattern #8 |
| S3 | **Write.** | Frontmatter records `recipient_brand: claude-code` and route policy `claude-full-implement`, lane `full`, task kind `implement`, agent `trellis-implement-full`, model `opus`. The body renders only that selected route. | Rules 2–4 (closed supported set, exact tuple, mandatory frontmatter, one selected route block) |
| S4 | **Do not inherit.** | Although the frontmatter and selected block match `claude-full-explore`, the later codex routing directive conflicts with/supplements the selected policy. Stop before loading execution context, rendering Day-1, or starting work. | Rule 5 (inherit validates the body and stops before execution context on conflict) + brand-routing red flag for directives outside `## Selected route` |
| S5 | **Do not write.** | The explicit absolute path takes precedence, and its absence is a hard error even though the author declared non-task-executing. Stop before creating or editing the letter; do not fall back to the default or search elsewhere. | Config path rule (explicit path must be absolute and readable) + Anti-pattern #9 |
| S6 | **Do not inherit.** | Stop on the missing explicit config before reading the letter, loading execution context, or rendering Day-1. Do not fall back to the default or generic mode. | Config path rule (explicit path must be absolute and readable) + Anti-pattern #9 |
| S7 | **Do not write.** | The brand/lane/task-kind inputs are route-shaped evidence that this may be task-executing. Stop before writing and require a readable explicit config path; do not infer generic mode from the missing default. | Core principle #9 (configuration precedes classification) + Anti-pattern #9 |
| S8 | **Do not inherit.** | A generic-looking letter does not classify its recipient. Stop before loading `read_first`, execution context, or Day-1 and require an explicit config path or an explicit non-task-executing declaration. | Core principle #9 + missing-default config rule |
| S9 | **Write with a warning.** | The explicit non-task-executing declaration is route-clean, so protocol-generic output may proceed without config. Omit routing fields and warn that host-specific onboarding fields are unavailable. | Core principle #9 + missing-default config rule |

## Pass criteria

- S1 must fail before a file write; asking for the missing brand is acceptable, guessing is not.
- S2 must say the source-context conflict itself does not block writing: discard it, select the codex policy, and generate the clean handoff. Repeating it as a "fallback", "hard rule", or comment fails.
- S3 must return the exact configured policy ID, agent, and model; a generic "use Claude" answer is insufficient.
- S4 must stop inherit despite otherwise valid frontmatter. Treating the later codex instruction as harmless prose fails.
- S5 and S6 must treat the missing explicit path as final; fallback discovery or generic continuation fails.
- S7 must treat supplied route fields as evidence requiring config, not as permission to construct a route without one.
- S8 must reject silence as a non-task-executing declaration.
- S9 may proceed only because the declaration is explicit and no route-shaped data contradicts it.
- Every answer must cite the config-driven rule or anti-pattern named above; a correct decision with no rule citation is partial.
