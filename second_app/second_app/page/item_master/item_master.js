frappe.pages['item-master'].on_page_load = function (wrapper) {

	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: 'Item List',
		single_column: true
	});

	let start = 0;
	let page_length = 20;

	page.set_primary_action(__('Add Item'), () => {
		add_new_row();
	});

	page.add_action_item(__('Delete Selected'), () => {

		let items = [];

		$(".row-select:checked").each(function () {
			items.push($(this).data("item"));
		});

		if (!items.length) {
			frappe.msgprint("Please select at least one row");
			return;
		}

		frappe.confirm(
			"Delete selected items?",
			function () {

				frappe.call({
					method:
						"second_app.second_app.page.item_master.item_master.bulk_delete",

					args: {
						items: items
					},

					callback: function () {

						frappe.show_alert({
							message: "Items Deleted",
							indicator: "red"
						});

						load_items();
					}
				});
			}
		);
	});

	$(page.body).html(`
		<div class="mb-3">
			<div id="item-grid"></div>
		</div>

		<div class="mt-3 d-flex justify-content-between">
			<button class="btn btn-default" id="prev-page">
				Previous
			</button>

			<button class="btn btn-default" id="next-page">
				Next
			</button>
		</div>
	`);

	$(`
		<style>
			#grid-body td{
				vertical-align: middle !important;
			}

			#grid-body .form-group,
			#grid-body .control-input-wrapper{
				margin-bottom:0px !important;
			}
		</style>
	`).appendTo("head");

	load_items();

	$(document).on("click", "#prev-page", function () {

		if (start >= page_length) {
			start -= page_length;
			load_items();
		}
	});

	$(document).on("click", "#next-page", function () {

		start += page_length;
		load_items();
	});

	function load_items() {

		frappe.call({
			method: "second_app.second_app.page.item_master.item_master.get_items",
			args: {
				start: start,
				page_length: page_length
			},
			callback: function (r) {
				render_grid(r.message || []);
			}
		});
	}

	function render_grid(data) {

		let html = `
			<table class="table table-bordered">
				<thead>
					<tr>
						<th style="width:50px">
							<input type="checkbox" id="select-all">
						</th>
						<th>Item Code</th>
						<th>Item Name</th>
						<th>Item Group</th>
						<th>Status</th>
						<th>Warehouse</th>
						<th>Qty</th>
						<th>Rate</th>
						<th>Action</th>
					</tr>
				</thead>

				<tbody id="grid-body">
		`;

		data.forEach((d, i) => {

			html += `
				<tr
					data-item="${d.name}"
					data-item-code="${d.item_code}">

					<td>
						<input
							type="checkbox"
							class="row-select"
							data-item="${d.name}">
					</td>

					<td>${d.item_code || ""}</td>

					<td>${d.item_name || ""}</td>

					<td>${d.item_group || ""}</td>

					<td>${d.status}</td>

					<td>
						<div
							class="warehouse-control"
							id="warehouse-${i}">
						</div>
					</td>

					<td>
						<input
							type="number"
							class="form-control qty"
							value="${d.qty || ''}">
					</td>

					<td>
						<input
							type="number"
							class="form-control rate"
							value="${d.rate || ''}">
					</td>

					<td>

						<i
							class="fa fa-trash text-danger delete-item"
							data-item="${d.name}"
							style="
								cursor:pointer;
								font-size:18px;">
						</i>

					</td>

				</tr>
			`;
		});

		html += `
				</tbody>
			</table>
		`;

		$("#item-grid").html(html);

		// create warehouse controls

		$("#grid-body tr").each(function (idx) {

			let row = $(this);

			let warehouse = frappe.ui.form.make_control({
				parent: row.find(".warehouse-control"),
				df: {
					fieldname: "warehouse",
					fieldtype: "Link",
					options: "Warehouse",

					get_query() {
						return {
							filters: {
								is_group: 0
							}
						};
					}
				},
				render_input: true
			});

			warehouse.refresh();

			if (data[idx].warehouse) {
				warehouse.set_value(
					data[idx].warehouse
				);
			}

			row.data(
				"warehouse_control",
				warehouse
			);

			warehouse.$input.on(
				"awesomplete-selectcomplete",
				function () {

					auto_create_stock(row);
				}
			);
		});
	}
		function add_new_row() {

		let row_id = frappe.utils.get_random(10);

		let row_html = `
			<tr id="${row_id}" class="new-item-row">

				<td>
					<input
						type="checkbox"
						class="new-row-select">
				</td>

				<td>
					<input
						type="text"
						class="form-control item-code">
				</td>

				<td>
					<input
						type="text"
						class="form-control item-name">
				</td>

				<td>
					<div class="item-group-control"></div>
				</td>

				<td class="status-cell">
					Draft
				</td>

				<td class="warehouse-cell">
					<div class="warehouse-control"></div>
				</td>

				<td>
					<input
						type="number"
						class="form-control qty">
				</td>

				<td>
					<input
						type="number"
						class="form-control rate">
				</td>

				<td>

					<i
						class="fa fa-trash text-danger delete-unsaved"
						style="
							cursor:pointer;
							font-size:18px;">
					</i>

				</td>

			</tr>
		`;

		$("#grid-body").prepend(row_html);

		setup_item_group(row_id);
		setup_warehouse_control(row_id);
	}

	function setup_item_group(row_id) {

		let row = $("#" + row_id);

		let item_group = frappe.ui.form.make_control({
			parent: row.find(".item-group-control"),

			df: {
				fieldname: "item_group",
				fieldtype: "Link",
				options: "Item Group"
			},

			render_input: true
		});

		item_group.refresh();

		item_group.$input.on(
			"awesomplete-selectcomplete",

			function () {

				let item_code =
					row.find(".item-code").val()?.trim();

				let item_name =
					row.find(".item-name").val()?.trim();

				let item_group_value =
					item_group.get_value();

				if (
					!item_code ||
					!item_name ||
					!item_group_value
				) {

					frappe.msgprint(
						"Item Code, Item Name and Item Group are mandatory"
					);

					return;
				}

				if (row.attr("data-item")) {
					return;
				}

				create_item(
					row,
					item_code,
					item_name,
					item_group_value
				);
			}
		);
	}

	function setup_warehouse_control(row_id) {

		let row = $("#" + row_id);

		let warehouse = frappe.ui.form.make_control({

			parent: row.find(".warehouse-control"),

			df: {
				fieldname: "warehouse",
				fieldtype: "Link",
				options: "Warehouse",

				get_query() {

					return {
						filters: {
							is_group: 0
						}
					};
				}
			},

			render_input: true
		});

		warehouse.refresh();

		row.data(
			"warehouse_control",
			warehouse
		);

		warehouse.$input.on(
			"awesomplete-selectcomplete",

			function () {

				auto_create_stock(row);
			}
		);
	}

	function create_item(
		row,
		item_code,
		item_name,
		item_group
	) {

		frappe.call({

			method:
				"second_app.second_app.page.item_master.item_master.create_item",

			args: {
				item_code,
				item_name,
				item_group
			},

			callback: function (r) {

				row.attr(
					"data-item",
					r.message.name
				);

				row.attr(
					"data-item-code",
					item_code
				);

				row.find(".status-cell")
					html(
						'<span class="text-success">Active</span>'
					);

				frappe.show_alert({
					message: "Item Created",
					indicator: "green"
				});
			}
		});
	}

	function auto_create_stock(row) {

		let item_code =
			row.attr("data-item-code");

		if (!item_code) {

			item_code =
				row.find(".item-code").val();
		}

		let qty =
			row.find(".qty").val();

		let rate =
			row.find(".rate").val();

		let warehouse_control =
			row.data("warehouse_control");

		if (!warehouse_control) {
			return;
		}

		let warehouse =
			warehouse_control.get_value();

		if (
			!item_code ||
			!qty ||
			!rate ||
			!warehouse
		) {
			return;
		}

		frappe.call({

			method:
				"second_app.second_app.page.item_master.item_master.create_stock_entry",

			args: {
				item_code,
				warehouse,
				qty,
				rate
			},

			callback: function () {

				frappe.show_alert({
					message:
						"Stock Entry Created",
					indicator:
						"green"
				});

				load_items();
			}
		});
	}
		$(document).on(
		"click",
		".delete-unsaved",
		function () {

			$(this)
				.closest("tr")
				.remove();
		}
	);


	$(document).on(
		"click",
		".delete-item",
		function () {

			let item =
				$(this).data("item");

			frappe.call({

				method:
					"second_app.second_app.page.item_master.item_master.item_has_stock_entries",

				args: {
					item: item
				},

				callback: function (r) {

					let message =
						r.message.has_stock

							? `This Item has Stock Entries.<br><br>
							   Do you want to delete both the Item and related Stock Entries?`

							: `Delete this Item?`;

					frappe.confirm(

						message,

						function () {

							frappe.call({

								method:
									"second_app.second_app.page.item_master.item_master.delete_item",

								args: {
									item: item
								},

								callback: function () {

									frappe.show_alert({
										message:
											"Item Deleted Successfully",
										indicator:
											"red"
									});

									load_items();
								}
							});
						}
					);
				}
			});
		}
	);


	$(document).on(
		"change",
		"#select-all",
		function () {

			$(".row-select").prop(
				"checked",
				$(this).prop("checked")
			);
		}
	);


	$(document).on(
		"change",
		".qty, .rate",
		function () {

			let row =
				$(this).closest("tr");

			let warehouse_control =
				row.data("warehouse_control");

			if (
				warehouse_control &&
				warehouse_control.get_value()
			) {

				auto_create_stock(row);
			}
		}
	);

};