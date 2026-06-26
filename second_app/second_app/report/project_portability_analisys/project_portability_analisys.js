// Copyright (c) 2026, mitun and contributors
// For license information, please see license.txt


frappe.query_reports["Project Portability Analisys"] = {
	"filters": [
        {
            "fieldname": "project",
            "label": "Project",
            "fieldtype": "Link",
            "options": "Project",
            "reqd": 1
        },
        {
            "fieldname": "from_date",
            "label": "From Date",
            "fieldtype": "Date"
        },
        {
            "fieldname": "to_date",
            "label": "To Date",
            "fieldtype": "Date"
        }
    ],
    "tree": true,
    "parent_field": "parent_item",
    "initial_depth": 0,
    "formatter": function(value, row, column, data, default_formatter) {
        value = default_formatter(value, row, column, data);
        
        if (column.fieldname == "amount" && data && data.indent === 0) {
            value = `<b>${value}</b>`;
        }
        
        return value;
    }
};
