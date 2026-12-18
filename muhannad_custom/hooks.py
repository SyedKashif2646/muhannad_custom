app_name = "muhannad_custom"
app_title = "Muhannad Custom"
app_publisher = "Muhannad"
app_description = (
    "Muhannad site customisations on ERPNext + KSA Compliance: custom fields, "
    "property setters, approval workflows, print formats, client script, roles, "
    "permissions and translation."
)
app_email = "admin@metadaftr.com"
app_license = "mit"

# This app customises ERPNext DocTypes and references KSA Compliance fields.
# Install ksa_compliance before this app on a fresh site.
required_apps = ["frappe/erpnext"]

# ---------------------------------------------------------------------------
# Install / migrate
# ---------------------------------------------------------------------------
after_install = "muhannad_custom.setup.after_install"
after_migrate = "muhannad_custom.setup.after_migrate"

# ---------------------------------------------------------------------------
# Fixtures exported read-only from the live site
# ---------------------------------------------------------------------------
fixtures = [
    {
        "dt": "Workflow State",
        "filters": [
            [
                "name",
                "in",
                ["Draft", "Pending", "Reviewed", "Approved", "Rejected", "Cancelled"],
            ]
        ],
    },
    {
        "dt": "Workflow Action Master",
        "filters": [
            ["name", "in", ["Send for Approval", "Review", "Approve", "Reject"]]
        ],
    },
    {
        "dt": "Workflow",
        "filters": [
            ["name", "in", ["Sales Invoice Workflow", "Proforma Workflow"]]
        ],
    },
    {
        "dt": "Print Format",
        "filters": [
            [
                "name",
                "in",
                [
                    "Muhannad - Invoice Print Format",
                    "Proforma Invoice - Muhannad",
                ],
            ]
        ],
    },
    {
        "dt": "Property Setter",
        "filters": [["module", "=", "muhannad_custom"]],
    },
    {
        "dt": "Client Script",
        "filters": [["name", "in", ["Sales Invoice"]]],
    },
    {
        "dt": "Translation",
        "filters": [["name", "in", ["hjue61c2kn"]]],
    },
]
