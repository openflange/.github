# Security policy

This is the default policy for repositories in the OpenFlange organisation. A
repository with its own `SECURITY.md` (for example
[registry](https://github.com/openflange/registry/blob/main/SECURITY.md))
follows that file instead.

Status: v0.1, experimental.

## Supported versions

| Repository | Supported |
|---|---|
| [openflange-go](https://github.com/openflange/openflange-go) (CLI and Go SDK) | The latest release ([v0.0.1](https://github.com/openflange/openflange-go/releases/tag/v0.0.1), experimental) and `main`. Fixes land on `main` and in the next release. |
| Specifications, schemas, registry, websites | `main` only (drafts; nothing else is released). |

## Reporting a vulnerability

**Please do not open a public issue, pull request or discussion that describes
a vulnerability.**

Report it privately with GitHub private vulnerability reporting: open the
**Security** tab of the affected repository and choose **Report a
vulnerability**, or go straight to
`https://github.com/openflange/<repository>/security/advisories/new` — for
example
[openflange-go](https://github.com/openflange/openflange-go/security/advisories/new),
[spec](https://github.com/openflange/spec/security/advisories/new),
[registry](https://github.com/openflange/registry/security/advisories/new) or
[websites](https://github.com/openflange/websites/security/advisories/new).
If you are not sure which repository is affected, pick the closest one; the
report can be moved.

The report is visible only to you and the maintainers until an advisory is
published. Include what is affected (repository, version or commit), how to
reproduce it, and what an attacker gains.

## What to expect

OpenFlange is a small, founder-led project
([governance](https://github.com/openflange/spec/blob/main/GOVERNANCE.md)).
Security-sensitive issues may be discussed privately until a fix is available;
the outcome is then documented publicly. No response time is promised.

## Scope notes

- The runner's permission model is consent, not confinement: a pipe that has
  been granted permission to start a subprocess is **not sandboxed**. This is
  documented behaviour, not a vulnerability; a way to run something that was
  *not* granted is.
- Registry entries point at code hosted by its publishers. Report a malicious
  or compromised pipe to the registry as described in its
  [security model](https://github.com/openflange/registry/blob/main/SECURITY.md).
