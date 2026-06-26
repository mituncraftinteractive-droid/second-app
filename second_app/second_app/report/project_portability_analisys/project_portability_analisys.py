import frappe
from frappe import _
from frappe.utils import today, flt

def execute(filters=None):
    if not filters: filters = {}
    if not filters.get("project"):
        frappe.throw(_("Project is required"))

    if filters.get("to_date") and not filters.get("from_date"):
        frappe.throw(_("Please provide a From Date if a To Date is specified."))
    if filters.get("from_date") and not filters.get("to_date"):
        filters["to_date"] = today()

    columns = get_columns()
    data = []
    grand_total = 0

    groups = [
        {"label": "Total Sales Order Amount", "doctype": "Sales Order", "table": "Sales Order Item", "parent_tab": "Sales Order", "date_col": "transaction_date"},
        {"label": "Total Billed Amount", "doctype": "Sales Invoice", "table": "Sales Invoice Item", "parent_tab": "Sales Invoice", "date_col": "posting_date"},
        {"label": "Total Delivery Note Cost", "doctype": "Delivery Note", "table": "Delivery Note Item", "parent_tab": "Delivery Note", "date_col": "posting_date"},
        {"label": "Total Stock Entry Cost", "doctype": "Stock Entry", "table": "Stock Entry Detail", "parent_tab": "Stock Entry", "date_col": "posting_date"}
    ]

    for group in groups:
        items = fetch_items(group, filters)
        if items:
            group_total = sum(flt(item.get("amount", 0)) for item in items)
            grand_total += group_total
            parent_id = group['label'] 

            data.append({
                "item_name": f"<b>{group['label']}</b>",
                "amount": group_total,
                "name": "",
                "qty": None,
                "rate": None,
                "indent": 0,
                "is_group": 1
            })
            
            for row in items:
                row["indent"] = 1
                row["parent_row"] = parent_id
                data.append(row)

    data.append({
        "item_name": "<b>Total Cost</b>",
        "amount": grand_total,
        "qty": None,
        "rate": None,
        "indent": 0,
        "is_group": 0
    })

    report_summary = [
        {"value": grand_total, "indicator": "Blue", "label": _("Grand Total"), "datatype": "Currency"}
    ]

    return columns, data, None, report_summary

def fetch_items(group, filters):
    date_query = ""
    if filters.get("from_date") and filters.get("to_date"):
        date_query = f"AND p.{group['date_col']} BETWEEN %(from_date)s AND %(to_date)s"

    qty_col = "i.qty"
    rate_col = "i.rate"
    amount_col = "i.amount"
    
    if group['doctype'] == "Stock Entry":
        qty_col = "CASE WHEN i.t_warehouse != '' THEN i.qty ELSE -i.qty END"
        rate_col = "i.basic_rate"
        amount_col = "CASE WHEN i.t_warehouse != '' THEN i.basic_amount ELSE -i.basic_amount END"

    status_query = "AND p.docstatus = 1" if group['doctype'] != "Sales Order" else ""

    return frappe.db.sql(f"""
        SELECT
            i.item_name,
            '{group['doctype']}' as doctype,
            p.name,
            {qty_col} as qty,
            {rate_col} as rate,
            {amount_col} as amount
        FROM `tab{group['table']}` i
        JOIN `tab{group['parent_tab']}` p ON p.name = i.parent
        WHERE p.project = %(project)s
        {status_query}
        {date_query}
    """, filters, as_dict=1)

def get_columns():
    return [
        {"label": _("Item"), "fieldname": "item_name", "fieldtype": "Data", "width": 300},
        {"label": _("Doc Type"), "fieldname": "doctype", "fieldtype": "Data", "width": 120},
        {"label": _("ID"), "fieldname": "name", "fieldtype": "Link", "options": "doctype", "width": 180},
        {"label": _("Qty"), "fieldname": "qty", "fieldtype": "Float", "width": 80},
        {"label": _("Rate"), "fieldname": "rate", "fieldtype": "Currency", "width": 100},
        {"label": _("Total"), "fieldname": "amount", "fieldtype": "Currency", "width": 120},
    ]


