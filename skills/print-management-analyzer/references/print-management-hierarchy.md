# How Print management decides what to print

> **Draft: Nurlin to review.** Working notes for this skill, written in our
> own words. Check them against Microsoft Learn and a test environment before
> you use them in a customer deliverable.

Microsoft Learn's fullest description of how the levels, records and
conditional settings work together is an archived Dynamics AX 2012 article:
[About print management processing](https://learn.microsoft.com/en-us/previous-versions/dynamicsax-2012/appuser-itpro/about-print-management-processing).
The current F&O pages show the same model (module and account records,
Override, Original and Copy records) in
[Configure print management record-specific ER destinations](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/dev-itpro/analytics/er-named-destinations).

<!-- REVIEW: the processing rules below come mainly from the archived AX 2012 article. Confirm on a current F&O version that they still hold. -->

## Where the setup lives

Print management is set per legal entity, on the **Print management setup**
page. You open it from three places:

| Level | Where to open it | Applies to |
|---|---|---|
| Module | The module's **Setup > Forms > Form setup** page, then **Print management**. For example **Accounts receivable > Setup > Forms > Form setup**. | Every document of that type in the legal entity |
| Account | The customer or vendor record, **Print management** on the Action Pane | Documents for that one customer or vendor |
| Transaction | The order or invoice itself, **Print management** on the Action Pane (for example on a free text invoice, on the **Invoice** tab) | That one order or document |

Modules with their own Form setup include Accounts receivable (sales
documents such as order confirmation, packing slip and invoice, and free
text invoices), Accounts payable and Procurement and sourcing (purchase
documents), and Project management and accounting (project invoices).

<!-- REVIEW: confirm the exact menu paths per module in a current version. Learn confirms "Accounts payable > Setup > Forms" for the purchase order Print management setup page, and the AX 2012 article lists Accounts receivable, Accounts payable, Procurement and sourcing, and Project management and accounting > Setup > Forms > Form setup. -->

## Which level wins

The levels go from most specific to least specific:

1. **Transaction:** set on the individual order or document.
2. **Account:** set on the customer or vendor.
3. **Module:** the default for the legal entity.

For each record (the Original and each Copy, by name), F&O uses the most
specific level that has that record. A record that a level doesn't have is
inherited from the level above. In the page, inherited records show a
different icon from records created or overridden at that level.

<!-- REVIEW: Learn describes module, account and transaction levels and overrides at account and transaction level. Confirm that a transaction-level record always beats an account-level record with the same name. -->

### Overrides are a snapshot

At account or transaction level you can **Override** an inherited record.
The override is a separate record with the same name. Later changes to the
module record **don't flow into it**. This is the classic cause of "the new
layout went live, but one customer still gets the old one": the customer's
override was made before the change and still points at the old format.

An override that was left with blank or default values still replaces the
module record for that account.

<!-- REVIEW: confirm that an override left with blank values replaces the parent rather than falling back to it, and whether an override of an Original record also replaces the module record's conditional settings for that account. -->

## Original and copy records

Each document has an **Original** record by default. You can add **Copy**
records, each with its own name. Each record has its own:

- report format,
- destination (screen, printer, email, file, archive and so on),
- number of identical copies,
- footer text (with translations per language),
- conditional settings.

So the original can go to email on the new layout while a copy prints on
the old layout. That is a common source of "half the documents look wrong".

At account level you can also **Copy** an inherited record to add an extra
copy that only this account gets.

<!-- REVIEW: confirm the list of destination types in the current Print destination settings dialog (Screen, Printer, File, Email, Archive). -->

## Stop

Nurlin's export uses a **Stop** column (Yes or No) for a record that is set
to produce no output. If the winning record for the scenario has Stop set to
Yes, that original or copy is not printed or sent.

<!-- REVIEW: confirm the name of this option on the Print management setup page in the current version (for example a Suspend check box) and how it shows in an export. AX 2012 also had a "Default setting" check box: when it is cleared, the record only prints if a conditional setting matches. -->

## Conditional settings

An Original or Copy record can have **conditional settings**, each with a
query (for example "Customer group = 30"). You can't put a conditional
setting on a document directly, only on an Original or Copy record.

- The queries are tried **in the order the settings are listed**.
- The **first** setting whose query matches is used. The rest are not
  looked at.
- If none matches, the record's default setting is used.

So order matters. A broad condition listed before a narrow one makes the
narrow one unreachable. For example, "Customer group = 30" listed before
"Customer group = 30 and Country/region = USA" means the second one is never
used.

Many conditional settings and complex queries can slow down posting.

<!-- REVIEW: AX 2012 allowed up to 19 conditional settings per record. Confirm the limit and the first-match rule on a current version. -->

## Report format

The **Report format** points at either:

- an **SSRS report design**, for example `SalesInvoice.Report` or a
  customer-specific design such as `SalesInvoice.Report_Contoso` that a
  developer added, or
- an **Electronic reporting (ER) format**, often managed through
  **Business document management**, where business users edit Word or
  Excel templates.

A format that isn't deployed or imported in an environment can't be
selected there. If the export shows a blank format where one is expected,
ask whether the format exists in that environment.

When an ER format is selected, the destination can come from the ER
destinations set for that format. From version 10.0.21, a named ER
destination can be set per Print management record, if the feature is
turned on.

## Use print management destination

When a document is posted with **Print** on, the posting dialog has a **Use
print management destination** option:

- **Yes:** F&O uses the destinations from the Print management setup
  (transaction, account or module).
- **No:** F&O uses the destination picked in **Printer setup** in that
  dialog.

So the same setup can give different results for two users, or for a user
and a batch job, depending on this option. For ER formats, when the option
is Yes, the default ER destinations are used and manual changes in the
dialog are ignored. For the purchase order confirmation batch job, Learn
notes that Yes always uses the After print behaviour.

## Common causes of a wrong printout

| What the user sees | Likely cause | Where to look |
|---|---|---|
| Old layout for one customer | Account-level override still on the old format | Customer > Print management |
| Old layout for one order | Transaction-level setup on the order | The order > Print management |
| Email instead of print (or the reverse) for one customer | Account-level override with a different destination | Customer > Print management |
| Different result for two users | Use print management destination differs in the posting dialog | The posting dialog, or the batch job's settings |
| No document at all | Stop on the winning record, or a record that only prints when a condition matches | The winning record and its conditions |
| Original and copy look different | Copy record on a different report format | Module and account records |
| A condition never applies | An earlier condition already matches | Order of the conditional settings |
| Wrong footer | Footer text on the winning record, or a missing translation for the document language | The winning record's footer text |
| Format blank or not available | Format not deployed or not imported in this environment | Report format lookup, ER configurations |
