# import frappe

# def execute():
#     items = frappe.get_all("Item", filters={"disabled": 0}, fields=["name", "safety_stock"])

#     for item in items:
#         item_code = item.name
#         safety_stock = item.safety_stock or 0

#         if safety_stock == 0:
#             continue

#         # Get actual stock from warehouse "Stores - UMD"
#         actual_stock = frappe.db.get_value("Bin", {
#             "item_code": item_code,
#             "warehouse": "Stores - UMD"
#         }, "actual_qty") or 0

#         # Get incoming qty (to receive from PO)
#         pending_qty = frappe.db.sql("""
#             SELECT SUM(poi.qty - IFNULL(poi.received_qty, 0)) AS qty
#             FROM `tabPurchase Order Item` poi
#             JOIN `tabPurchase Order` po ON po.name = poi.parent
#             WHERE poi.item_code = %s
#               AND po.status = 'To Receive and Bill'
#               AND po.docstatus = 1
#         """, (item_code,), as_dict=True)[0].qty or 0

#         reorder_qty = max((safety_stock * 2) - actual_stock - pending_qty, 0)

#         # Update or insert
#         existing = frappe.get_all("Item Reorder", filters={
#             "parent": item_code,
#             "warehouse": "Stores - UMD"
#         }, limit=1)

#         if existing:
#             frappe.db.set_value("Item Reorder", existing[0].name, "warehouse_reorder_level", safety_stock)
#             frappe.db.set_value("Item Reorder", existing[0].name, "warehouse_reorder_qty", reorder_qty)
#         else:
#             frappe.get_doc({
#                 "doctype": "Item Reorder",
#                 "parent": item_code,
#                 "parenttype": "Item",
#                 "parentfield": "reorder_items",
#                 "warehouse": "Stores - UMD",
#                 "warehouse_reorder_level": safety_stock,
#                 "warehouse_reorder_qty": reorder_qty,
#                 "material_request_type": "Purchase"
#             }).insert(ignore_permissions=True)

#     frappe.db.commit()

#============================================================Multi-warehouse version============================================================
# import frappe

# def execute():
#     items = frappe.get_all("Item", filters={"disabled": 0}, fields=["name", "safety_stock"])

    
#     warehouses = frappe.db.get_all(
#         "Warehouse",
#         filters={"disabled": 0, "name": ["like", "Stores%"]},
#         pluck="name"
#     )

#     for item in items:
#         item_code = item.name
#         safety_stock = item.safety_stock or 0

#         if safety_stock == 0:
#             continue

#         for warehouse in warehouses:
            
#             actual_stock = frappe.db.get_value("Bin", {
#                 "item_code": item_code,
#                 "warehouse": warehouse
#             }, "actual_qty") or 0

#             # (dalam proses pengiriman)
#             pending_qty = frappe.db.sql("""
#                 SELECT SUM(poi.qty - IFNULL(poi.received_qty, 0)) AS qty
#                 FROM `tabPurchase Order Item` poi
#                 JOIN `tabPurchase Order` po ON po.name = poi.parent
#                 WHERE poi.item_code = %s
#                   AND poi.warehouse = %s
#                   AND po.status = 'To Receive and Bill'
#                   AND po.docstatus = 1
#             """, (item_code, warehouse), as_dict=True)[0].qty or 0

            
#             reorder_qty = max((safety_stock * 2) - actual_stock - pending_qty, 0)

            
#             existing = frappe.get_all("Item Reorder", filters={
#                 "parent": item_code,
#                 "warehouse": warehouse
#             }, limit=1)

#             if existing:
#                 frappe.db.set_value("Item Reorder", existing[0].name, {
#                     "warehouse_reorder_level": safety_stock,
#                     "warehouse_reorder_qty": reorder_qty
#                 })
#             else:
#                 frappe.get_doc({
#                     "doctype": "Item Reorder",
#                     "parent": item_code,
#                     "parenttype": "Item",
#                     "parentfield": "reorder_items",
#                     "warehouse": warehouse,
#                     "warehouse_reorder_level": safety_stock,
#                     "warehouse_reorder_qty": reorder_qty,
#                     "material_request_type": "Purchase"
#                 }).insert(ignore_permissions=True)

#     frappe.db.commit()

# import frappe

# def execute():
#     # Ambil semua item yang aktif dan memiliki safety stock
#     items = frappe.get_all("Item", filters={"disabled": 0}, fields=["name", "safety_stock"])

#     for item in items:
#         item_code = item.name
#         safety_stock = item.safety_stock or 0
#         if safety_stock == 0:
#             continue  # skip kalau tidak ada safety stock

#         # Ambil default warehouse dan company dari Item Defaults
#         item_defaults = frappe.get_all("Item Default", filters={"parent": item_code}, fields=[
#             "company", "default_warehouse"
#         ])

#         for d in item_defaults:
#             company = d.company
#             warehouse = d.default_warehouse
#             if not warehouse:
#                 continue

#             # Ambil stock aktual di warehouse ini
#             actual_stock = frappe.db.get_value("Bin", {
#                 "item_code": item_code,
#                 "warehouse": warehouse
#             }, "actual_qty") or 0

#             # Ambil qty yang sedang dipesan tapi belum diterima
#             pending_qty = frappe.db.sql("""
#                 SELECT SUM(poi.qty - IFNULL(poi.received_qty, 0)) AS qty
#                 FROM `tabPurchase Order Item` poi
#                 JOIN `tabPurchase Order` po ON po.name = poi.parent
#                 WHERE poi.item_code = %s
#                   AND poi.warehouse = %s
#                   AND po.status IN ('To Receive', 'To Receive and Bill')
#                   AND po.docstatus = 1
#             """, (item_code, warehouse), as_dict=True)[0].qty or 0

#             reorder_qty = max((safety_stock * 2) - actual_stock - pending_qty, 0)
#             if reorder_qty <= 0:
#                 continue

#             # Cek apakah sudah ada Item Reorder untuk warehouse ini
#             existing = frappe.get_all("Item Reorder", filters={
#                 "parent": item_code,
#                 "warehouse": warehouse
#             }, limit=1)

#             if existing:
#                 frappe.db.set_value("Item Reorder", existing[0].name, {
#                     "warehouse_reorder_level": safety_stock,
#                     "warehouse_reorder_qty": reorder_qty
#                 })
#             else:
#                 # Buat Item Reorder baru
#                 frappe.get_doc({
#                     "doctype": "Item Reorder",
#                     "parent": item_code,
#                     "parenttype": "Item",
#                     "parentfield": "reorder_items",
#                     "warehouse": warehouse,
#                     "warehouse_reorder_level": safety_stock,
#                     "warehouse_reorder_qty": reorder_qty,
#                     "material_request_type": "Purchase"
#                 }).insert(ignore_permissions=True)

#     frappe.db.commit()
#     frappe.msgprint("Item Reorder Rules berhasil diperbarui.")


# import frappe

# def execute():
#     items = frappe.get_all("Item", filters={"disabled": 0}, fields=["name", "safety_stock"])

#     for item in items:
#         item_code = item.name
#         safety_stock = item.safety_stock or 0
#         if safety_stock == 0:
#             continue

#         item_defaults = frappe.get_all("Item Default", filters={"parent": item_code}, fields=[
#             "company", "default_warehouse"
#         ])

#         for d in item_defaults:
#             company = d.company
#             warehouse = d.default_warehouse
#             if not warehouse:
#                 continue

#             actual_stock = frappe.db.get_value("Bin", {
#                 "item_code": item_code,
#                 "warehouse": warehouse
#             }, "actual_qty") or 0

#             pending_qty = frappe.db.sql("""
#                 SELECT SUM(poi.qty - IFNULL(poi.received_qty, 0)) AS qty
#                 FROM `tabPurchase Order Item` poi
#                 JOIN `tabPurchase Order` po ON po.name = poi.parent
#                 WHERE poi.item_code = %s
#                   AND poi.warehouse = %s
#                   AND po.status IN ('To Receive', 'To Receive and Bill')
#                   AND po.docstatus = 1
#             """, (item_code, warehouse), as_dict=True)[0].qty or 0

#             reorder_qty = max((safety_stock * 2) - actual_stock - pending_qty, 0)

#             print(f"\n[ITEM] {item_code}")
#             print(f"  Safety Stock: {safety_stock}")
#             print(f"  Warehouse: {warehouse}")
#             print(f"  Actual Qty: {actual_stock}")
#             print(f"  Pending Qty: {pending_qty}")
#             print(f"  Reorder Qty: {reorder_qty}")

#             if reorder_qty <= 0:
#                 continue

#             item_doc = frappe.get_doc("Item", item_code)

#             updated = False
#             for reorder_row in item_doc.reorder_levels:
#                 if reorder_row.warehouse == warehouse:
#                     reorder_row.warehouse_reorder_level = safety_stock
#                     reorder_row.warehouse_reorder_qty = reorder_qty
#                     updated = True
#                     break

#             if updated:
#                 item_doc.save(ignore_permissions=True)
#             else:
#                 item_doc.append("reorder_levels", {
#                     "warehouse": warehouse,
#                     "warehouse_reorder_level": safety_stock,
#                     "warehouse_reorder_qty": reorder_qty,
#                     "material_request_type": "Purchase"
#                 })
#                 item_doc.save(ignore_permissions=True)

#     frappe.db.commit()
#     frappe.msgprint("Item Reorder Rules berhasil diperbarui.")


# import frappe

# def execute():
#     items = frappe.get_all("Item", filters={"disabled": 0}, fields=["name", "safety_stock"])

#     for item in items:
#         item_code = item.name
#         safety_stock = item.safety_stock or 0
#         if safety_stock == 0:
#             continue

#         item_defaults = frappe.get_all("Item Default", filters={"parent": item_code}, fields=[
#             "company", "default_warehouse"
#         ])

#         if not item_defaults:
#             continue

#         # Ambil dokumen item dan hapus semua reorder_levels yang tidak relevan
#         item_doc = frappe.get_doc("Item", item_code)

#         # Ambil warehouse dari item defaults
#         valid_warehouses = {d.default_warehouse for d in item_defaults if d.default_warehouse}

#         # Hapus reorder_levels yang tidak termasuk default warehouse
#         item_doc.reorder_levels = [
#             row for row in item_doc.reorder_levels
#             if row.warehouse in valid_warehouses
#         ]

#         for d in item_defaults:
#             warehouse = d.default_warehouse
#             if not warehouse:
#                 continue

#             actual_stock = frappe.db.get_value("Bin", {
#                 "item_code": item_code,
#                 "warehouse": warehouse
#             }, "actual_qty") or 0

#             pending_qty = frappe.db.sql("""
#                 SELECT SUM(poi.qty - IFNULL(poi.received_qty, 0)) AS qty
#                 FROM `tabPurchase Order Item` poi
#                 JOIN `tabPurchase Order` po ON po.name = poi.parent
#                 WHERE poi.item_code = %s
#                   AND poi.warehouse = %s
#                   AND po.status IN ('To Receive', 'To Receive and Bill')
#                   AND po.docstatus = 1
#             """, (item_code, warehouse), as_dict=True)[0].qty or 0

#             reorder_qty = max((safety_stock * 2) - actual_stock - pending_qty, 0)

#             print(f"\n[ITEM] {item_code}")
#             print(f"  Safety Stock: {safety_stock}")
#             print(f"  Warehouse: {warehouse}")
#             print(f"  Actual Qty: {actual_stock}")
#             print(f"  Pending Qty: {pending_qty}")
#             print(f"  Reorder Qty: {reorder_qty}")

#             if reorder_qty <= 0:
#                 item_doc.reorder_levels = [
#                     row for row in item_doc.reorder_levels
#                     if row.warehouse != warehouse
#                 ]
#                 continue

#             updated = False
#             for reorder_row in item_doc.reorder_levels:
#                 if reorder_row.warehouse == warehouse:
#                     reorder_row.warehouse_reorder_level = safety_stock
#                     reorder_row.warehouse_reorder_qty = reorder_qty
#                     reorder_row.material_request_type = "Purchase"
#                     updated = True
#                     break

#             if not updated:
#                 item_doc.append("reorder_levels", {
#                     "warehouse": warehouse,
#                     "warehouse_reorder_level": safety_stock,
#                     "warehouse_reorder_qty": reorder_qty,
#                     "material_request_type": "Purchase"
#                 })

#         item_doc.save(ignore_permissions=True)

#     frappe.db.commit()
#     frappe.msgprint("Item Reorder Rules berhasil diperbarui.")

import frappe
import math

def execute():
    items = frappe.get_all("Item", filters={"disabled": 0}, fields=["name", "safety_stock"])

    for item in items:
        item_code = item.name
        safety_stock = item.safety_stock or 0

        if 0 < safety_stock < 1:
            safety_stock = 1
        else:
            safety_stock = round(safety_stock)

        if safety_stock == 0:
            continue

        item_defaults = frappe.get_all("Item Default", filters={"parent": item_code}, fields=[
            "company", "default_warehouse"
        ])

        if not item_defaults:
            continue

        item_doc = frappe.get_doc("Item", item_code)

        valid_warehouses = {d.default_warehouse for d in item_defaults if d.default_warehouse}

        # Hapus reorder_levels yang tidak valid
        item_doc.reorder_levels = [
            row for row in item_doc.reorder_levels
            if row.warehouse in valid_warehouses
        ]

        for d in item_defaults:
            warehouse = d.default_warehouse
            if not warehouse:
                continue

            actual_stock = frappe.db.get_value("Bin", {
                "item_code": item_code,
                "warehouse": warehouse
            }, "actual_qty") or 0

            pending_qty = frappe.db.sql("""
                SELECT SUM(poi.qty - IFNULL(poi.received_qty, 0)) AS qty
                FROM `tabPurchase Order Item` poi
                JOIN `tabPurchase Order` po ON po.name = poi.parent
                WHERE poi.item_code = %s
                  AND poi.warehouse = %s
                  AND po.status IN ('To Receive', 'To Receive and Bill')
                  AND po.docstatus = 1
            """, (item_code, warehouse), as_dict=True)[0].qty or 0

            reorder_qty = max((safety_stock * 2) - actual_stock - pending_qty, 0)

            print(f"\n[ITEM] {item_code}")
            print(f"  Safety Stock: {safety_stock}")
            print(f"  Warehouse: {warehouse}")
            print(f"  Actual Qty: {actual_stock}")
            print(f"  Pending Qty: {pending_qty}")
            print(f"  Reorder Qty: {reorder_qty}")

            if reorder_qty <= 0:
                item_doc.reorder_levels = [
                    row for row in item_doc.reorder_levels
                    if row.warehouse != warehouse
                ]
                continue

            updated = False
            for reorder_row in item_doc.reorder_levels:
                if reorder_row.warehouse == warehouse:
                    reorder_row.warehouse_reorder_level = safety_stock
                    reorder_row.warehouse_reorder_qty = reorder_qty
                    reorder_row.material_request_type = "Purchase"
                    updated = True
                    break

            if not updated:
                item_doc.append("reorder_levels", {
                    "warehouse": warehouse,
                    "warehouse_reorder_level": safety_stock,
                    "warehouse_reorder_qty": reorder_qty,
                    "material_request_type": "Purchase"
                })

        item_doc.save(ignore_permissions=True)

    frappe.db.commit()
    frappe.msgprint("Item Reorder Rules berhasil diperbarui.")
