# Contributing

Thanks for helping. An answer about Print management is only useful if it
picks the right setting, so every change is checked by someone who sets up
F&O documents every day.

## Ways to help

- **Report a wrong answer.** Open an issue with a small made-up export,
  what you asked, what the skill said and what it should have said. Never
  paste customer names, email addresses or environment names.
- **Improve the notes.** Fix a menu path, a field name or a rule in
  `skills/print-management-analyzer/references/`.
- **Add a check.** Open an issue first to agree on it. A new check goes in
  the list in `SKILL.md`, in `references/print-management-hierarchy.md`,
  and, if a script can spot it, in `scripts/check_print_setup.py` with its
  own flag code.
- **Add a sample.** A small export that shows one or two problems.

## Samples

Samples are in `samples/`, one CSV file per environment, with the columns in
`skills/print-management-analyzer/references/export-format.md` (required
columns first, in that order). Each sample needs a section in
`samples/expected-findings.md` with:

```markdown
## my-sample.csv

- **Scenario:** the question a user would ask
- **Effective setting:** what the answer must conclude
- **Resolution path:** level by level
- **Must find:** the findings the answer can't miss
- **Must not:** what would make the answer wrong
- **Script flags:** the flag codes the script prints, or none
```

Use Microsoft demo names (USMF, DEMF, US-001, Contoso) and made-up report
formats and email addresses. Keep the "synthetic" notice.

## Rules for content

- **Your own words.** Don't copy text from Microsoft Learn, blogs or books.
  Link to the source instead. Skills link only to Microsoft Learn.
- **No customer data.** No customer names, email addresses, printer names
  from a real site, environment names or tenant IDs.
- **One environment at a time.** The skill doesn't compare environments.
- **Read-only.** The skill never changes F&O. Suggested changes need the
  process owner's yes and a sandbox test first.
- **Say when you're not sure.** Leave a comment in the file:
  `<!-- REVIEW: what needs checking -->`.
- **No product promotion.** No links to paid products or services.
- **Plain English.** Short sentences, no em or en dashes.

## Check your changes

With Python 3 installed:

```bash
python3 tests/check_skills.py
```

This checks the skill frontmatter and sections, the test questions, the
links, that every sample has the documented columns and expected findings,
and that the script prints the expected flags for each sample. To also check
that every link still opens:

```bash
python3 tests/check_skills.py --online
```

The same checks run on every pull request.

## Review

The maintainer reviews every pull request and may run the samples through
the skill. When the notes have been checked, the skill's status changes to
`reviewed` and `checked-against` names the F&O version.
