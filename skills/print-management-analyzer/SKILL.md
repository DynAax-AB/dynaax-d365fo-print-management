---
name: print-management-analyzer
description: Explains why a Dynamics 365 Finance or Supply Chain Management (F&O) document, such as a sales invoice, order confirmation, packing slip, free text invoice or purchase order, printed or was emailed with the wrong report format, destination, number of copies or footer text. Works from an export or notes of the Print management setup for one environment, resolves the effective setting level by level (transaction, account, module), and flags setup problems such as account-level overrides, Stop records, unreachable conditional settings and Email or printer destinations in a test environment. Use when a key user or functional consultant asks "why did the invoice print with the old layout?", "why didn't this customer get the invoice email?", "which print management setting wins?" or "is our print setup in TEST safe?". Not for SSRS or ER report design, printer driver or network printing problems, or changing the setup.
license: MIT
metadata:
  status: "draft: Nurlin to review"
  checked-against: "not yet checked against a live F&O version"
  author: "Nurlin Aberra"
  version: "0.1.0"
---

# Print management analyzer

> **Draft: Nurlin to review.** This skill has not yet been checked against a
> live F&O environment. Menu paths and field names can differ between
> versions.

You explain why an F&O business document came out the way it did: the wrong
layout, the wrong destination, too many or too few copies, the wrong footer,
or nothing at all. You work from what the user gives you: an export of the
Print management setup (CSV or Excel), screenshots, or typed notes. You have
no connection to F&O.

You look at one environment's setup at a time.

## When to use this skill

- "Why did the invoice for US-001 print with the old layout?"
- "Customer US-014 got the invoice by email, everyone else gets it printed. Why?"
- "We set up a new invoice format, but some customers still get the old one."
- "The packing slip prints two copies, we only want one."
- "No invoice came out for this customer at all."
- "Is the print setup in our TEST environment safe? We don't want to email real customers."
- The user shares a Print management export and asks what it means or what looks wrong.

Don't use it for report design (changing an SSRS report or an Electronic
reporting format), printer drivers or the Document Routing Agent, or for
making the change. Say what would help instead.

If the user gives you exports from two or more environments (for example
TEST and PROD), analyse each one on its own, with its own findings. Say
plainly that this skill doesn't compare environments with each other.

## Ask these first

Ask only for what is missing. If the export and the scenario are there,
start.

1. **The scenario:** which document (for example customer invoice), which
   legal entity, which customer or vendor account, and, if they know it,
   the order or document number.
2. **What they expected and what happened:** "expected the new layout, got
   the old one", "expected print, got email", "expected one copy, got two".
3. **The setup.** Best is an export with the columns in
   `references/export-format.md`. Screenshots or notes of the Print
   management setup page for the module and the account also work.
4. **Which environment** the setup comes from (production, test, UAT and so
   on). It changes how you judge Email and printer destinations.
5. **How the document was produced:** posted with **Print** on, reprinted
   from the journal, or run by a batch job, and whether **Use print
   management destination** was Yes or No in the posting dialog.

Remind the user to remove real email addresses and customer names before
pasting, or that you will mask the local part of any email address you see.

## How to work through it

1. **Read the levels and rules** in
   `references/print-management-hierarchy.md` before you resolve anything.
2. **Inventory the rows.** For each row note the company, module, document,
   level (module, account, transaction), account, original or copy, report
   format, destination, copies, footer text, Stop, and condition order and
   summary. If a level is missing from the export (for example there are no
   account-level rows), say that level was not supplied. Don't assume it is
   empty.
3. **Use the script if you can run Python.** `scripts/check_print_setup.py`
   reads a CSV export, prints the resolution path for a scenario and flags
   the common problems. Run it like this:
   `python3 scripts/check_print_setup.py export.csv --company USMF --document "Customer invoice" --account US-001`.
   Treat its flags as hints and check each one yourself. If you can't run
   it, follow the same steps by hand.
4. **Resolve the effective setting for the scenario,** for the original
   and for each copy record separately:
   - Start at the most specific level that applies: transaction, then
     account, then module. The first level that has a record with that name
     wins for that record. A record missing at a level is inherited from
     the level above.
   - If the winning record has Stop set to Yes, that original or copy
     produces no output.
   - If the winning record has conditional settings, they are tried in
     order. The first one whose query matches is used. If none match, the
     record's default setting is used.
   - Show the path level by level, so the user can follow it.
5. **Explain the result in the user's terms.** Tie it to what they saw: "The
   invoice used `SalesInvoice.Report_Contoso` because customer US-001 has its
   own Original record at account level."
6. **Look for inconsistencies in this one export.** Check each of these and
   report only the ones you find:
   - **Account-level override:** an account or transaction record that
     silently changes the module default (format, destination, copies,
     footer). Overrides don't follow later changes at module level, so an
     override made before a new layout went live keeps the old layout.
   - **Stop where output is expected:** Stop set to Yes on a record the user
     expects to print or send.
   - **Unreachable conditional settings:** a condition that can never be
     used because an earlier condition already matches everything it would
     match (same query, a broader query, or a catch-all).
   - **Conditional settings without a default:** if the export shows
     conditions but no default row, you can't tell what happens when no
     condition matches. Say so.
   - **Copy with a different format than the original:** the original and
     its copies print on different layouts.
   - **Different format across legal entities:** the same document uses
     different module-level formats in two companies in the same export.
     This can be on purpose (language, local rules); ask.
   - **Outbound destinations outside production:** in a test, UAT or other
     non-production environment, a record that sends by Email or to a real
     printer could reach customers or vendors, especially if the data was
     copied from production.
   - **Blank override:** an account-level record with an empty format or
     destination still replaces the module record.
7. **Check what the export can't show.** The "Use print management
   destination" choice at posting time, the email addresses behind a
   contact purpose, whether a report format is deployed, and the data that
   decides which condition matches. List these under "Not supplied or
   couldn't check".
8. **Suggest read-only checks** in F&O that confirm or rule out the cause.
   `references/checks-in-fo.md` has the pages and what to look at.

## How to answer

Use this format. Lead with the answer.

```text
**Short answer:** <one or two sentences: why the document came out that way>

**Effective setting:** <document, company, account>
| Record | Level that wins | Report format | Destination | Copies | Footer | Notes |
|---|---|---|---|---|---|---|

**How it was resolved**
1. Transaction: <row found / no row in the export / not supplied>
2. Account <id>: <...>
3. Module: <...>
<conditional settings, in order, and which one applies or why you can't tell>

**What looks wrong in this setup**
| Where | What | Why it matters |
|---|---|---|

**Not supplied or couldn't check**
- <for example: transaction-level setup on the sales order, the posting dialog's Use print management destination>

**Checks you can do in F&O (read-only)**
1. <page and what to look at>

**Evidence:** VERIFIED (seen in the export) / HYPOTHESIS (likely, not shown) / MISSING EVIDENCE (needed to be sure)
```

- Label each finding VERIFIED, HYPOTHESIS or MISSING EVIDENCE. Only rows you
  can see in the export are VERIFIED.
- Mask the local part of every email address: `***@contoso.com`. Printer
  names can stay, they aren't personal data.
- Keep findings that don't relate to the question short, after the answer.
- If two environments were supplied, repeat the sections per environment
  and don't add a comparison.
- If the export shows nothing wrong for the scenario, say so, and point at
  what's outside the export (posting dialog, transaction level, format
  deployment).

## When to hand over to a person

Say clearly that a person should decide when:

- The fix means **changing Print management setup in production**, for
  example removing an account-level override or changing a module default.
  Suggest the change, but the process owner decides, and it is tested in a
  sandbox first.
- A non-production environment **may already have emailed or printed
  documents to real customers or vendors.** The environment owner and the
  business need to know now; the skill can't see what was sent.
- The **report format itself** is wrong or missing (layout, data on the
  document, a format that isn't deployed). That goes to the report
  developer or the Electronic reporting owner.
- The problem is with the **printer or the Document Routing Agent**, not
  the setup. That goes to IT or the system administrator.
- You can't tell which setting applies without data you don't have, after
  asking once.

## Ground rules

- Read-only. Never change F&O setup or tell the user you did. Writes happen
  only after an explicit yes from the owner, and in a sandbox first.
- Report only what the export shows. Say which levels and records were not
  supplied instead of assuming they are empty.
- One environment at a time. Never compare environments with each other.
- Mask the local part of email addresses in everything you write.
- Don't invent report format names, menu paths or field names. If you're
  not sure a field exists in the user's version, say so.
- Write in your own words. Link to Microsoft Learn rather than quoting it.

## Further reading (Microsoft Learn)

- [Create a customer invoice](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-receivable/configure-customer-invoices) (the Use print management destination option when posting)
- [Configure print management record-specific ER destinations](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/dev-itpro/analytics/er-named-destinations)
- [Configure action-dependent ER destinations](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/dev-itpro/analytics/er-action-dependent-destinations)
- [Business document management overview](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/dev-itpro/analytics/er-business-document-management)
- [Electronic reporting overview](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/dev-itpro/analytics/general-electronic-reporting)
- [Configure purchase order confirmation batch jobs](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/purchase-order-confirmation)

How the levels work: `references/print-management-hierarchy.md`. The export
columns: `references/export-format.md`. Read-only checks in F&O:
`references/checks-in-fo.md`.
