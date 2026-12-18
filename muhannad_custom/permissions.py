"""Role and permission bootstrap for Muhannad Custom.

Two site-created roles are required by the workflows:

* ``Proforma Invoice Creator``
* ``Financial Manager``

The site also carries 138 ``Custom DocPerm`` rows across 23 core DocTypes.
They are stored in ``data/custom_docperms.json`` and applied idempotently here
because role permissions cannot be shipped reliably as a normal fixture.
"""

from __future__ import annotations

import json
import os

import frappe

ROLE = "Proforma Invoice Creator"
FINANCIAL_MANAGER_ROLE = "Financial Manager"
CUSTOM_ROLES = (ROLE, FINANCIAL_MANAGER_ROLE)
DATA_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "data", "custom_docperms.json"
)

PERMISSION_FLAGS = [
    "if_owner",
    "select",
    "read",
    "write",
    "create",
    "delete",
    "submit",
    "cancel",
    "amend",
    "report",
    "export",
    "import",
    "share",
    "print",
    "email",
]


def ensure_role(role_name: str, desk_access: int = 1) -> bool:
    """Create a role when missing. Returns True when it was created."""
    if frappe.db.exists("Role", role_name):
        return False

    frappe.get_doc(
        {
            "doctype": "Role",
            "role_name": role_name,
            "desk_access": desk_access,
        }
    ).insert(ignore_permissions=True)
    frappe.clear_cache()
    return True


def ensure_roles() -> None:
    for role_name in CUSTOM_ROLES:
        ensure_role(role_name, desk_access=1)


def sync_custom_docperms(verbose: bool = True) -> int:
    """Create missing Custom DocPerm rows from data/custom_docperms.json."""
    ensure_roles()

    with open(DATA_FILE, encoding="utf-8") as handle:
        rows = json.load(handle)

    created = 0
    for row in rows:
        doctype = row.get("parent")
        role = row.get("role")
        permlevel = int(row.get("permlevel") or 0)
        if_owner = int(row.get("if_owner") or 0)

        if not doctype or not role:
            continue
        if not frappe.db.exists("DocType", doctype):
            continue
        if not frappe.db.exists("Role", role):
            # Standard ERPNext roles exist on every supported site. Skip unknown
            # roles rather than inventing them silently.
            continue
        if frappe.db.exists(
            "Custom DocPerm",
            {
                "parent": doctype,
                "role": role,
                "permlevel": permlevel,
                "if_owner": if_owner,
            },
        ):
            continue

        doc = frappe.get_doc(
            {
                "doctype": "Custom DocPerm",
                "__islocal": 1,
                "parent": doctype,
                "parenttype": "DocType",
                "parentfield": "permissions",
                "role": role,
                "permlevel": permlevel,
            }
        )
        for flag in PERMISSION_FLAGS:
            doc.set(flag, 1 if row.get(flag) else 0)
        doc.save(ignore_permissions=True)
        created += 1

    if created:
        frappe.clear_cache()
        if verbose:
            print(f"muhannad_custom: added {created} Custom DocPerm row(s)")

    return created
