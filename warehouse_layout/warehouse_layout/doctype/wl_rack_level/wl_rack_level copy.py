import frappe
from frappe.model.document import Document

class WLRackLevel(Document):
    def autoname(self):
        rack = frappe.get_doc("WL Rack", self.rack)
        level_str = f"L{str(self.level_number).zfill(2)}"
        self.level_id = f"{rack.rack_id}-{level_str}"
        self.name = self.level_id