# Muhannad Custom

Frappe/ERPNext custom app containing the site-level customisations found on
`muhannad.metadaftr.com` (read-only audit), packaged so nothing needs to live
in ERPNext / Frappe / KSA Compliance core files.

- **App name:** `muhannad_custom`
- **Module:** `muhannad_custom`
- **Version:** 1.1.1
- **Built for:** Frappe 15.87.0 / ERPNext 15.85.1 / KSA Compliance 0.57.2
- **License:** MIT

The live site was only read via GET requests. No live data, code or settings
were modified.

---

## What is inside

| Component | Count | Shipped as |
|---|---:|---|
| Site custom fields | 6 | `muhannad_custom/data/custom_fields.json` (created by code) |
| Property setters | 107 | `muhannad_custom/fixtures/05_property_setters.json` |
| Workflows | 2 | `muhannad_custom/fixtures/03_workflows.json` |
| Workflow States | 6 | `muhannad_custom/fixtures/01_workflow_states.json` |
| Workflow Actions | 4 | `muhannad_custom/fixtures/02_workflow_actions.json` |
| Print Formats | 2 | `muhannad_custom/fixtures/04_print_formats.json` |
| Client Script | 1 | `muhannad_custom/fixtures/06_client_scripts.json` |
| Translation | 1 | `muhannad_custom/fixtures/07_translations.json` |
| Custom roles | 2 | `muhannad_custom/permissions.py` |
| Custom DocPerm rows | 146 | `muhannad_custom/data/custom_docperms.json` (created by code) |
| Document Naming Rules | 3 | `muhannad_custom/data/document_naming_rules.json` (synced by code, counters preserved) |

All site-owned records that have a `module` field (Custom Fields,
Property Setters, Print Formats, Client Script) are tagged with
`module = muhannad_custom`. Reports were re-checked read-only: the live site
has **0 custom Report records** (all 189 are standard Frappe/ERPNext/KSA
reports), so there is no report fixture to ship.

The `workflow_state` custom fields on Sales Invoice and Sales Order are
auto-created by Frappe when the workflow fixtures are imported, so they are not
duplicated as normal custom fields.

### Custom fields (site-owned)

| DocType | Field | Label |
|---|---|---|
| Address | `custom_address_in_arabic` | Address In Arabic |
| Company | `custom_company_name_in_arabic` | Company Name In Arabic |
| Company | `custom_company_cr` | Company Cr |
| Customer | `custom_customer_name_in_arabic` | Customer Name In Arabic |
| Sales Invoice | `custom_client_ref` | Client Ref# |
| Sales Invoice | `custom_delivery_date` | Delivery Date |

### Workflows

| Workflow | DocType |
|---|---|
| Sales Invoice Workflow | Sales Invoice |
| Proforma Workflow | Sales Order |

Both are active approval workflows with states `Draft`, `Pending`, `Reviewed`,
`Approved`, `Rejected`, `Cancelled` and roles `Proforma Invoice Creator`,
`Financial Manager`, `Administrator`.

### Print formats (defaults set by property setters)

- **Muhannad - Invoice Print Format** — Sales Invoice
- **Proforma Invoice - Muhannad** — Sales Order

### Client script

- **Sales Invoice** list view — adds the `Zatca Status` column using
  `Sales Invoice Additional Fields`.

### Roles & permissions

- Roles created idempotently: `Proforma Invoice Creator`, `Financial Manager`
- 146 `Custom DocPerm` rows across 25 core DocTypes, including Sales Invoice
  and Sales Invoice Additional Fields permissions, synced idempotently by
  `muhannad_custom.permissions.sync_custom_docperms()`

### Translation

- English: `Sales Order` → `Proforma Invoice`

### Document Naming Rules (3)

- Customer — prefix `.`, 6 digits
- Sales Invoice — prefix `.`, 6 digits
- Sales Order — prefix `.`, 6 digits

Synced from code without resetting live counters on migrate.

---

## Ownership boundaries (important)

The following belong to other apps and are **intentionally not duplicated**:

- **KSA Compliance (`ksa_compliance`)** owns the ZATCA custom fields (37 live
  fields) and 8 property setters on Address, Branch, Customer, Item Tax
  Template, Mode of Payment, Payment Entry, POS Invoice Item, Sales Invoice,
  Sales Invoice Item and Tax Category. Install `ksa_compliance` first on a
  fresh site; this app's layouts/print formats expect those fields to exist.
- **ERPNext / Frappe** own their built-in fixture fields (Address, Contact,
  Print Settings, Email Account, Communication).

Other packages checked and intentionally not shipped:

- **Server Scripts** — NOT included. The source site contained 3 malicious
  Server Script records with command-execution / crypto-miner payloads. They
  are a security incident, not a customisation, and are never shipped by this
  app. `muhannad_custom.security` deletes those known records automatically on
  install / migrate if they are present in a restored database.
- No custom notifications, email alerts, reports, dashboards, number cards,
  web forms, workspaces, custom DocTypes or custom HTML blocks were site-owned.
- No API keys, secrets, passwords or live database dumps are stored in this
  repository.

---

## Install

Requirements: a Frappe 15 / ERPNext 15 bench with `ksa_compliance` already
installed on the site.

```bash
# from your bench directory
bench get-app https://github.com/SyedKashif2646/muhannad_custom.git
bench --site <site> install-app muhannad_custom
bench --site <site> migrate
bench build --app muhannad_custom
bench --site <site> clear-cache
```

On install / every migrate the app:

1. removes the known malicious legacy Server Script records if present;
2. creates the two custom roles if missing;
3. creates/updates the 6 site custom fields (tagged `module = muhannad_custom`);
4. adds missing `Custom DocPerm` rows;
5. syncs the 3 Document Naming Rules without resetting counters;
6. imports the workflow, print format, property setter, client script and
   translation fixtures;
7. keeps `module = muhannad_custom` on the records it owns.

## Uninstall

```bash
bench --site <site> uninstall-app muhannad_custom
```
