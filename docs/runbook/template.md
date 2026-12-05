# Runbook: [Procedure Name]

* **When to use this**: One sentence stating the trigger or scenario.
* **Estimated time**: How long this typically takes.
* **Prerequisites**: SSH access, credentials, tools required.
* **Risk level**: [Low | Medium | High] - how bad if this goes wrong.

## Goal

What end state are we trying to reach? Be specific. Examples:
* "Restore Miniflux DB to state from last night's backup"
* "Rotate the Mistral API key without downtime"
* "Deploy a new version of the n8n workflow"

## Procedure

Step-by-step. Each step should be a command or a discrete action a human can perform without thinking. Number them. Include expected output.

### 1. [Action]

```bash
# Command to run
ssh felix@server.example.com
```

Expected: prompt shows hostname.

### 2. [Action]

```bash
# Next command
docker compose ps
```

Expected: all services show `Up (healthy)`.

### 3. [Action]

...

## Verification

How do we know it worked? At least one positive check.

```bash
curl -sf https://rss.example.com/healthcheck && echo OK
```

## Rollback

If something goes wrong, how do we get back to a known good state? Even if "restore from backup" is the only option, say so explicitly.

## Notes

* Anything operator-specific, gotchas, common mistakes.
* Links to related runbooks.

---

## How to use this template

1. Copy to `docs/runbook/<procedure-name>.md`
2. Fill in all sections, even if "N/A". A runbook with gaps is more dangerous than no runbook.
3. The first time you execute the procedure, follow the runbook exactly. If something doesn't match, fix the runbook, not your memory.
4. After every real incident, update the runbook with what you learned.
5. Runbooks beat tribal knowledge. Future-you on a Sunday at 11pm will thank you.
