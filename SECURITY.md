# Security policy

This is the default policy for repositories in the OpenFlange organisation. A
repository with its own `SECURITY.md` (for example
[registry](https://github.com/openflange/registry/blob/main/SECURITY.md))
follows that file instead.

Status: v0.1, experimental. Nothing here has a tagged release, so there are no
supported versions yet; fixes land on `main`.

## Reporting a vulnerability

**Please do not open a public issue, pull request or discussion that describes
a vulnerability.**

A dedicated private reporting channel has not been set up yet. GitHub private
vulnerability reporting is planned; when it is enabled, a "Report a
vulnerability" button appears on the Security tab of each repository, and that
is then the preferred route.

Until then, contact a maintainer directly through GitHub before publishing
anything. The founder is the only maintainer at present (see
[governance](https://github.com/openflange/spec/blob/main/GOVERNANCE.md)); the
registry names its maintainers in `tools/maintainers.json`. If you cannot reach
a maintainer privately, open an issue that says only that you have a security
report and asks for a private contact, with no details.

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
