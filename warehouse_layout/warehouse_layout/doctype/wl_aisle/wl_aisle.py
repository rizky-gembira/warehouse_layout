import frappe
from frappe.model.document import Document

class WLAisle(Document):
    def autoname(self):
        floor = frappe.get_doc("WL Floor", self.floor)
        aisle_str = f"A{str(self.aisle_number).zfill(2)}"
        self.aisle_id = f"{floor.floor_id}-{aisle_str}"
        self.name = self.aisle_id