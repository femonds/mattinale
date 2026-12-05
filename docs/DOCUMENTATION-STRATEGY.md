# Documentation Strategy

This document explains the documentation philosophy for this project: what to write, where to store it, and why. It is meta-documentation about the docs themselves.

## Principles

1. **Docs as Code**. Everything technical lives in the repo, versioned with the code, reviewed alongside changes.
2. **Diátaxis split**. Every doc fits exactly one of four categories: Tutorial, How-To, Reference, or Explanation. No mixed-purpose docs.
3. **Write for future-you**. Assume the reader knows the domain but not this project. Six months from now, that reader will be you.
4. **Append-only decisions**. ADRs are never rewritten. If a decision changes, supersede it with a new ADR.
5. **Single source of truth**. Each fact lives in exactly one place. Other places link to it.

## The Four Categories (Diátaxis)

| Category | Purpose | Example in this repo |
|----------|---------|---------------------|
| **Tutorial** | Learning oriented, "first contact" | `docs/tutorial/quickstart.md` |
| **How-To** | Task oriented, recipe for a known goal | `docs/runbook/backup-restore.md` |
| **Reference** | Information oriented, lookup material | `docs/api/`, `docs/prompts/` |
| **Explanation** | Understanding oriented, context | `docs/architecture/`, `docs/decisions/` |

If a doc tries to do two of these, split it. A tutorial that explains theory is a bad tutorial AND a bad explanation.

Source: https://diataxis.fr/

## Where to Document What

### Repo (`docs/`)

The repo is the authoritative source for everything technical. If it's not in the repo, it doesn't exist for the project.

```
docs/
├── architecture/           # Explanation: how the system works
│   ├── overview.md
│   ├── data-flow.md
│   └── components.md
├── decisions/              # Explanation: why we chose what we chose
│   ├── template.md
│   └── 0002-...
├── runbook/                # How-To: operational procedures
│   ├── template.md
│   ├── deployment.md
│   ├── backup-restore.md
│   └── troubleshooting.md
├── api/                    # Reference: API exploration
│   └── *.bru               # Bruno collections
├── prompts/                # Reference: versioned AI prompts
│   └── summarize-v1.md
├── qa/                     # Reference: testing results
│   └── summary-review.md
├── deprecated/             # Superseded docs, kept for history
└── finops.md               # Reference: cost tracking
```

Plus repo root:

```
README.md                   # Tutorial: quickstart for new readers
CHANGELOG.md                # Reference: history of notable changes
.env.example                # Reference: required env vars
```

### Obsidian (Second Brain)

Obsidian is for **personal knowledge**, not project knowledge. It complements the repo, never duplicates it.

Use Obsidian for:

* **Project MOC** (Map of Content): one note that links to the repo, captures personal learnings, links to related notes (AWS Serverless MOC, AI Agents MOC)
* **Daily notes**: what you worked on, blockers, ideas, frustrations
* **Cross-project insights**: "this pattern from this project could apply to BTC's GitOps setup"
* **Concept notes**: e.g. "Mistral pricing model" with backlinks to projects that use it
* **Lessons learned**: notes that outlive this specific project

Do NOT use Obsidian for:

* Architecture diagrams (live in repo)
* Runbooks (live in repo)
* Code snippets (live in repo)
* Things others might need (live in repo, where they're findable)

The rule of thumb: if you'd be happy to share it with a colleague at BTC, it goes in the repo. If it's "notes to self", it goes in Obsidian.

### Anki

For memorizable facts where spaced repetition pays off:

* Mistral model names and price tiers
* SES receiving rules and actions
* RDS Data API calls and limits
* Terragrunt configuration blocks

Card types you already use: MCQ for concepts, Recall for syntax. Tag with `tools::aws`, `tools::mistral`, `tools::terragrunt`.

### Readwise Reader

External articles, not your own writing. Highlights flow back to Obsidian via the Readwise sync plugin, attributed to source. Don't re-host or paraphrase content from Reader, link to it.

## Workflow

When you do something on the project:

1. **Decide something architectural**: write an ADR before implementation.
2. **Build something**: code goes in repo, no doc yet.
3. **Discover a non-obvious detail**: add to relevant `docs/` file immediately, don't trust your memory.
4. **Solve an operational problem**: turn the solution into a runbook entry.
5. **Learn a cross-cutting concept**: write an Obsidian note, link from repo.
6. **Want to remember a fact**: make an Anki card.

The doc work is small and continuous, never a big "documentation sprint" at the end. The end-sprint approach guarantees the docs will be wrong, because you've forgotten the context.

## Maintenance

* **Quarterly review**: skim all ADRs, check if any are stale or contradicted by reality
* **After every incident**: update runbooks with what you learned
* **After every architecture change**: update `architecture/overview.md` (single page, kept current)
* **CHANGELOG.md**: add an entry for every notable change (Keep a Changelog format: https://keepachangelog.com/)

## Tooling

* **Mermaid diagrams**: native render in GitHub Markdown
* **Bruno**: API collections committed as `.bru` files in `docs/api/`
* **markdownlint** (optional): `markdownlint docs/` to catch formatting issues
* **Spell check** (optional): `cspell docs/` for typos

## Anti-Patterns to Avoid

| Anti-pattern | Why it's bad | Better |
|--------------|--------------|--------|
| Wiki pages outside the repo | Drifts from code, not versioned | Markdown in repo |
| Screenshots of UI in docs | Hard to update, breaks for screen readers | Describe in text, link to UI |
| "Read the code" attitude | Code shows WHAT, not WHY | ADRs for the WHY |
| Tribal knowledge ("ask Felix") | Bus factor of 1, fragile | Write it down |
| Stale runbooks | Worse than no runbook, misleads | Update on every execution |
| Docs as marketing | Obscures real state | Honest assessment, including known issues |

## References

* Diátaxis: https://diataxis.fr/
* Architecture Decision Records: https://github.com/joelparkerhenderson/architecture-decision-record
* Keep a Changelog: https://keepachangelog.com/
* Michael Nygard, "Documenting Architecture Decisions" (2011): https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions
