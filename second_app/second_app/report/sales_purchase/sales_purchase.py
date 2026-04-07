import frappe

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data


def get_columns():
    return [
        # SALES
        {"label": "Sales Order ID", "fieldname": "sales_order", "fieldtype": "Link", "options": "Sales Order", "width": 150},
        {"label": "Sales Order Date", "fieldname": "so_date", "fieldtype": "Date", "width": 160},
        {"label": "Sales Order Status", "fieldname": "so_status", "fieldtype": "Data", "width": 200},
        {"label": "Exp. Delivery Date", "fieldname": "delivery_date", "fieldtype": "Date", "width": 160},
        {"label": "Customer Name", "fieldname": "customer", "fieldtype": "Data", "width": 220},
        {"label": "Customer Purchase Order", "fieldname": "customer_po", "fieldtype": "Data", "width": 200},
        {"label": "Order Value", "fieldname": "grand_total", "fieldtype": "Currency", "width": 120},
        {"label": "Delivery Status", "fieldname": "delivery_status", "fieldtype": "Data", "width": 120},
        {"label": "Invoice Status", "fieldname": "billing_status", "fieldtype": "Data", "width": 120},
        {"label": "Sales Payment Status", "fieldname": "sales_payment_status", "fieldtype": "Data", "width": 200},
        {"label": "Sales Payment Terms", "fieldname": "sales_payment_terms", "fieldtype": "Link", "options": "Payment Terms Template", "width": 200},

        # PURCHASE
        {"label": "Purchase Order ID", "fieldname": "purchase_order", "fieldtype": "Link", "options": "Purchase Order", "width": 150},
        {"label": "Purchase Order Date", "fieldname": "po_date", "fieldtype": "Date", "width": 160},
        {"label": "Exp. Request Date", "fieldname": "schedule_date", "fieldtype": "Date", "width": 160},
        {"label": "Supplier Name", "fieldname": "supplier", "fieldtype": "Data", "width": 160},
        {"label": "Purchase Payment Status", "fieldname": "purchase_payment_status", "fieldtype": "Data", "width": 200},
        {"label": "Purchase Receipt Status", "fieldname": "receipt_status", "fieldtype": "Data", "width": 200},
        {"label": "Purchase Payment Terms", "fieldname": "purchase_payment_terms", "fieldtype": "Link", "options": "Payment Terms Template", "width": 200},

        # COMMON
        {"label": "Remarks", "fieldname": "remarks", "fieldtype": "Data", "width": 120},
    ]


def get_data(filters):
    conditions = ""
    
    if filters.get("company"):
        conditions += " AND so.company = %(company)s"
    if filters.get("from_date"):
        conditions += " AND so.transaction_date >= %(from_date)s"
    if filters.get("to_date"):
        conditions += " AND so.transaction_date <= %(to_date)s"
    if filters.get("customer"):
        conditions += " AND so.customer = %(customer)s"
    if filters.get("supplier"):
        conditions += " AND po.supplier = %(supplier)s"
    if filters.get("sales_order"):
        conditions += " AND so.name = %(sales_order)s"
    if filters.get("purchase_order"):
        conditions += " AND po.name = %(purchase_order)s"
    if filters.get("sales_order_status"):
        conditions += " AND so.status = %(sales_order_status)s"
    if filters.get("purchase_order_status"):
        conditions += " AND po.status = %(purchase_order_status)s"
    if filters.get("sales_payment_terms"):
        conditions += " AND so.payment_terms_template = %(sales_payment_terms)s"
    if filters.get("purchase_payment_terms"):
        conditions += " AND po.payment_terms_template = %(purchase_payment_terms)s"
    if filters.get("customer_po"):
        conditions += " AND so.po_no = %(customer_po)s"

    return frappe.db.sql(f"""
        SELECT
            so.name AS sales_order,
            so.transaction_date AS so_date,
            so.status AS so_status,
            so.delivery_date,
            so.customer,
            so.po_no AS customer_po,
            so.grand_total,
            so.delivery_status,
            so.billing_status,

            -- SALES PAYMENT
            COALESCE(si.status, 'Not Invoiced') AS sales_payment_status,
            so.payment_terms_template AS sales_payment_terms,

            -- PURCHASE
            po.name AS purchase_order,
            po.transaction_date AS po_date,
            poi.schedule_date,
            po.supplier,
            COALESCE(pi.status, 'Not Invoiced') AS purchase_payment_status,
            COALESCE(pr.status, 'Not Received') AS receipt_status,
            po.payment_terms_template AS purchase_payment_terms,

           '' AS remarks


        FROM `tabSales Order` so

        LEFT JOIN `tabSales Order Item` soi
            ON soi.parent = so.name

        LEFT JOIN `tabPurchase Order Item` poi
            ON poi.sales_order = so.name
            AND poi.sales_order_item = soi.name

        LEFT JOIN `tabPurchase Order` po
            ON po.name = poi.parent
            AND po.docstatus = 1

        LEFT JOIN `tabPurchase Receipt Item` pri
            ON pri.purchase_order = po.name

        LEFT JOIN `tabPurchase Receipt` pr
            ON pr.name = pri.parent
            AND pr.docstatus = 1

        LEFT JOIN `tabSales Invoice Item` sii
            ON sii.sales_order = so.name

        LEFT JOIN `tabSales Invoice` si
            ON si.name = sii.parent
            AND si.docstatus = 1

        LEFT JOIN `tabPurchase Invoice Item` pii
            ON pii.purchase_order = po.name

        LEFT JOIN `tabPurchase Invoice` pi
            ON pi.name = pii.parent
            AND pi.docstatus = 1

        WHERE so.docstatus = 1
        {conditions}

        GROUP BY so.name
        ORDER BY so.transaction_date DESC
    """, filters, as_dict=True)
