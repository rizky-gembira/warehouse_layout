
# import frappe
# from frappe.utils import today
# from collections import defaultdict


# @frappe.whitelist()
# def sync_display_stock(floor_id, posting_date=None):

#     # ── 1. Set tanggal ─────────────────────────────
#     if not posting_date:
#         posting_date = today()

#     # ── 2. Ambil warehouse dari SITE ──────────────
#     warehouse_data = frappe.db.sql("""
#         SELECT s.erpnext_warehouse
#         FROM `tabWL Floor` f
#         JOIN `tabWL Warehouse Area` wa ON wa.name = f.warehouse_area
#         JOIN `tabWL Site` s ON s.name = wa.site
#         WHERE f.name = %s
#     """, floor_id)

#     warehouse = warehouse_data[0][0] if warehouse_data else None

#     if not warehouse:
#         frappe.throw(f"Warehouse ERPNext tidak ditemukan untuk floor {floor_id}")

#     # ── 3. Ambil invoice yang BELUM pernah di-sync ─────────
#     rows = frappe.db.sql("""
#         SELECT
#             si.name as invoice,
#             sii.item_code,
#             sii.qty
#         FROM `tabSales Invoice Item` sii
#         JOIN `tabSales Invoice` si ON si.name = sii.parent

#         LEFT JOIN `tabWL Sync Log` log 
#             ON log.sales_invoice = si.name

#         WHERE
#             si.docstatus = 1
#             AND si.posting_date = %s
#             AND sii.item_code IS NOT NULL
#             AND sii.warehouse = %s
#             AND log.sales_invoice IS NULL
#     """, (posting_date, warehouse), as_dict=True)

#     if not rows:
#         return {
#             "success": True,
#             "message": "Tidak ada invoice baru untuk diproses",
#             "updated_bins": 0,
#             "items_processed": 0
#         }

#     # ── 4. Group by invoice ─────────────────────────
#     invoice_map = defaultdict(list)
#     for r in rows:
#         invoice_map[r.invoice].append(r)

#     updated = 0

#     # ── 5. Process per invoice ─────────────────────
#     for inv, items in invoice_map.items():

#         try:
#             for row in items:
#                 item_code = row.item_code
#                 sold_qty  = float(row.qty or 0)

#                 # 🔹 Ambil bin DISPLAY
#                 bins = frappe.db.sql("""
#                     SELECT name, qty, max_qty
#                     FROM `tabWL Bin`
#                     WHERE
#                         item_code = %s
#                         AND name LIKE %s
#                 """, (item_code, "%-DISP-%"), as_dict=True)

#                 if not bins:
#                     continue

#                 for b in bins:
#                     current_qty = float(b.qty or 0)
#                     max_qty_val = float(b.max_qty or 0)

#                     new_qty = max(0, current_qty - sold_qty)

#                     fill_rate = 0
#                     if max_qty_val > 0:
#                         fill_rate = (new_qty / max_qty_val) * 100

#                     frappe.db.set_value(
#                         "WL Bin",
#                         b.name,
#                         {
#                             "qty": new_qty,
#                             "fill_rate": fill_rate
#                         },
#                         update_modified=False
#                     )

#                     updated += 1

#             # ── 6. SIMPAN LOG (INI KUNCI ANTI DOUBLE) ─────────
#             frappe.get_doc({
#                 "doctype": "WL Sync Log",
#                 "sales_invoice": inv,
#                 "floor": floor_id,
#                 "posting_date": posting_date,
#                 "status": "Success"
#             }).insert(ignore_permissions=True)

#         except Exception as e:
#             # optional: log gagal
#             frappe.get_doc({
#                 "doctype": "WL Sync Log",
#                 "sales_invoice": inv,
#                 "floor": floor_id,
#                 "posting_date": posting_date,
#                 "status": "Failed"
#             }).insert(ignore_permissions=True)

#     # ── 7. Commit ──────────────────────────────────
#     frappe.db.commit()

#     return {
#         "success": True,
#         "updated_bins": updated,
#         "items_processed": len(rows),
#         "invoice_processed": len(invoice_map)
#     }


import frappe
from frappe.utils import today
from collections import defaultdict


@frappe.whitelist()
def sync_display_stock(floor_id, posting_date=None):

    # ── 1. Default tanggal ─────────────────────────
    if not posting_date:
        posting_date = today()

    # ── 2. Ambil warehouse dari SITE ───────────────
    warehouse_data = frappe.db.sql("""
        SELECT s.erpnext_warehouse
        FROM `tabWL Floor` f
        JOIN `tabWL Warehouse Area` wa ON wa.name = f.warehouse_area
        JOIN `tabWL Site` s ON s.name = wa.site
        WHERE f.name = %s
    """, floor_id)

    warehouse = warehouse_data[0][0] if warehouse_data else None

    if not warehouse:
        frappe.throw(f"Warehouse ERPNext tidak ditemukan untuk floor {floor_id}")

    # ── 3. Ambil invoice yang BELUM di-sync ────────
    rows = frappe.db.sql("""
        SELECT
            si.name as invoice,
            sii.item_code,
            sii.qty
        FROM `tabSales Invoice Item` sii
        JOIN `tabSales Invoice` si ON si.name = sii.parent

        LEFT JOIN `tabWL Sync Log` log 
            ON log.sales_invoice = si.name

        WHERE
            si.docstatus = 1
            AND si.posting_date = %s
            AND sii.item_code IS NOT NULL
            AND sii.warehouse = %s
            AND log.sales_invoice IS NULL
    """, (posting_date, warehouse), as_dict=True)

    if not rows:
        return {
            "success": True,
            "message": "Tidak ada invoice baru untuk diproses",
            "updated_bins": 0,
            "items_processed": 0,
            "invoice_processed": 0,
            "updated_bin_list": []
        }

    # ── 4. Group per invoice ───────────────────────
    invoice_map = defaultdict(list)
    for r in rows:
        invoice_map[r.invoice].append(r)

    updated = 0
    updated_bin_list = []

    # ── 5. Process per invoice ─────────────────────
    for inv, items in invoice_map.items():

        try:
            for row in items:
                item_code = row.item_code
                sold_qty  = float(row.qty or 0)

                # 🔹 Ambil BIN DISPLAY
                bins = frappe.db.sql("""
                    SELECT name, qty, max_qty
                    FROM `tabWL Bin`
                    WHERE
                        item_code = %s
                        AND name LIKE %s
                """, (item_code, "%-DISP-%"), as_dict=True)

                if not bins:
                    continue

                for b in bins:
                    current_qty = float(b.qty or 0)
                    max_qty_val = float(b.max_qty or 0)

                    # 🔥 LOGIC: kalau sales > stock → jadi 0
                    new_qty = max(0, current_qty - sold_qty)

                    # 🔹 Hitung fill rate
                    fill_rate = 0
                    if max_qty_val > 0:
                        fill_rate = (new_qty / max_qty_val) * 100

                    # buat status based on fill rate
                    if new_qty == 0:
                        status = "EMPTY"
                    elif fill_rate < 50:
                        status = "LOW"
                    elif fill_rate < 80:
                        status = "MEDIUM"
                    elif fill_rate < 100:
                        status = "HIGH"
                    else:
                        status = "FULL"

                    # 🔹 Update DB
                    frappe.db.set_value(
                        "WL Bin",
                        b.name,
                        {
                            "qty": new_qty,
                            "fill_rate": fill_rate
                        },
                        update_modified=False
                    )

                    updated += 1

                    # 🔥 SIMPAN UNTUK FEEDBACK UI
                    updated_bin_list.append({
                        "bin_id": b.name,
                        "item_code": item_code,
                        "old_qty": current_qty,
                        "new_qty": new_qty,
                        "fill_rate": round(fill_rate, 1),
                        "status": status
                    })

            # ── 6. LOG SUCCESS (ANTI DOUBLE) ────────
            frappe.get_doc({
                "doctype": "WL Sync Log",
                "sales_invoice": inv,
                "floor": floor_id,
                "posting_date": posting_date,
                "status": "Success"
            }).insert(ignore_permissions=True)

        except Exception as e:
            # 🔴 Log gagal
            frappe.get_doc({
                "doctype": "WL Sync Log",
                "sales_invoice": inv,
                "floor": floor_id,
                "posting_date": posting_date,
                "status": "Failed"
            }).insert(ignore_permissions=True)

    # ── 7. Commit ─────────────────────────────────
    frappe.db.commit()

    return {
        "success": True,
        "updated_bins": updated,
        "items_processed": len(rows),
        "invoice_processed": len(invoice_map),

        # 🔥 INI YANG DIPAKAI UI
        "updated_bin_list": updated_bin_list[:50]  # limit biar tidak berat
    }