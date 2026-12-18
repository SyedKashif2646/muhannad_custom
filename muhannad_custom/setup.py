"""Install / migrate hooks for muhannad_custom."""

from __future__ import annotations

import json
import os

import frappe

from muhannad_custom.custom_fields import make_custom_fields
from muhannad_custom.naming_rules import sync_document_naming_rules
from muhannad_custom.permissions import ensure_roles, sync_custom_docperms
from muhannad_custom.security import remove_malicious_server_scripts

MODULE = "muhannad_custom"
FIXTURES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")

MODULE_TAGGED_FIXTURES = {
    "Print Format": "04_print_formats.json",
    "Property Setter": "05_property_setters.json",
    "Client Script": "06_client_scripts.json",
}


def after_install():
    apply_customisations()


def after_migrate():
    apply_customisations()


def apply_customisations():
    """Idempotent setup steps.

    Frappe runs after_install before fixtures and after_migrate after fixtures.
    Custom fields must exist before workflow/property fixtures are imported.
    """
    remove_malicious_server_scripts()
    ensure_roles()
    make_custom_fields()
    sync_custom_docperms()
    sync_document_naming_rules()
    retag_shipped_fixtures()
    frappe.clear_cache()


def retag_shipped_fixtures():
    """Keep module = Muhannad Custom on records this app owns."""
    changed = 0
    for doctype, filename in MODULE_TAGGED_FIXTURES.items():
        path = os.path.join(FIXTURES_DIR, filename)
        if not os.path.exists(path):
            continue
        if not frappe.db.exists("DocType", doctype):
            continue

        with open(path, encoding="utf-8") as handle:
            rows = json.load(handle)
        names = [row.get("name") for row in rows if row.get("name")]
        if not names:
            continue

        for name in names:
            if not frappe.db.exists(doctype, name):
                continue
            current = frappe.db.get_value(doctype, name, "module")
            if (current or None) != MODULE:
                frappe.db.set_value(doctype, name, "module", MODULE, update_modified=False)
                changed += 1

    if changed:
        print(f"muhannad_custom: retagged {changed} record(s) to module {MODULE}")
