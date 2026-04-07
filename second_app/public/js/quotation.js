// quotation.js
frappe.ui.form.on("Quotation", {
    party_name: function(frm) {
        // Customer changed - update all item rows
        frm.doc.items.forEach(function(row) {
            fetch_last_sold_rate(frm, row);
        });
    }
});

// Quotation Item child table event
frappe.ui.form.on("Quotation Item", {
    item_code: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        fetch_last_sold_rate(frm, row);
    },

    // Optional: When a new row is added
    items_add: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        fetch_last_sold_rate(frm, row);
    }
});

// Helper function to fetch last sold rate
function fetch_last_sold_rate(frm, row) {
    if (!frm.doc.party_name || !row.item_code) return;

    frappe.call({
        method: "second_app.api.quotation.get_custom_last_sold_rate",
        args: {
            customer: frm.doc.party_name,
            item_code: row.item_code
        },
        callback: function(r) {
            frappe.model.set_value(
                row.doctype,
                row.name,
                "custom_last_sold_rate",
                r.message || null
            );
        }
    });
}
