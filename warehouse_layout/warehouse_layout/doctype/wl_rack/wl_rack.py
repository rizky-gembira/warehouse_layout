import frappe
from frappe.model.document import Document

class WLRack(Document):
    def autoname(self):
        aisle = frappe.get_doc("WL Aisle", self.aisle)
        self.rack_id = f"{aisle.aisle_id}-{self.side}"
        self.name = self.rack_id