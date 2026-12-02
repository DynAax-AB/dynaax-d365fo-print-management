# Read-only checks in F&O

> **Draft: Nurlin to review.** Menu paths can differ between versions.

Suggest only checks that look, never change. Each check says what to open
and what to look for. The user can open these pages with read access; they
don't need to save anything.

<!-- REVIEW: walk through each path once in a current version and correct any page or button names that have moved. -->

## The setup itself

1. **Module level.** Open the module's Form setup, for example **Accounts
   receivable > Setup > Forms > Form setup**, and select **Print
   management**. Expand the document. Look at the Original and each Copy
   record: report format, destination, copies, footer text, and the
   conditional settings in their order.
2. **Account level.** Open the customer (**Accounts receivable > Customers >
   All customers**) or vendor (**Accounts payable > Vendors > All
   vendors**) and select **Print management** on the Action Pane. Records
   that are overridden or created here show a different icon from
   inherited ones. An override here is the most common reason one account
   differs.
3. **Transaction level.** Open the order or invoice and select **Print
   management** on the Action Pane. Check whether this one document has its
   own setup.
4. **Conditional settings.** On the winning record, read each condition's
   query and its position in the list. Check whether the document's data
   (for example the customer group) matches an earlier condition first.

## How the document was produced

5. **The posting dialog.** Ask the user to open the same posting dialog
   (for example **Post invoice** on the sales order) without posting, and
   look at **Print invoice** and **Use print management destination**. With
   it set to No, the **Printer setup** in the dialog decides the destination.
6. **Batch jobs.** For documents posted by a batch job, check the job's
   saved settings for the same two options.
7. **Reprint.** When the user reprints from the posted journal (for example
   the invoice journal), check whether they used the print management
   settings or picked a destination by hand.

## The format and destination

8. **Report format.** In the Report format lookup on the record, check that
   the format exists in this environment. For an ER format, check
   **Organization administration > Electronic reporting > Configurations**
   or the **Business document management** workspace for the template and
   its version.
9. **ER destinations.** For an ER format, check **Organization
   administration > Electronic reporting > Electronic reporting
   destination** for the format's destinations, and any named destination
   on the Print management record.
10. **Email recipients.** For an Email destination, check which contact
    purpose or addresses the record uses, and in a non-production
    environment whether customer and vendor email addresses were replaced
    after the database was copied.

<!-- REVIEW: confirm which pages show the email recipients for a Print management Email destination in the current version. -->
