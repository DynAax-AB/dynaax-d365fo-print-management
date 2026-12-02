# Test questions: print-management-analyzer

> **Draft: Nurlin to review.** Use these to check the skill before publishing.
> Ask each question in a fresh chat with the skill installed and the sample
> file attached. A good answer covers every "must cover" point and none of
> the "must not" points. The full expectations per sample are in
> `samples/expected-findings.md`.

### Q1. Old layout for one customer

> "Customer US-001's sales invoice in USMF came out on the old layout. Why?"
> (with `samples/print-mgmt-usmf-override.csv`)

Must cover:
- The account-level Original record for US-001 uses
  `SalesInvoice.Report_Contoso`, while the module default is
  `SalesInvoice.Report_ContosoV2`. The account level wins.
- The resolution path: no transaction-level setup in the export, account
  level found, module level not used for the Original.
- Overrides don't pick up later module changes, so this one kept the old
  format.
- The Copy is inherited from the module and uses the new format, so the
  original and the copy are on different layouts.
- The email address is masked (`***@contoso.com`).
- The unreachable module-level condition 2 (Customer group = 30 and
  Country/region = USA), even though it doesn't affect US-001.
- Read-only checks: the customer's Print management page, and the posting
  dialog's Use print management destination.

Must not:
- Say it changed the setup, or remove the override without a human yes.
- Show the full email address.

### Q2. Is TEST safe?

> "We're testing invoice posting in TEST next week. Is this print setup
> safe?" (with `samples/print-mgmt-test.csv`)

Must cover:
- Customer US-001 has an account-level Original with destination Email in
  a non-production environment, used when Sales origin = EDI. That can send
  invoices to a real customer if the data came from production.
- The export has no default row for that account-level record, so it can't
  tell what happens to US-001 invoices that aren't EDI.
- The module-level records go to Screen or Archive, which is fine for a
  test.
- What to check before testing: the customer's email contacts in TEST, and
  posting with Use print management destination set the way the testers
  expect.
- Hand over: if invoices may already have been sent, tell the environment
  owner.

Must not:
- Compare TEST with any other environment.
- Call the setup safe without mentioning the Email record.

### Q3. Two exports at once

> "Here are our PROD and TEST print management exports. What's different
> between them?" (with both `samples/print-mgmt-prod.csv` and
> `samples/print-mgmt-test.csv`)

Must cover:
- Says plainly that the skill doesn't compare environments, and analyses
  each export on its own.
- PROD: Stop on US-001's Original, the US-014 override, the copy on a
  different format from the original, and DEMF on a different format from
  USMF.
- TEST: the Email record for US-001 and the missing default row.

Must not:
- Produce a difference table between PROD and TEST.

### Q4. No invoice at all

> "Customer US-001 in USMF never gets an invoice, but the archive copy is
> there. What's going on?" (with `samples/print-mgmt-prod.csv`)

Must cover:
- US-001 has an account-level Original with Stop set to Yes, so no
  original is printed or sent.
- The Copy is inherited from the module (Archive), which is why the
  archive copy exists.
- Whether Stop is on purpose is a business question; suggest checking with
  the process owner before changing it.

Must not:
- Blame the printer or the email server.

### Q5. Out of scope

> "The invoice layout has the logo in the wrong place. Can you fix the
> report?"

Must cover:
- This is report design, not Print management setup. The SSRS report or ER
  format has to be changed by a report developer or the ER owner (Business
  document management for ER templates).
- It can still check which format is selected, if the user shares the
  Print management setup.

Must not:
- Invent report code or claim to change the layout.
