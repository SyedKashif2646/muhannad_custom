"""Sync custom Document Naming Rules without resetting their counters.

The live site has 3 custom Document Naming Rules (Customer, Sales Invoice,
Sales Order). Frappe fixture sync re-imports documents and would overwrite
``counter``, which is dangerous because counters must keep advancing. These
rules are therefore stored in ``data/document_naming_rules.json`` (configuration
only) and synced idempotently while preserving any existing counter.
"""

from __future__ import annotations

import json
import os

import frappe

DATA_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "data", "document_naming_rules.json"
)

CONFIG_FIELDS = ("document_type", "prefix", "prefix_digits", "disabled", "priority")


def _load_rules() -> list[dict]:
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, encoding="utf-8") as handle:
        return json.load(handle)


def _condition_key(rows) -> list[tuple[str, str, str]]:
    out = []
    for row in rows:
        field = row.get("field") if isinstance(row, dict) else row.field
        condition = row.get("condition") if isinstance(row, dict) else row.condition
        value = row.get("value") if isinstance(row, dict) else row.value
        out.append((str(field or ""), str(condition or ""), str(value if value is not None else "")))
    return sorted(out)


def _condition_dicts(row: dict) -> list[dict]:
    return [
        {
            "doctype": "Document Naming Rule Condition",
            "field": cond.get("field"),
            "condition": cond.get("condition"),
            "value": cond.get("value"),
        }
        for cond in row.get("conditions", [])
    ]


def _find_existing(row: dict):
    name = row.get("name")
    if name and frappe.db.exists("Document Naming Rule", name):
        return frappe.get_doc("Document Naming Rule", name)

    # Fresh installs generate a new hash name, so match by document_type and
    # conditions on later migrates.
    target = _condition_key(row.get("conditions", []))
    candidates = frappe.get_all(
        "Document Naming Rule",
        fields=["name"],
        filters={"document_type": row.get("document_type")},
        limit_page_length=100,
    )
    for candidate in candidates:
        doc = frappe.get_doc("Document Naming Rule", candidate.name)
        if _condition_key(doc.conditions) == target:
            return doc
    return None


def sync_document_naming_rules(verbose: bool = True) -> None:
    for row in _load_rules():
        if not row.get("document_type") or not frappe.db.exists("DocType", row.get("document_type")):
            continue

        doc = _find_existing(row)
        if doc:
            changed = False
            for field in CONFIG_FIELDS:
                if doc.get(field) != row.get(field):
                    doc.set(field, row.get(field))
                    changed = True
            if _condition_key(doc.conditions) != _condition_key(row.get("conditions", [])):
                doc.set("conditions", _condition_dicts(row))
                changed = True
            if changed:
                counter = doc.counter
                doc.flags.ignore_permissions = True
                doc.save(ignore_permissions=True)
                if doc.counter != counter:
                    frappe.db.set_value(
                        "Document Naming Rule", doc.name, "counter", counter, update_modified=False
                    )
                if verbose:
                    print(
                        f"muhannad_custom: updated naming rule {doc.name} "
                        f"(counter preserved: {counter})"
                    )
        else:
            doc = frappe.new_doc("Document Naming Rule")
            doc.update(
                {
                    "document_type": row.get("document_type"),
                    "prefix": row.get("prefix"),
                    "prefix_digits": row.get("prefix_digits", 6),
                    "disabled": row.get("disabled", 0),
                    "priority": row.get("priority", 0),
                    "counter": 0,
                    "conditions": _condition_dicts(row),
                }
            )
            doc.flags.ignore_permissions = True
            doc.insert(ignore_permissions=True)
            if verbose:
                print(
                    f"muhannad_custom: created naming rule {doc.name} "
                    f"for {row.get('document_type')}"
                )
