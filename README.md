# D365 F&O Print management analyzer

[![Check skills](https://github.com/DynAax-AB/dynaax-d365fo-print-management/actions/workflows/check.yml/badge.svg)](https://github.com/DynAax-AB/dynaax-d365fo-print-management/actions/workflows/check.yml)
![Status: draft for review](https://img.shields.io/badge/status-draft%20for%20review-orange)
![Read only](https://img.shields.io/badge/access-read%20only-2ea44f)
[![Works with Claude and Copilot Studio](https://img.shields.io/badge/works%20with-Claude%20%C2%B7%20Copilot%20Studio-8A2BE2)](docs/install.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**"Why did the invoice print with the old layout?"**

A free AI skill for Dynamics 365 Finance and Supply Chain Management (F&O)
that answers that question. Give it an export or notes of your Print
management setup and say what went wrong: a sales invoice on the old
layout, an order confirmation emailed instead of printed, two copies of a
packing slip, a purchase order that never came out. It works out which
setting won, level by level, explains why, and points at what looks wrong in
the setup.

> **Status: draft.** The skill is waiting for review by an experienced F&O
> functional consultant before the first release. Check its answers in F&O
> before you change anything.

## What problem this solves

Print management decides the report format, destination, number of copies
and footer of every sales and purchase document. The setup sits on three
levels (module, customer or vendor, and the single order), each with an
original, copies and conditional settings. When one document comes out
wrong, someone has to click through all of it to find the one record that
won.

Usually it's one of a few things: an override on one customer made years
ago, a Stop on a record, a conditional setting that can never be reached, a
copy on a different layout from the original, or the "Use print management
destination" choice when posting. And in a test environment, an Email
destination that can reach real customers.

This skill teaches an AI assistant to walk the levels the way F&O does and
check for those problems, from a file. It needs **no connection to F&O**
and never changes anything.

## How it works

```mermaid
flowchart LR
    user["🧑‍💼 <b>Key user or consultant</b><br/>a document printed<br/>or emailed wrongly"]
    setup["📄 <b>Print management setup</b><br/>an export, screenshots<br/>or notes, one environment"]
    ai["🤖 <b>AI assistant</b><br/>Claude, Claude Code<br/>or Copilot Studio"]
    skill["🧩 <b>print-management-analyzer</b><br/>levels, records, conditions<br/>and setup checks"]
    answer["📝 <b>Answer</b><br/>the setting that won and why,<br/>what looks wrong, checks to do"]
    owner["👩‍💼 <b>Process owner</b><br/>decides on any change"]

    user --> setup --> ai
    skill -- "loaded for<br/>print questions" --> ai
    ai --> answer
    answer -- "read-only checks<br/>in F&O" --> user
    answer -.-> owner

    classDef people fill:#fce7f3,stroke:#db2777,stroke-width:2px,color:#0f172a
    classDef input fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#0f172a
    classDef ai fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#0f172a
    classDef skill fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#0f172a
    classDef output fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#0f172a
    class user,owner people
    class setup input
    class ai ai
    class skill skill
    class answer output
```

The skill is instructions, reference notes and a small Python script for
the AI assistant. It never connects to F&O. It looks at one environment's
setup at a time.

## What it checks

| Check | For example |
|---|---|
| Which setting wins | Transaction, then customer or vendor, then module, for the original and each copy |
| Conditional settings | Tried in order, the first match is used, otherwise the default |
| Account-level overrides | US-001 still on the old invoice layout after the new one went live |
| Stop where output is expected | No original invoice for one customer, only the archive copy |
| Unreachable conditions | "Customer group = 30 and USA" listed after "Customer group = 30" |
| Copy on a different format | The original on the new layout, the copy on the old one |
| Different format per legal entity | USMF and DEMF on different invoice designs in the same export |
| Risky destinations outside production | Email or a real printer in TEST that could reach customers |

Every finding is labelled **VERIFIED** (seen in the setup), **HYPOTHESIS**
(likely) or **MISSING EVIDENCE** (needed to be sure). Email addresses are
masked (`***@contoso.com`). The answer ends with read-only checks to do in
the Print management setup page and the posting dialog.

The rules are in
[print-management-hierarchy.md](skills/print-management-analyzer/references/print-management-hierarchy.md),
and the export columns in
[export-format.md](skills/print-management-analyzer/references/export-format.md).

## Example

A real answer from Claude following the draft skill, for
[samples/print-mgmt-usmf-override.csv](samples/print-mgmt-usmf-override.csv)
and the question *"Customer US-001's sales invoice in USMF came out on the
old layout. Why?"*:

![Claude explaining why customer US-001's invoice used the old layout](docs/images/example-wrong-layout.png)

## Try it on the samples

[samples/](samples/) has three made-up exports, each from one environment:
a production setup with a customer override after a layout change, a
production setup with a Stop and a second override, and a test setup with an
Email destination. [expected-findings.md](samples/expected-findings.md)
lists what a good answer must find in each. Give the assistant one and
compare.

With Python 3 you can also run the check script directly:

```bash
python3 skills/print-management-analyzer/scripts/check_print_setup.py \
  samples/print-mgmt-usmf-override.csv --company USMF \
  --document "Customer invoice" --account US-001
```

## Install

**Claude (web or desktop app):** download `print-management-analyzer.zip`
from Releases, then Customize > Skills > + > Create skill > Upload a skill.

**Claude Code:**

```text
/plugin marketplace add DynAax-AB/dynaax-d365fo-print-management
/plugin install d365fo-print-management@d365fo-print-management
```

Then, in a folder with your export: *"Why did customer US-001's invoice
print on the old layout? The setup is in print-setup.csv."*

**Copilot Studio:** upload the skill to your agent under Build > Skills > Add
skill > Upload a skill. The install guide shows how to package it.

Full steps: [docs/install.md](docs/install.md).

## Accuracy

- The notes are written from scratch and link to
  [Microsoft Learn](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/dev-itpro/analytics/er-named-destinations)
  for the official documentation. Points still to be confirmed are marked
  `REVIEW` in the files.
- The skill tells the assistant to report only what the setup shows, to say
  which levels weren't supplied, and never to say it changed anything.
- It works on one environment at a time and doesn't compare environments.
- An answer doesn't replace a test in a sandbox before you change setup in
  production.
- This is a community project. It isn't affiliated with or endorsed by
  Microsoft.

Wrong answer, or a problem it missed? Please
[open an issue](CONTRIBUTING.md#ways-to-help).

## Contributing

Fixes, new checks and new samples are welcome. See
[CONTRIBUTING.md](CONTRIBUTING.md) for the formats and the checks to run.

## Licence

[MIT](LICENSE). Free to use, change and share.
