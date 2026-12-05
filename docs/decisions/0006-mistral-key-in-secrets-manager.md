# ADR-0006: Store the Mistral API key in Secrets Manager

* **Status**: Accepted
* **Date**: 2026-11-23
* **Deciders**: Felix Emonds

## Context

The `process` Lambda needs the Mistral API key at runtime. ADR-0003 kept it as an SSM SecureString created out-of-band, so Terraform only built its ARN from the name. That made the parameter invisible to Terraform: it was not part of the module, a fresh account needed a manual step before the first apply, and the DB credentials already live in Secrets Manager, so the Lambda used two different secret stores.

The hard constraint stays the same: no secret value may enter Terraform code or state.

## Decision

We will store the Mistral API key in a Secrets Manager secret `mattinale/mistral-api-key`. Terraform creates the secret without a secret version, so the state only holds its metadata. The value is set after the first apply with `aws secretsmanager put-secret-value`. The Lambda reads it at runtime via `MISTRAL_SECRET_ARN`.

## Considered Alternatives

### Option A: SSM SecureString, created out-of-band (previous)
* Pro: free (standard parameter)
* Con: not managed by Terraform, ARN has to be assembled by hand, second secret store next to Secrets Manager

### Option B: Secrets Manager, value managed by Terraform
* Pro: fully declarative
* Con: the value ends up in code or state, violates the hard constraint

### Option C: Secrets Manager, empty secret managed by Terraform (picked)
* Pro: the secret is part of the module, its ARN is a normal resource reference, one secret store for all credentials, rotation possible later
* Con: about 0.40 USD per month
* Tipping factor: consistent with the RDS-managed DB secret and no manual pre-apply step

## Consequences

* **Positive**: no manual setup before the first apply, least-privilege IAM on a real resource ARN, one secret store.
* **Negative**: small fixed cost; the digest cannot summarize until the value is set after the first apply.
* **Neutral**: ADR-0003 stays valid for the choice of Mistral; only its note on where the key is stored is replaced by this ADR.

## References

* ADR-0003: Mistral as LLM
* `modules/mattinale/secrets.tf`
