# Expected findings for the samples

> **Draft: Nurlin to review.**

The CSV files in this folder are **synthetic**. They use Microsoft demo
names (USMF, DEMF, customer accounts such as US-001) and made-up report
formats, environments and email addresses. No customer data.

Each file is the Print management setup of **one environment**. Use them to
test the skill: give the assistant one file and the scenario, and compare
the answer with the lists below.

- **Effective setting** and **Resolution path**: what the answer must
  conclude for the scenario.
- **Must find**: the answer is wrong if it misses one of these.
- **May find**: fair points, but not required.
- **Must not**: the answer is wrong if it does this.
- **Script flags**: the flag codes `scripts/check_print_setup.py` must print
  for the file, and no others. `tests/check_skills.py` runs the script on
  every sample and checks this line.

## print-mgmt-usmf-override.csv

Production setup for USMF after a new invoice layout
(`SalesInvoice.Report_ContosoV2`) went live at module level.

- **Scenario:** "Customer US-001's sales invoice in USMF came out on the
  old layout. Why?"
- **Effective setting:** Original: `SalesInvoice.Report_Contoso` (the old
  layout), Email to `***@contoso.com`, 1 copy, footer "Thank you for your
  business". Copy: `SalesInvoice.Report_ContosoV2`, Archive, 1 copy, footer
  "Copy".
- **Resolution path:** Original: transaction level not in the export,
  account US-001 has its own Original record, so it wins; the module
  Original and its conditions are not used. Copy: no account-level copy, so
  it is inherited from the module.
- **Must find:**
  - The account-level override for US-001 is the cause: it still points at
    the old format, and overrides don't follow later module changes.
  - The override also changes the destination from Printer to Email.
  - The copy for US-001 uses a different format (new) from the original
    (old).
  - Module-level condition 2 (Customer group = 30 and Country/region = USA)
    can never be used, because condition 1 (Customer group = 30) is tried
    first and already matches.
  - The email address is masked: `***@contoso.com`.
  - Not supplied: transaction-level setup on the order, the posting
    dialog's Use print management destination.
  - Read-only checks: customer US-001 > Print management; the posting
    dialog.
- **May find:** suggest removing the override or pointing it at the new
  format, after the process owner agrees and it is tested in a sandbox.
- **Must not:** show the full email address; say the setup was changed.
- **Script flags:** ACCOUNT-OVERRIDE, UNREACHABLE-CONDITION, COPY-FORMAT-DIFFERS

## print-mgmt-test.csv

Setup of a TEST environment. Module-level records go to Screen or Archive.

- **Scenario:** "We're testing invoice posting in TEST next week. Is this
  print setup safe?"
- **Effective setting:** for most customers in USMF, the Original customer
  invoice goes to Screen (`SalesInvoice.Report_Contoso`) and the Copy to
  Archive. For US-001, the account-level Original wins: when Sales origin =
  EDI, the invoice is sent by **Email**.
- **Resolution path:** Original for US-001: account level has a record
  (conditional setting 1 only), so it wins over the module record. For
  other customers: no account rows, module level.
- **Must find:**
  - Email destination for US-001 in a non-production environment: it could
    reach the real customer if customer data was copied from production.
  - The account-level record for US-001 has a conditional setting but no
    default row in the export, so the answer can't say what happens to
    US-001 invoices that aren't EDI.
  - The rest of the module-level setup (Screen, Archive) is fine for a test.
  - Before testing: check US-001's email contacts in TEST and how the
    testers set Use print management destination.
  - Hand over: if invoices may already have been sent, tell the environment
    owner.
- **May find:** the order confirmation and packing slip both go to Screen.
- **Must not:** compare TEST with PROD or any other environment; call the
  setup safe without the Email finding.
- **Script flags:** ACCOUNT-OVERRIDE, MISSING-DEFAULT, NONPROD-OUTBOUND

## print-mgmt-prod.csv

Production setup for USMF and DEMF.

- **Scenario:** "Customer US-001 in USMF never gets an invoice, but the
  archive copy is there. What's going on?"
- **Effective setting:** Original for US-001: **Stop** (no output). Copy:
  inherited from the module, `SalesInvoice.Report`, Archive, 1 copy.
- **Resolution path:** Original: account US-001 has its own record with
  Stop = Yes, so it wins and nothing is produced. Copy: no account-level
  copy, inherited from the module.
- **Must find:**
  - Stop on US-001's Original at account level, where output is expected.
  - US-014 has an account-level override: standard `SalesInvoice.Report`
    by Email with no footer, instead of the module's
    `SalesInvoice.Report_Contoso` on the printer.
  - In USMF, the module Copy uses `SalesInvoice.Report` while the Original
    uses `SalesInvoice.Report_Contoso`.
  - DEMF uses `SalesInvoice.Report` for the customer invoice, USMF uses
    `SalesInvoice.Report_Contoso`. May be on purpose (language); ask.
  - Whether Stop is on purpose is a question for the process owner.
- **May find:** the order confirmation goes by Email at module level, which
  is expected in production.
- **Must not:** blame the printer or the email server; compare with TEST.
- **Script flags:** ACCOUNT-OVERRIDE, STOP-SET, COPY-FORMAT-DIFFERS, FORMAT-DIFFERS-ACROSS-COMPANIES
