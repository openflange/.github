# Contributing to OpenFlange

This is the default guide for repositories in the OpenFlange organisation. A
repository with its own `CONTRIBUTING.md` follows that file instead:

- [spec](https://github.com/openflange/spec/blob/main/CONTRIBUTING.md):
  specifications, schemas, RFCs and conformance fixtures. This is where the
  process is defined.
- [registry](https://github.com/openflange/registry/blob/main/CONTRIBUTING.md):
  listing, updating and deprecating a pipe.

The terms below are drafts, as they are in the spec repository.

## Where a change belongs

| Change | Where |
|---|---|
| Behaviour of the standard: a new feature, changed semantics, a new error code, a maturity change | An [RFC](https://github.com/openflange/spec/blob/main/rfcs/README.md) in `spec`, first |
| Wording, examples, conformance fixtures for behaviour that is already specified | Pull request to `spec` |
| A bug or missing feature in the Go SDK, runner or CLI | Issue or pull request in `openflange-go` |
| A pipe to list in the directory | One YAML record, by pull request to `registry` |
| The sites | Pull request to `websites` |

If an implementation and a specification disagree, the specification and its
fixtures are fixed first; no implementation is authoritative.

## Pull requests

1. Branch from `main`; one logical change per commit, with a
   [Conventional Commits](https://www.conventionalcommits.org/) subject.
2. Run the repository's own checks before opening the pull request (each
   README says how).
3. Do not describe anything as implemented, released or live unless it is.
4. Do not include secrets, tokens or personal data. Use synthetic data and
   reserved domains such as `example.com`.

Decisions are made as described in
[GOVERNANCE.md](https://github.com/openflange/spec/blob/main/GOVERNANCE.md).

## Licensing of contributions (draft)

A contribution is licensed under the same terms as the material it modifies;
each repository's `LICENSE` is authoritative. No contributor licence agreement
or Developer Certificate of Origin requirement has been decided. Contributions
do not grant, and are not granted, any trademark rights.

## Security

Do not report vulnerabilities in public; see [SECURITY.md](SECURITY.md).
