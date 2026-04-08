# import frappe
# from frappe.model.document import Document

# class WLBin(Document):
#     def autoname(self):
#         level = frappe.get_doc("WL Rack Level", self.rack_level)
#         col_str = f"C{str(self.column_number).zfill(2)}"
#         self.bin_id = f"{level.level_id}-{col_str}"
#         self.name = self.bin_id

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime


class WLBin(Document):
    def autoname(self):
        level = frappe.get_doc("WL Rack Level", self.rack_level)
        col_str = f"C{str(self.column_number).zfill(2)}"
        self.bin_id = f"{level.level_id}-{col_str}"
        self.name = self.bin_id

    def validate(self):
        self._validate_duplicate_item()
        self._calculate_fill_rate()

    def _validate_duplicate_item(self):
        if not self.item_code:
            return
        # Cek apakah item ini sudah ada di bin lain (dalam floor yang sama)
        existing = frappe.db.get_value(
            "WL Bin",
            {
                "item_code": self.item_code,
                "name": ("!=", self.name or "")
            },
            ["name"],
            as_dict=True
        )
        if existing:
            frappe.throw(
                f"Item <b>{self.item_code}</b> sudah ada di Bin <b>{existing.name}</b>. "
                f"Satu item hanya boleh di satu bin."
            )

    def _calculate_fill_rate(self):
        if self.max_qty and self.max_qty > 0:
            self.fill_rate = round((self.qty or 0) / self.max_qty * 100, 2)
        else:
            self.fill_rate = 0

        if self.item_code:
            self.last_updated = now_datetime()
            
    def get_warehouse(self):
        """Traverse hierarchy ke atas untuk mendapatkan ERPNext Warehouse dari WL Site."""
        try:
            level    = frappe.get_doc("WL Rack Level", self.rack_level)
            rack     = frappe.get_doc("WL Rack", level.rack)
            aisle    = frappe.get_doc("WL Aisle", rack.aisle)
            floor    = frappe.get_doc("WL Floor", aisle.floor)
            area     = frappe.get_doc("WL Warehouse Area", floor.warehouse_area)
            site     = frappe.get_doc("WL Site", area.site)
            return site.erpnext_warehouse
        except Exception:
            return None            