"""Create / maintain the site-owned Muhannad custom fields.

The fields are kept in ``data/custom_fields.json`` and applied by code (not a
``custom_field.json`` fixture) so a missing optional DocType can never make
Frappe skip the whole fixture file. Fields owned by ksa_compliance / ERPNext
and the ``workflow_state`` fields that Workflow creates automatically are not
managed here.
"""

from __future__ import annotations

import json
import os

import frappe

MODULE = "Muhannad Custom"
DATA_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "data", "custom_fields.json"
)

# Metadata that must not be copied from the exported docs into Custom Field.
EXCLUDED_KEYS = {
    "name",
    "owner",
    "creation",
    "modified",
    "modified_by",
    "docstatus",
    "idx",
    "doctype",
    "module",
    "is_system_generated",
    "parent",
    "parentfield",
    "parenttype",
    "_assign",
    "_comments",
    "_liked_by",
    "_user_tags",
}

LINK_TYPES = {"Link", "Table", "TableMultiSelect"}


def _load_fields() -> list[dict]:
    with open(DATA_FILE, encoding="utf-8") as handle:
        return json.load(handle)


def _field_values(field: dict) -> dict:
    values = {k: v for k, v in field.items() if k not in EXCLUDED_KEYS}
    values["module"] = MODULE
    return values


def _is_standard(dt: str, fieldname: str) -> bool:
    return bool(frappe.db.exists("DocField", {"parent": dt, "fieldname": fieldname}))


def _options_available(field: dict) -> bool:
    if field.get("fieldtype") in LINK_TYPES:
        options = field.get("options")
        return bool(options and frappe.db.exists("DocType", options))
    return True


def make_custom_fields(verbose: bool = True) -> dict[str, int]:
    stats = {"created": 0, "updated": 0, "skipped": 0}

    for field in _load_fields():
        dt = field.get("dt")
        fieldname = field.get("fieldname")
        if not dt or not fieldname:
            continue

        if not frappe.db.exists("DocType", dt):
            stats["skipped"] += 1
            if verbose:
                print(f"muhannad_custom: skipping {dt}.{fieldname} (DocType missing)")
            continue

        if _is_standard(dt, fieldname):
            stats["skipped"] += 1
            continue

        if not _options_available(field):
            stats["skipped"] += 1
            if verbose:
                print(
                    f"muhannad_custom: skipping {dt}.{fieldname} "
                    f"(options DocType {field.get('options')!r} missing)"
                )
            continue

        values = _field_values(field)
        meta = frappe.get_meta(dt)
        insert_after = values.get("insert_after")
        if insert_after and not meta.get_field(insert_after):
            # Target field comes from an optional app (e.g. a custom field owned
            # by ksa_compliance). Append at the end instead of failing install.
            values["insert_after"] = None

        existing = frappe.db.get_value(
            "Custom Field", {"dt": dt, "fieldname": fieldname}, "name"
        )

        if existing:
            doc = frappe.get_doc("Custom Field", existing)
            changed = False
            for key, value in values.items():
                if doc.get(key) != value:
                    doc.set(key, value)
                    changed = True
            if changed:
                doc.save(ignore_permissions=True)
                stats["updated"] += 1
            else:
                stats["skipped"] += 1
            continue

        doc = frappe.get_doc(
            {
                "doctype": "Custom Field",
                "dt": dt,
                "fieldname": fieldname,
                **values,
            }
        )
        doc.insert(ignore_permissions=True)
        stats["created"] += 1

    if stats["created"] or stats["updated"]:
        frappe.clear_cache()
        if verbose:
            print(
                "muhannad_custom: custom fields "
                f"created={stats['created']} updated={stats['updated']}"
            )
    return stats
