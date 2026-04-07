import frappe

@frappe.whitelist()
def get_custom_last_sold_rate(customer, item_code):


    if not customer or not item_code:
        return None

    result = frappe.db.sql("""
        SELECT sii.rate
        FROM `tabSales Invoice Item` sii
        INNER JOIN `tabSales Invoice` si ON si.name = sii.parent
        WHERE si.customer = %s
          AND sii.item_code = %s
          AND si.docstatus = 1
        ORDER BY si.posting_date DESC, si.creation DESC
        LIMIT 1
    """, (customer, item_code), as_dict=True)

    return result[0].rate if result else None
