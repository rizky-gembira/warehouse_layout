import frappe
from frappe.model.document import Document

class WLRackLevel(Document):
    def autoname(self):
        shelving = frappe.get_doc("WL Shelving", self.shelving)
        level_str = f"L{str(self.level_number).zfill(2)}"
        self.level_id = f"{shelving.shelving_id}-{level_str}"
        self.name = self.level_id