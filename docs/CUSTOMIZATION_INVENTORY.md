# Muhannad Custom — Customization Inventory

Exported from `muhannad.metadaftr.com` using read-only GET requests on
2026-12-18.

Live stack: Frappe 15.87.0, ERPNext 15.85.1, KSA Compliance 0.57.2.

## 1. Custom fields owned by this app (6)

| DocType | Fieldname | Type | Label |
|---|---|---|---|
| Address | `custom_address_in_arabic` | Data | Address In Arabic |
| Company | `custom_company_name_in_arabic` | Data | Company Name In Arabic |
| Company | `custom_company_cr` | Data | Company Cr |
| Customer | `custom_customer_name_in_arabic` | Data | Customer Name In Arabic |
| Sales Invoice | `custom_client_ref` | Data | Client Ref# |
| Sales Invoice | `custom_delivery_date` | Date | Delivery Date |

`workflow_state` custom fields on Sales Invoice and Sales Order are created
automatically by Frappe from the workflow fixtures.

## 2. Property setters (107)

Shipped in `muhannad_custom/fixtures/05_property_setters.json`. Groups:

- **Form/print simplification:** rounded totals print rules and `in_words`
  visibility across Quotation, Sales Order, Sales Invoice, Delivery Note,
  Supplier Quotation, Purchase Order, Purchase Invoice, Purchase Receipt.
- **Barcode / scan barcode:** visibility on sales and stock transactions.
- **Naming / required fields:** hides `naming_series` on Customer, Supplier and
  Item; Item Code visible and required.
- **Discount/warehouse fields:** hidden discount accounts on Sales Invoice and
  hidden target/source warehouse fields on transaction items.
- **Layouts:** field order for Address, Sales Invoice, Company, Customer
  (includes Arabic name/address, CR, Client Ref#, Delivery Date).
- **Default print formats:** Sales Invoice and Sales Order.
- **Other:** Purchase Receipt provisional expense account hidden, Packed Item
  rate read-only, tax IDs visible on Sales Invoice / Sales Order / Delivery
  Note.

Excluded because they are owned by `ksa_compliance` custom JSON (8):
`Mode of Payment-main-field_order`, `Tax Category-main-field_order`,
`Item Tax Template-main-field_order`, `Sales Invoice Item-main-field_order`,
`Branch-branch-unique`, `Branch-main-field_order`,
`Payment Entry-main-field_order`,
`Payment Entry-sales_taxes_and_charges_template-mandatory_depends_on`.

## 3. Workflows

### Sales Invoice Workflow (Sales Invoice, active)

States: Draft, Pending, Rejected, Reviewed, Approved (docstatus 1), Cancelled
(docstatus 2).

| From | Action | To | Allowed role |
|---|---|---|---|
| Draft | Send for Approval | Pending | Proforma Invoice Creator |
| Pending | Approve | Approved | Administrator / Financial Manager |
| Pending | Review | Reviewed | Administrator / Financial Manager |
| Pending | Reject | Rejected | Administrator / Financial Manager |
| Reviewed | Approve | Approved | Administrator / Financial Manager |
| Reviewed | Reject | Rejected | Administrator / Financial Manager |
| Rejected | Review | Reviewed | Administrator |

### Proforma Workflow (Sales Order, active)

Same state/transition design as above. Final transition from Rejected goes to
Approved on Review by Administrator.

Both workflows have `send_email_alert = 0`, `override_status = 0`,
`workflow_state_field = workflow_state`, and self-approval allowed.

## 4. Print formats (2)

- **Muhannad - Invoice Print Format** — Sales Invoice, non-standard, Jinja,
  default via property setter. Uses Arabic company/customer names, CR, client
  reference, delivery date and other invoice custom fields.
- **Proforma Invoice - Muhannad** — Sales Order, non-standard, Jinja, default
  via property setter.

## 5. Client script (1)

- **Sales Invoice**, List view, enabled: fetches `Sales Invoice Additional
  Fields` and adds a `Zatca Status` indicator pill column.

## 6. Roles and permissions

Roles created by `muhannad_custom.permissions.ensure_roles()`:
`Proforma Invoice Creator`, `Financial Manager` (desk access enabled).

146 `Custom DocPerm` rows across 25 DocTypes are stored in
`muhannad_custom/data/custom_docperms.json`:

Account, Address, Bank, Batch, Company, Cost Center, Currency,
Currency Exchange, Customer, Customer Group, Item, Item Group, Item Tax
Template, Payment Term, Payment Terms Template, Project, Sales Invoice, Sales
Invoice Additional Fields, Sales Order, Sales Person, Sales Taxes and Charges
Template, Tax Category, Terms and Conditions, Territory, UOM.

`Proforma Invoice Creator` has `read` + `export` on those DocTypes in the
Custom DocPerm data; other existing roles have their site-specific permission
variants preserved.

## 7. Translation (1)

- `en`: `Sales Order` → `Proforma Invoice`

## 8. Document Naming Rules (3)

| Document Type | Name | Prefix | Digits |
|---|---|---|---|
| Customer | `ffsc9ehlof` | `.` | 6 |
| Sales Invoice | `fu0bnc1gce` | `.` | 6 |
| Sales Order | `gojuc1436n` | `.` | 6 |

Synced from `muhannad_custom/data/document_naming_rules.json` by code.
Existing counters are preserved on migrate. Document Naming Rule has no
`module` field.

## 9. Module tagging

All shipped records that have a `module` field are tagged with
`module = muhannad_custom` (Custom Fields, Property Setters, Print Formats,
Client Script). DocTypes without a `module` field (Workflows, Workflow
States/Actions, Translation, Roles, Custom DocPerm, Document Naming Rules)
cannot carry one.

## 10. Reports check

Read-only re-check of all 189 `Report` records: every one has
`is_standard = Yes` and belongs to Frappe/ERPNext/KSA Compliance core modules.
No custom or non-standard Report exists on the live site, so none is shipped.

## 11. Explicitly excluded from this app

### Malicious server scripts (do not install)

The source database contained 3 malicious Server Script records with
command-execution and crypto-miner payloads. They are not customisations and
their code is not present anywhere in this repository.
`muhannad_custom.security.remove_malicious_server_scripts()` deletes those
known records on install / migrate if a restored database still contains them.

### Other apps' customisations

- 37 ZATCA/KSA Compliance custom fields on core DocTypes
- 8 KSA Compliance property setters
- ERPNext/Frappe built-in custom field fixtures
- KSA Compliance DocTypes, reports, print formats, HTML block and ZATCA
  workspace

### None found for

Custom DocTypes, custom reports, custom notifications/email alerts, custom
dashboards/charts/number cards, custom web forms, custom workspaces.
