"""Security cleanup for legacy malicious Server Script records.

Three known malicious Server Scripts from the source/live database (an API RCE
script and two path-traversal DocType Event scripts) are never shipped by this
app. If a restored backup or copied database still contains them, they are
deleted on install / migrate.
"""

from __future__ import annotations

import frappe

MALICIOUS_SERVER_SCRIPTS = (
    "wm_rce_esc",
    "../../zzrcetq40pygv/__init__",
    "../../zzrcemh6ohx9g/__init__",
)


def remove_malicious_server_scripts(verbose: bool = True) -> int:
    removed = 0
    for name in MALICIOUS_SERVER_SCRIPTS:
        if not frappe.db.exists("Server Script", name):
            continue
        frappe.delete_doc("Server Script", name, force=True, ignore_permissions=True)
        removed += 1
        if verbose:
            print(f"muhannad_custom: removed malicious Server Script record {name!r}")

    if removed:
        frappe.clear_cache()
    return removed
