frappe.query_reports["Sales Purchase"] = {
    filters: [
		{
            fieldname: "company",
            label: __("Company"),
            fieldtype: "Link",
            options: "Company",
            reqd: 1,
            default: frappe.defaults.get_user_default("Company")
        },
        {
            fieldname: "from_date",
            label: __("From Date"),
            fieldtype: "Date"
        },
        {
            fieldname: "to_date",
            label: __("To Date"),
            fieldtype: "Date"
        },
        {
            fieldname: "customer",
            label: __("Customer"),
            fieldtype: "Link",
            options: "Customer"
        },
        {
            fieldname: "supplier",
            label: __("Supplier"),
            fieldtype: "Link",
            options: "Supplier"
        },
        {
            fieldname: "sales_order_status",
            label: __("Sales Order Status"),
            fieldtype: "Select",
            options: "\nDraft\nSubmitted\nTo Deliver and Bill\nTo Bill\nTo Deliver\nDelivered\nBilled\nClosed\nCancelled"
        },
        {
            fieldname: "purchase_order_status",
            label: __("Purchase Order Status"),
            fieldtype: "Select",
            options: "\nDraft\nSubmitted\nTo Receive and Bill\nTo Bill\nTo Receive\nReceived\nBilled\nClosed\nCancelled"
        },
        {
            fieldname: "sales_payment_terms",
            label: __("Sales Payment Terms"),
            fieldtype: "Link",
            options: "Payment Terms Template"
        },
        {
            fieldname: "purchase_payment_terms",
            label: __("Purchase Payment Terms"),
            fieldtype: "Link",
            options: "Payment Terms Template"
        },
        {
            fieldname: "customer_po",
            label: __("Customer PO"),
            fieldtype: "Data"
        },
    ]
};
