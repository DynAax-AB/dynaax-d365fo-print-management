# Export format

> **Draft: Nurlin to review.**

The skill and `scripts/check_print_setup.py` read a CSV (or a table pasted
from Excel) with one row per Print management record or conditional
setting, for **one environment**. If a file holds more than one environment,
each one is analysed on its own.

<!-- REVIEW: F&O has no single standard export with these columns. Check which data entity or report your team uses to get Print management setup out of F&O (or build the sheet by hand from the Print management setup page), and map its columns to the ones below. -->

## Columns

| Column | Required | What goes in it | Example |
|---|---|---|---|
| Environment | Yes | Which environment the setup comes from. `PROD`, `PRODUCTION`, `PRD` or `LIVE` count as production; anything else is treated as non-production. | `TEST` |
| Company | Yes | Legal entity | `USMF` |
| Module | Yes | Module whose Form setup holds the document | `Accounts receivable` |
| DocumentType | Yes | Document name as shown on the page | `Customer invoice` |
| Level | Yes | `Module`, `Account` or `Transaction` | `Account` |
| Account | Yes (blank at module level) | Customer or vendor account at account level, document number at transaction level | `US-001` |
| OriginalOrCopy | Yes | `Original`, or the copy record's name (start it with `Copy`) | `Copy` |
| ReportFormat | Yes | SSRS design or ER format name | `SalesInvoice.Report` |
| Destination | Yes | `Screen`, `Printer`, `Email`, `File`, `Archive` | `Printer` |
| Copies | Yes | Number of identical copies | `1` |
| FooterText | Yes (can be blank) | Footer text in the default language | `Thank you for your business` |
| Stop | Yes | `Yes` if the record is set to produce no output, otherwise `No` | `No` |
| ConditionOrder | Yes (blank for the default setting) | Position of the conditional setting in the list, 1 first | `1` |
| ConditionSummary | Yes (blank for the default setting) | The condition's query in words | `Customer group = 30` |
| EmailTo | No | Email addresses or the contact purpose used for Email. The skill masks the local part of every address. | `Customer contact with purpose Invoice` |
| Description | No | The record's or condition's description | `Wholesale customers` |

## How rows fit together

- One row with a blank `ConditionOrder` is the record's **default setting**.
- Rows with a `ConditionOrder` are **conditional settings** on the same
  record (same company, document, level, account and `OriginalOrCopy`).
- A record that has no row at a level is **inherited** from the level above.
  If a whole level wasn't exported, say so in the notes so the skill
  doesn't take it as empty.

## Before you share an export

- Replace real customer names and email addresses with made-up ones, or
  let the skill mask them.
- Keep printer names if you can: they help spot a test environment that
  prints to a real office printer.
