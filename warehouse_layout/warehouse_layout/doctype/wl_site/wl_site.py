# 

import frappe
from frappe.model.document import Document


class WLSite(Document):
    def autoname(self):
        self.city_code = self.city_code.upper().strip()
        self.site_code = self.site_code.upper().strip()
        self.site_id = f"{self.site_type}{self.city_code}-{self.site_code}"
        self.name = self.site_id

    def validate(self):
        if self.erpnext_warehouse:
            # Pastikan warehouse yang dipilih memang exist
            if not frappe.db.exists("Warehouse", self.erpnext_warehouse):
                frappe.throw(f"Warehouse <b>{self.erpnext_warehouse}</b> tidak ditemukan di ERPNext.")