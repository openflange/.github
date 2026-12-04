<p align="center">
  <a href="https://openflange.org/">
    <picture>
      <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/hero-narrow-dark.svg">
      <source media="(max-width: 600px)" srcset="assets/hero-narrow-light.svg">
      <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
      <img src="assets/hero-light.svg" width="100%" alt="OpenFlange — Different pipes. One standard. Six differently coloured pipes labelled R, Python, SQL, Go, HTTP and LLM bolt onto one flange, the shared OPENFLANGE.md contract, and continue as one pipeline: lowercase, then mask.">
    </picture>
  </a>
</p>

<p align="center">
  <b>OpenFlange</b> is an independent open standard for composable data processing: every step declares
  what it takes, what it gives and how to run it, so steps written in any language connect without glue code.
</p>

<p align="center">
  <a href="https://openflange.org/"><b>Read the standard</b></a>
  &nbsp;·&nbsp;
  <a href="https://openflange.dev/quickstart/"><b>Build a pipe</b></a>
  &nbsp;·&nbsp;
  <a href="https://openflange.com/"><b>Browse pipes</b></a>
</p>

> **Draft v0.1, experimental.** Expect breaking changes before 1.0. The first release, [v0.0.1](https://github.com/openflange/openflange-go/releases/tag/v0.0.1), installs with `go install`; prebuilt binaries are planned.

## The problem

Your R script, your SQL query and your Python service each do one step well. They do not plug together without glue code, because each has its own way of taking input, returning output and being run.

## The answer: one small contract per step

A **pipe** is a directory with an `OPENFLANGE.md`. The front matter is the contract (inputs, outputs, parameters, how to run it); the body is the documentation.

```markdown
---
spec: openflange.org/pipe/v0.1
id: lowercase
version: 0.1.0
inputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
outputs:
  text: {schema: {format: json-schema, definition: {type: string}}}
implementation: {type: expression, language: starlark, expression: text.lower()}
---
# Lowercase

Implements the [OpenFlange](https://openflange.org/) specification.
```

Pipes connect in a `pipeline.yaml`. Each node says where its inputs come from; nothing else is needed.

```yaml
spec: openflange.org/pipeline/v0.1
nodes:
  lowercase:
    pipe: ./pipes/lowercase
    inputs: {text: {from: inputs.email}}
  mask:
    pipe: ./pipes/mask-email
    inputs: {email: {from: lowercase.outputs.text}}
outputs:
  email: {from: mask.outputs.email}
```

Run it. Data goes to stdout, diagnostics to stderr:

```console
$ printf '"Alice@Example.COM"\n' | openflange run pipeline.yaml
"a***e@example.com"
completed in 277µs — email: 1 record
```

<p align="center">
  <picture>
    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/pipeline-narrow-dark.svg">
    <source media="(max-width: 600px)" srcset="assets/pipeline-narrow-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="assets/pipeline-dark.svg">
    <img src="assets/pipeline-light.svg" width="100%" alt="The example pipeline: the string &quot;Alice@Example.COM&quot; enters on stdin, passes through the pipe lowercase (a Starlark expression) and the pipe mask-email (a Starlark script), and leaves on stdout as &quot;a***e@example.com&quot;.">
  </picture>
</p>

Both files are condensed from [`examples/email`](https://github.com/openflange/openflange-go/tree/main/examples/email) in the reference implementation, which adds descriptions, parameters and tests. To run the original:

```sh
go install github.com/openflange/openflange-go/cmd/openflange@v0.0.1
git clone --branch v0.0.1 https://github.com/openflange/openflange-go && cd openflange-go
printf '"Alice@Example.COM"\n' | openflange run ./examples/email/normalize-and-mask-email
```

Here both pipes are Starlark and run in-process. The contract is the same when the step is an R or Python script, a DuckDB query, a Go or Node.js program, an HTTP service or an LLM call: see the [runnable examples](https://github.com/openflange/openflange-go/tree/main/examples#readme).

## Where it runs

The same pipe, unchanged, in four places.

| Where | How | Status |
|---|---|---|
| **Terminal** | [`openflange run`](https://openflange.dev/cli/): stdin to stdout, like any Unix filter | Available from source |
| **HTTP** | `openflange serve` exposes a pipe over the [HTTP Pipe Protocol](https://openflange.org/http/v0.1/); a remote pipe is a pipeline node like any other | Available from source |
| **Query** | Pipes called from a [TugQL](https://tugql.org/docs/pipes/) query | In development: table form implemented but unreleased, scalar form [proposed](https://github.com/openflange/spec/blob/main/rfcs/0002-pipes-as-query-functions.md) |
| **Canvas** | [DataTug](https://datatug.app), a visual pipeline builder and runner | In development: not yet released |

## Repositories

| Repository | What it is | Start here |
|---|---|---|
| [**spec**](https://github.com/openflange/spec) | The specifications, their JSON Schemas, the RFCs and the portable conformance fixtures | [Specifications](https://openflange.org/specs/) |
| [**openflange-go**](https://github.com/openflange/openflange-go) | Reference implementation in Go: SDK, streaming runner, the `openflange` CLI and the 28 standard pipes | [Quickstart](https://openflange.dev/quickstart/) |
| [**registry**](https://github.com/openflange/registry) | The public directory of pipes as a Git repository: one YAML record per pipe, changed by pull request | [List a pipe](https://github.com/openflange/registry/blob/main/CONTRIBUTING.md) |
| [**websites**](https://github.com/openflange/websites) | Source of [openflange.org](https://openflange.org/), [openflange.dev](https://openflange.dev/) and [openflange.com](https://openflange.com/) | [README](https://github.com/openflange/websites#readme) |

## What people use it for

- **Ad-hoc ETL**: chain a source, a few transformations and a sink from the terminal, with bounded memory and backpressure.
- **Wrapping a script as a reusable step**: keep the [R script](https://openflange.dev/examples/r-summary/) or [SQL query](https://openflange.dev/examples/duckdb-sql/) you already have and add one file.
- **Batch calls to expensive APIs**: declare a [batch mode](https://github.com/openflange/openflange-go/blob/main/docs/performance.md#batch-mode) and receive many records per call instead of one.
- **LLM steps with tests**: [route data with a language model](https://openflange.dev/examples/llm-routing/) behind an ordinary contract, tested against a mock provider.
- **Reproducible runs**: [portable tests](https://openflange.org/test/v0.1/) travel with the pipe, and a [lockfile](https://openflange.org/lock/v0.1/) pins every reference by version and integrity.

## Status and principles

- **Draft v0.1, experimental.** Every feature carries a maturity label. Nothing becomes `stable` until [two independent implementations](https://openflange.org/governance/) pass the conformance fixtures.
- **Vendor-neutral.** The standard is independent of any product. Products built on it, including the founder's, consume the published contracts and get no private extension points.
- **Small specifications.** Ten documents (pipe, pipeline, CLI, HTTP, registry, standard library, tests, lockfile, package index, layout), each versioned on its own.
- **Honest about what exists.** A runner refuses what it does not implement, and nothing is described as released until it is.
- **Licences.** Specifications and documentation are CC BY 4.0; schemas, conformance fixtures, the Go implementation and the websites are Apache-2.0; registry metadata is CC0 1.0. Authors of pipes choose their own licence.
- **The name.** "OpenFlange" is a working name. No trademark search or clearance has been performed, and nothing here claims one. See the draft [brand policy](https://github.com/openflange/spec/blob/main/BRAND.md).

## Contributing

- **Change the standard**: small fixes are pull requests; anything that changes behaviour starts as a public [RFC](https://github.com/openflange/spec/blob/main/rfcs/README.md). See [CONTRIBUTING](https://github.com/openflange/spec/blob/main/CONTRIBUTING.md).
- **List a pipe**: add one YAML record to the [registry](https://github.com/openflange/registry/blob/main/CONTRIBUTING.md) by pull request. Your code stays where you host it.
- **Build an implementation**: run the [conformance fixtures](https://github.com/openflange/spec/tree/main/conformance#readme) and report what is ambiguous. A second implementation is what the standard needs most.
- **Governance**: founder-led during v0.x, with every normative change made in public. See [Governance](https://openflange.org/governance/).
- **Security**: please do not open a public issue for a vulnerability. See the [security policy](https://github.com/openflange/.github/blob/main/SECURITY.md).

---

<p align="center">
  <a href="https://openflange.org/">openflange.org</a> (standard)
  &nbsp;·&nbsp;
  <a href="https://openflange.dev/">openflange.dev</a> (developers)
  &nbsp;·&nbsp;
  <a href="https://openflange.com/">openflange.com</a> (directory)
</p>
