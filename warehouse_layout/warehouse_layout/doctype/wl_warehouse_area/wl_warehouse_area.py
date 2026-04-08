import frappe
from frappe.model.document import Document

class WLWarehouseArea(Document):
    def autoname(self):
        site = frappe.get_doc("WL Site", self.site)
        self.area_code = self.area_code.upper().strip()
        self.area_id = f"{site.site_id}-{self.area_code}"
        self.name = self.area_id