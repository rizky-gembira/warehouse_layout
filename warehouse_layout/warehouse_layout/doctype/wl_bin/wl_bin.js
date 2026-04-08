frappe.ui.form.on('WL Bin', {
    item_code(frm) {
        if (frm.doc.item_code) {
            frappe.db.get_value('Item', frm.doc.item_code, 
                ['item_name', 'stock_uom'], (r) => {
                if (r) {
                    frm.set_value('item_name', r.item_name);
                    frm.set_value('uom', r.stock_uom);
                }
            });
        } else {
            frm.set_value('item_name', '');
            frm.set_value('uom', '');
        }
    },

    qty(frm) {
        update_fill_rate(frm);
    },

    max_qty(frm) {
        update_fill_rate(frm);
    }
});

function update_fill_rate(frm) {
    let qty = frm.doc.qty || 0;
    let max_qty = frm.doc.max_qty || 0;

    if (max_qty > 0) {
        let fill = (qty / max_qty * 100).toFixed(2);
        frm.set_value('fill_rate', fill);

        // Warning jika overload
        if (qty > max_qty) {
            frappe.msgprint({
                title: __('Peringatan'),
                message: __('Qty melebihi kapasitas maksimum bin ini!'),
                indicator: 'red'
            });
        }
    }
}