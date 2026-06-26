import frappe
from frappe.utils import flt


@frappe.whitelist()
def get_items(start=0, page_length=20):

	start = int(start)
	page_length = int(page_length)

	items = frappe.get_all(
		"Item",
		fields=[
			"name",
			"item_code",
			"item_name",
			"item_group",
			"disabled"
		],
		order_by="modified desc",
		start=start,
		page_length=page_length
	)

	for item in items:

		item["status"] = (
			"Disabled"
			if item.disabled
			else "Active"
		)

		stock = frappe.db.sql(
			"""
			SELECT
				sed.t_warehouse,
				sed.qty,
				sed.basic_rate
			FROM
				`tabStock Entry Detail` sed
			INNER JOIN
				`tabStock Entry` se
				ON se.name = sed.parent
			WHERE
				sed.item_code = %s
				AND se.docstatus = 1
			ORDER BY
				se.creation DESC
			LIMIT 1
			""",
			item.item_code,
			as_dict=True
		)

		if stock:
			item["warehouse"] = stock[0].t_warehouse
			item["qty"] = stock[0].qty
			item["rate"] = stock[0].basic_rate
		else:
			item["warehouse"] = ""
			item["qty"] = ""
			item["rate"] = ""

	return items


@frappe.whitelist()
def create_item(item_code, item_name, item_group):
    if frappe.db.exists("Item", item_code):
        return {
            "name": item_code,
            "status": "exists"
        }

    item = frappe.new_doc("Item")
    item.item_code = item_code
    item.item_name = item_name
    item.item_group = item_group
    item.stock_uom = "Nos"
    item.is_stock_item = 1

    item.insert(ignore_permissions=True)

    return {
        "name": item.name,
        "status": "created"
    }


@frappe.whitelist()
def get_leaf_warehouses():
    return frappe.get_all(
        "Warehouse",
        filters={"is_group": 0},
        fields=["name"],
        order_by="name"
    )


@frappe.whitelist()
def create_stock_entry(item_code, warehouse, qty, rate):

    qty = flt(qty)
    rate = flt(rate)

    se = frappe.new_doc("Stock Entry")
    se.stock_entry_type = "Material Receipt"

    se.append(
        "items",
        {
            "item_code": item_code,
            "t_warehouse": warehouse,
            "qty": qty,
            "basic_rate": rate
        }
    )

    se.insert(ignore_permissions=True)
    se.submit()

    return se.name
@frappe.whitelist()
def item_has_stock_entries(item):

    item_code = frappe.db.get_value("Item", item, "item_code")

    entries = frappe.db.sql("""
        SELECT DISTINCT se.name
        FROM `tabStock Entry Detail` sed
        INNER JOIN `tabStock Entry` se
            ON se.name = sed.parent
        WHERE sed.item_code = %s
    """, item_code, as_dict=True)

    return {
        "has_stock": True if entries else False
    }


@frappe.whitelist()
def delete_item(item):

    item_code = frappe.db.get_value(
        "Item",
        item,
        "item_code"
    )

    stock_entries = frappe.db.sql("""
        SELECT DISTINCT se.name
        FROM `tabStock Entry Detail` sed
        INNER JOIN `tabStock Entry` se
            ON se.name = sed.parent
        WHERE sed.item_code=%s
    """, item_code, as_dict=True)

    for d in stock_entries:

        if frappe.db.exists("Stock Entry", d.name):

            doc = frappe.get_doc(
                "Stock Entry",
                d.name
            )

            if doc.docstatus == 1:
                doc.cancel()

            frappe.delete_doc(
                "Stock Entry",
                d.name,
                ignore_permissions=True
            )

    frappe.delete_doc(
        "Item",
        item,
        ignore_permissions=True
    )

    return True

@frappe.whitelist()
def bulk_delete(items):

	if isinstance(items, str):
		items = frappe.parse_json(items)

	for item in items:

		if frappe.db.exists("Item", item):

			frappe.delete_doc(
				"Item",
				item,
				ignore_permissions=True
			)

	return True