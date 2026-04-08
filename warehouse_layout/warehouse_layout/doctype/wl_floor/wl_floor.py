# import frappe
# from frappe.model.document import Document


# class WLFloor(Document):
#     def autoname(self):
#         area = frappe.get_doc("WL Warehouse Area", self.warehouse_area)
#         floor_str = f"F{str(self.floor_number).zfill(2)}"
#         self.floor_id = f"{area.area_id}-{floor_str}"
#         self.name = self.floor_id


# @frappe.whitelist()
# def generate_layout(floor_id, aisle_count, aisle_start, sides,
#                     level_count, column_count,
#                     max_weight_kg=0, max_pallets=0,
#                     width_cm=0, depth_cm=0, height_cm=0,
#                     bin_type="Standard", max_qty=0):

#     aisle_count  = int(aisle_count)
#     aisle_start  = int(aisle_start)
#     level_count  = int(level_count)
#     column_count = int(column_count)

#     sides_list = ["R", "L"] if sides == "R+L" else [sides]

#     created_aisles = 0
#     created_racks  = 0
#     created_levels = 0
#     created_bins   = 0

#     for a in range(aisle_start, aisle_start + aisle_count):
#         aisle_str = f"A{str(a).zfill(2)}"
#         aisle_id  = f"{floor_id}-{aisle_str}"

#         if not frappe.db.exists("WL Aisle", aisle_id):
#             aisle_doc = frappe.get_doc({
#                 "doctype": "WL Aisle",
#                 "floor": floor_id,
#                 "aisle_number": a
#             })
#             aisle_doc.insert(ignore_permissions=True)
#             created_aisles += 1

#         for side in sides_list:
#             rack_id = f"{aisle_id}-{side}"

#             if not frappe.db.exists("WL Rack", rack_id):
#                 rack_doc = frappe.get_doc({
#                     "doctype": "WL Rack",
#                     "aisle": aisle_id,
#                     "side": side
#                 })
#                 rack_doc.insert(ignore_permissions=True)
#                 created_racks += 1

#             for l in range(1, level_count + 1):
#                 level_str = f"L{str(l).zfill(2)}"
#                 level_id  = f"{rack_id}-{level_str}"

#                 if not frappe.db.exists("WL Rack Level", level_id):
#                     level_doc = frappe.get_doc({
#                         "doctype": "WL Rack Level",
#                         "rack": rack_id,
#                         "level_number": l
#                     })
#                     level_doc.insert(ignore_permissions=True)
#                     created_levels += 1

#                 for c in range(1, column_count + 1):
#                     col_str = f"C{str(c).zfill(2)}"
#                     bin_id  = f"{level_id}-{col_str}"

#                     if not frappe.db.exists("WL Bin", bin_id):
#                         bin_doc = frappe.get_doc({
#                             "doctype": "WL Bin",
#                             "rack_level": level_id,
#                             "column_number": c,
#                             "max_weight_kg": float(max_weight_kg),
#                             "max_pallets":   int(max_pallets),
#                             "width_cm":      float(width_cm),
#                             "depth_cm":      float(depth_cm),
#                             "height_cm":     float(height_cm),
#                             "bin_type":      bin_type,
#                             "max_qty":       float(max_qty),
#                             "is_active":     1
#                         })
#                         bin_doc.insert(ignore_permissions=True)
#                         created_bins += 1

#     frappe.db.commit()

#     return {
#         "success":      True,
#         "aisle_count":  created_aisles,
#         "rack_count":   created_racks,
#         "level_count":  created_levels,
#         "bin_count":    created_bins
#     }

import frappe
import openpyxl
import os
from frappe.model.document import Document
from frappe.utils.file_manager import save_file


class WLFloor(Document):
    def autoname(self):
        area = frappe.get_doc("WL Warehouse Area", self.warehouse_area)
        floor_str = f"F{str(self.floor_number).zfill(2)}"
        self.floor_id = f"{area.area_id}-{floor_str}"
        self.name = self.floor_id


# ── Generate Layout ─────────────────────────────────────────────────────────
@frappe.whitelist()
def generate_layout(floor_id, aisle_count, aisle_start, sides,
                    shelving_count,
                    level_count, column_count,
                    max_weight_kg=0, max_pallets=0,
                    width_cm=0, depth_cm=0, height_cm=0,
                    bin_type="Standard", max_qty=0):

    aisle_count    = int(aisle_count)
    aisle_start    = int(aisle_start)
    shelving_count = int(shelving_count)
    level_count    = int(level_count)
    column_count   = int(column_count)

    sides_list = ["R", "L"] if sides == "R+L" else [sides]

    created = {
        "aisles": 0,
        "racks": 0,
        "shelvings": 0,
        "levels": 0,
        "bins": 0
    }

    for a in range(aisle_start, aisle_start + aisle_count):
        aisle_str = f"A{str(a).zfill(2)}"
        aisle_id  = f"{floor_id}-{aisle_str}"

        if not frappe.db.exists("WL Aisle", aisle_id):
            frappe.get_doc({
                "doctype": "WL Aisle",
                "floor": floor_id,
                "aisle_number": a
            }).insert(ignore_permissions=True)
            created["aisles"] += 1

        for side in sides_list:
            rack_id = f"{aisle_id}-{side}"

            if not frappe.db.exists("WL Rack", rack_id):
                frappe.get_doc({
                    "doctype": "WL Rack",
                    "aisle": aisle_id,
                    "side": side
                }).insert(ignore_permissions=True)
                created["racks"] += 1

            # 🔥 NEW LAYER
            for s in range(1, shelving_count + 1):
                shelving_str = f"S{str(s).zfill(2)}"
                shelving_id  = f"{rack_id}-{shelving_str}"

                if not frappe.db.exists("WL Shelving", shelving_id):
                    frappe.get_doc({
                        "doctype": "WL Shelving",
                        "rack": rack_id,
                        "shelving_number": s
                    }).insert(ignore_permissions=True)
                    created["shelvings"] += 1

                for l in range(1, level_count + 1):
                    level_str = f"L{str(l).zfill(2)}"
                    level_id  = f"{shelving_id}-{level_str}"

                    if not frappe.db.exists("WL Rack Level", level_id):
                        frappe.get_doc({
                            "doctype": "WL Rack Level",
                            "shelving": shelving_id,
                            "level_number": l
                        }).insert(ignore_permissions=True)
                        created["levels"] += 1

                    for c in range(1, column_count + 1):
                        col_str = f"C{str(c).zfill(2)}"
                        bin_id  = f"{level_id}-{col_str}"

                        if not frappe.db.exists("WL Bin", bin_id):
                            frappe.get_doc({
                                "doctype": "WL Bin",
                                "rack_level": level_id,
                                "column_number": c,
                                "max_weight_kg": float(max_weight_kg),
                                "max_pallets": int(max_pallets),
                                "width_cm": float(width_cm),
                                "depth_cm": float(depth_cm),
                                "height_cm": float(height_cm),
                                "bin_type": bin_type,
                                "max_qty": float(max_qty),
                                "is_active": 1
                            }).insert(ignore_permissions=True)
                            created["bins"] += 1

    frappe.db.commit()
    return {
        "success": True,
        "aisle_count": created["aisles"],
        "rack_count": created["racks"],
        "shelving_count": created["shelvings"],
        "level_count": created["levels"],
        "bin_count": created["bins"]
    }


# ── Export Bin Template ──────────────────────────────────────────────────────
@frappe.whitelist()
def export_bin_template(floor_id):

    bins = frappe.db.sql("""
        SELECT
            b.name AS bin_id,

            a.aisle_number,
            r.side,
            sh.shelving_number,
            rl.level_number,
            b.column_number,

            s.erpnext_warehouse,

            b.item_code,
            b.item_name,
            b.qty,
            b.max_qty,
            b.bin_type

        FROM `tabWL Bin` b
        JOIN `tabWL Rack Level` rl ON rl.name = b.rack_level
        JOIN `tabWL Shelving` sh   ON sh.name = rl.shelving
        JOIN `tabWL Rack` r        ON r.name  = sh.rack
        JOIN `tabWL Aisle` a       ON a.name  = r.aisle
        JOIN `tabWL Floor` f       ON f.name  = a.floor
        JOIN `tabWL Warehouse Area` wa ON wa.name = f.warehouse_area
        JOIN `tabWL Site` s        ON s.name  = wa.site

        WHERE f.name = %s
        ORDER BY a.aisle_number, r.side, sh.shelving_number, rl.level_number, b.column_number
    """, floor_id, as_dict=True)

    if not bins:
        frappe.throw(f"Tidak ada bin untuk floor {floor_id}")

    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Bin Assignment"

    headers = [
        "Bin ID",
        "Aisle",
        "Side",
        "Shelving",
        "Level",
        "Column",
        "Warehouse",
        "Item Code",
        "Item Name",
        "Qty",
        "Max Qty",
        "Bin Type"
    ]
    ws.append(headers)

    # Header styling
    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    # Fill data
    for b in bins:
        ws.append([
            b.bin_id,
            f"A{str(b.aisle_number).zfill(2)}",
            b.side,
            f"S{str(b.shelving_number).zfill(2)}",
            f"L{str(b.level_number).zfill(2)}",
            f"C{str(b.column_number).zfill(2)}",
            b.erpnext_warehouse or "",
            b.item_code or "",
            b.item_name or "",
            b.qty or 0,
            b.max_qty or 0,
            b.bin_type or "Standard"
        ])

    # Freeze header
    ws.freeze_panes = "A2"

    # Enable filter
    ws.auto_filter.ref = ws.dimensions

    # Grey out readonly columns
    grey_fill = PatternFill(start_color="D9D9D9", end_color="D9D9D9", fill_type="solid")
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for col_idx in [1,2,3,4,5,6,7,9,12]:
            row[col_idx - 1].fill = grey_fill

    # Auto width
    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 40)

    # Save
    filename = f"bin_template_{floor_id}.xlsx"
    temp_path = f"/tmp/{filename}"
    wb.save(temp_path)

    from frappe.utils.file_manager import save_file
    import os

    with open(temp_path, "rb") as f:
        file_doc = save_file(
            filename,
            f.read(),
            "WL Floor",
            floor_id,
            is_private=0
        )

    os.remove(temp_path)

    return {"file_url": file_doc.file_url}

# @frappe.whitelist()
# def export_bin_template(floor_id):
#     # Ambil semua bin di bawah floor ini
#     bins = frappe.db.sql("""
#         SELECT
#             b.name         AS bin_id,
#             b.item_code,
#             b.item_name,
#             b.qty,
#             b.max_qty,
#             b.bin_type,
#             s.erpnext_warehouse
#         FROM `tabWL Bin` b
#         JOIN `tabWL Rack Level` rl ON rl.name = b.rack_level
#         JOIN `tabWL Shelving` sh   ON sh.name = rl.shelving
#         JOIN `tabWL Rack` r        ON r.name  = sh.rack
#         JOIN `tabWL Aisle` a       ON a.name  = r.aisle
#         JOIN `tabWL Floor` f       ON f.name  = a.floor
#         JOIN `tabWL Warehouse Area` wa ON wa.name = f.warehouse_area
#         JOIN `tabWL Site` s        ON s.name  = wa.site
#         WHERE f.name = %s
#         ORDER BY b.name
#     """, floor_id, as_dict=True)

#     if not bins:
#         frappe.throw(f"Tidak ada bin yang ditemukan untuk floor <b>{floor_id}</b>.")

#     # Buat workbook Excel
#     wb = openpyxl.Workbook()
#     ws = wb.active
#     ws.title = "Bin Item Assignment"

#     # Header
#     headers = ["Bin ID", "ERPNext Warehouse", "Item Code", "Item Name", "Qty", "Max Qty", "Bin Type"]
#     ws.append(headers)

#     # Style header
#     from openpyxl.styles import Font, PatternFill, Alignment
#     header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
#     for col_num, cell in enumerate(ws[1], 1):
#         cell.font      = Font(bold=True, color="FFFFFF")
#         cell.fill      = header_fill
#         cell.alignment = Alignment(horizontal="center")

#     # Isi data
#     for b in bins:
#         ws.append([
#             b.bin_id,
#             b.erpnext_warehouse or "",
#             b.item_code   or "",
#             b.item_name   or "",
#             b.qty         or 0,
#             b.max_qty     or 0,
#             b.bin_type    or "Standard"
#         ])

#     # Lock kolom read-only (Bin ID, ERPNext Warehouse, Item Name, Bin Type)
#     # dengan cara grey-out (tidak bisa lock cell di openpyxl tanpa sheet protection)
#     grey_fill = PatternFill(start_color="D9D9D9", end_color="D9D9D9", fill_type="solid")
#     for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
#         for col_idx in [1, 2, 4, 7]:  # Bin ID, Warehouse, Item Name, Bin Type
#             row[col_idx - 1].fill = grey_fill

#     # Auto width kolom
#     for col in ws.columns:
#         max_len = max((len(str(cell.value or "")) for cell in col), default=10)
#         ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 60)

#     # Simpan ke file sementara
#     filename  = f"bin_template_{floor_id}.xlsx"
#     temp_path = f"/tmp/{filename}"
#     wb.save(temp_path)

#     # Upload ke Frappe file manager
#     with open(temp_path, "rb") as f:
#         file_doc = save_file(
#             filename,
#             f.read(),
#             "WL Floor",
#             floor_id,
#             is_private=0
#         )

#     os.remove(temp_path)
#     return {"file_url": file_doc.file_url}


# ── Import Item Assignment ───────────────────────────────────────────────────
@frappe.whitelist()
def import_item_assignment(floor_id, file_url):
    import openpyxl
    from frappe.utils.file_manager import get_file_path

    file_path = get_file_path(file_url)
    wb = openpyxl.load_workbook(file_path)
    ws = wb.active

    updated = 0
    skipped = 0
    errors  = []

    # Baca dari baris 2 (skip header)
    for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if not row or not row[0]:
            skipped += 1
            continue

        # ─────────────────────────────────────────
        # Mapping kolom (sesuai export terbaru)
        # ─────────────────────────────────────────
        bin_id    = str(row[0]).strip()

        aisle     = str(row[1]).strip() if row[1] else ""
        side      = str(row[2]).strip() if row[2] else ""
        shelving  = str(row[3]).strip() if row[3] else ""

        item_code = str(row[7]).strip() if row[7] else ""
        qty       = row[9] or 0
        max_qty   = row[10] or 0

        # ─────────────────────────────────────────
        # Skip jika item kosong
        # ─────────────────────────────────────────
        if not item_code:
            skipped += 1
            continue

        # ─────────────────────────────────────────
        # VALIDASI STRUKTUR (anti salah edit Excel)
        # ─────────────────────────────────────────
        expected_prefix = f"{floor_id}-{aisle}-{side}-{shelving}"

        if aisle and not bin_id.startswith(expected_prefix):
            errors.append(
                f"Baris {row_num}: Struktur lokasi tidak sesuai dengan Bin ID "
                f"({aisle}-{side}-{shelving})"
            )
            continue

        # ─────────────────────────────────────────
        # Validasi bin exists
        # ─────────────────────────────────────────
        if not frappe.db.exists("WL Bin", bin_id):
            errors.append(f"Baris {row_num}: Bin <b>{bin_id}</b> tidak ditemukan.")
            continue

        # ─────────────────────────────────────────
        # Validasi item exists
        # ─────────────────────────────────────────
        if not frappe.db.exists("Item", item_code):
            errors.append(
                f"Baris {row_num}: Item <b>{item_code}</b> tidak ditemukan di ERPNext."
            )
            continue

        # ─────────────────────────────────────────
        # Validasi duplikat item di bin lain
        # ─────────────────────────────────────────
        existing = frappe.db.get_value(
            "WL Bin",
            {"item_code": item_code, "name": ("!=", bin_id)},
            "name"
        )
        if existing:
            errors.append(
                f"Baris {row_num}: Item <b>{item_code}</b> sudah ada di bin <b>{existing}</b>."
            )
            continue

        # ─────────────────────────────────────────
        # Update data
        # ─────────────────────────────────────────
        try:
            bin_doc            = frappe.get_doc("WL Bin", bin_id)
            bin_doc.item_code  = item_code
            bin_doc.qty        = float(qty)
            bin_doc.max_qty    = float(max_qty)
            bin_doc.save(ignore_permissions=True)
            updated += 1

        except Exception as e:
            errors.append(
                f"Baris {row_num}: Gagal update bin <b>{bin_id}</b> — {str(e)}"
            )

    frappe.db.commit()

    return {
        "success": True,
        "updated": updated,
        "skipped": skipped,
        "errors":  errors
    }

# @frappe.whitelist()
# def import_item_assignment(floor_id, file_url):
#     import openpyxl
#     from frappe.utils.file_manager import get_file_path

#     file_path = get_file_path(file_url)
#     wb = openpyxl.load_workbook(file_path)
#     ws = wb.active

#     updated = 0
#     skipped = 0
#     errors  = []

#     # Baca dari baris 2 (skip header)
#     for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
#         if not row or not row[0]:
#             skipped += 1
#             continue

#         bin_id    = str(row[0]).strip()
#         item_code = str(row[2]).strip() if row[2] else ""
#         qty       = row[4] or 0
#         max_qty   = row[5] or 0

#         # Skip baris yang item_code kosong
#         if not item_code:
#             skipped += 1
#             continue

#         # Validasi bin exists
#         if not frappe.db.exists("WL Bin", bin_id):
#             errors.append(f"Baris {row_num}: Bin <b>{bin_id}</b> tidak ditemukan.")
#             continue

#         # Validasi item exists
#         if not frappe.db.exists("Item", item_code):
#             errors.append(f"Baris {row_num}: Item <b>{item_code}</b> tidak ditemukan di ERPNext.")
#             continue

#         # Validasi duplikat item di bin lain
#         existing = frappe.db.get_value(
#             "WL Bin",
#             {"item_code": item_code, "name": ("!=", bin_id)},
#             "name"
#         )
#         if existing:
#             errors.append(
#                 f"Baris {row_num}: Item <b>{item_code}</b> sudah ada di bin <b>{existing}</b>."
#             )
#             continue

#         try:
#             bin_doc            = frappe.get_doc("WL Bin", bin_id)
#             bin_doc.item_code  = item_code
#             bin_doc.qty        = float(qty)
#             bin_doc.max_qty    = float(max_qty)
#             bin_doc.save(ignore_permissions=True)
#             updated += 1
#         except Exception as e:
#             errors.append(f"Baris {row_num}: Gagal update bin <b>{bin_id}</b> — {str(e)}")

#     frappe.db.commit()
#     return {
#         "success": True,
#         "updated": updated,
#         "skipped": skipped,
#         "errors":  errors
#     }