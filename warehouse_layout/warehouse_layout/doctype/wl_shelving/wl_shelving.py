import frappe
from frappe.model.document import Document

class WLShelving(Document):
    def autoname(self):
        rack = frappe.get_doc("WL Rack", self.rack)
        s_str = f"S{str(self.shelving_number).zfill(2)}"
        self.shelving_id = f"{rack.rack_id}-{s_str}"
        self.name = self.shelving_id