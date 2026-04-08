// frappe.ui.form.on('WL Floor', {
//     refresh(frm) {
//         if (!frm.is_new()) {
//             frm.add_custom_button(__('Generate Layout'), function () {
//                 show_generate_dialog(frm);
//             }, __('Actions'));
//         }
//     }
// });

// function show_generate_dialog(frm) {
//     let d = new frappe.ui.Dialog({
//         title: __('Generate Layout for Floor: ') + frm.doc.name,
//         fields: [
//             {
//                 fieldtype: 'Section Break',
//                 label: __('Aisle Configuration')
//             },
//             {
//                 fieldname: 'aisle_count',
//                 fieldtype: 'Int',
//                 label: __('Jumlah Aisle'),
//                 reqd: 1,
//                 default: 1
//             },
//             {
//                 fieldname: 'aisle_start',
//                 fieldtype: 'Int',
//                 label: __('Mulai dari Aisle No.'),
//                 reqd: 1,
//                 default: 1
//             },
//             {
//                 fieldname: 'sides',
//                 fieldtype: 'Select',
//                 label: __('Generate Sisi'),
//                 options: 'R\nL\nR+L',
//                 reqd: 1,
//                 default: 'R+L'
//             },
//             {
//                 fieldtype: 'Section Break',
//                 label: __('Rack Configuration')
//             },
//             {
//                 fieldname: 'level_count',
//                 fieldtype: 'Int',
//                 label: __('Jumlah Level per Rack'),
//                 reqd: 1,
//                 default: 1
//             },
//             {
//                 fieldname: 'column_count',
//                 fieldtype: 'Int',
//                 label: __('Jumlah Kolom per Level'),
//                 reqd: 1,
//                 default: 1
//             },
//             {
//                 fieldtype: 'Section Break',
//                 label: __('Default Kapasitas Bin')
//             },
//             {
//                 fieldname: 'max_weight_kg',
//                 fieldtype: 'Float',
//                 label: __('Max Weight (kg)')
//             },
//             {
//                 fieldname: 'max_pallets',
//                 fieldtype: 'Int',
//                 label: __('Max Pallets')
//             },
//             {
//                 fieldname: 'width_cm',
//                 fieldtype: 'Float',
//                 label: __('Width (cm)')
//             },
//             {
//                 fieldname: 'depth_cm',
//                 fieldtype: 'Float',
//                 label: __('Depth (cm)')
//             },
//             {
//                 fieldname: 'height_cm',
//                 fieldtype: 'Float',
//                 label: __('Height (cm)')
//             },
//             {
//                 fieldname: 'bin_type',
//                 fieldtype: 'Select',
//                 label: __('Bin Type'),
//                 options: '\nStandard\nOversize\nCold',
//                 default: 'Standard'
//             },
//             {
//                 fieldname: 'max_qty',
//                 fieldtype: 'Float',
//                 label: __('Max Qty per Bin'),
//                 description: __('Kapasitas maksimum item yang muat di setiap bin')
//             },
//             {
//                 fieldtype: 'Section Break',
//                 label: __('Preview')
//             },
//             {
//                 fieldname: 'preview_html',
//                 fieldtype: 'HTML',
//                 label: __('Preview')
//             }
//         ],
//         primary_action_label: __('Generate'),
//         primary_action(values) {
//             d.hide();
//             frappe.call({
//                 method: 'warehouse_layout.warehouse_layout.doctype.wl_floor.wl_floor.generate_layout',
//                 args: {
//                     floor_id: frm.doc.name,
//                     aisle_count: values.aisle_count,
//                     aisle_start: values.aisle_start,
//                     sides: values.sides,
//                     level_count: values.level_count,
//                     column_count: values.column_count,
//                     max_weight_kg: values.max_weight_kg || 0,
//                     max_pallets: values.max_pallets || 0,
//                     width_cm: values.width_cm || 0,
//                     depth_cm: values.depth_cm || 0,
//                     height_cm: values.height_cm || 0,
//                     bin_type: values.bin_type || 'Standard',
//                     max_qty: values.max_qty || 0
//                 },
//                 freeze: true,
//                 freeze_message: __('Generating layout, please wait...'),
//                 callback(r) {
//                     if (r.message && r.message.success) {
//                         frappe.msgprint({
//                             title: __('Success'),
//                             message: __(
//                                 'Berhasil membuat {0} Aisle, {1} Rack, {2} Rack Level, dan {3} Bin.',
//                                 [
//                                     r.message.aisle_count,
//                                     r.message.rack_count,
//                                     r.message.level_count,
//                                     r.message.bin_count
//                                 ]
//                             ),
//                             indicator: 'green'
//                         });
//                     }
//                 }
//             });
//         }
//     });

//     // Live preview update
//     function update_preview() {
//         let aisle_count  = d.get_value('aisle_count') || 0;
//         let sides        = d.get_value('sides') || 'R+L';
//         let level_count  = d.get_value('level_count') || 0;
//         let column_count = d.get_value('column_count') || 0;
//         let max_qty      = d.get_value('max_qty') || 0;
//         let max_weight   = d.get_value('max_weight_kg') || 0;
//         let bin_type     = d.get_value('bin_type') || '-';

//         let side_count   = sides === 'R+L' ? 2 : 1;
//         let total_racks  = aisle_count * side_count;
//         let total_levels = total_racks * level_count;
//         let total_bins   = total_levels * column_count;

//         d.fields_dict.preview_html.$wrapper.html(`
//             <div style="background:#f4f5f6; padding:12px; border-radius:6px; font-size:13px;">
//                 <b>Ringkasan yang akan dibuat:</b><br><br>
//                 🔹 Aisle &nbsp;&nbsp;&nbsp;: <b>${aisle_count}</b><br>
//                 🔹 Rack &nbsp;&nbsp;&nbsp;&nbsp;: <b>${total_racks}</b> (${aisle_count} aisle × ${side_count} sisi)<br>
//                 🔹 Level &nbsp;&nbsp;&nbsp;: <b>${total_levels}</b> (${total_racks} rack × ${level_count} level)<br>
//                 🔹 Bin &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;: <b>${total_bins}</b> (${total_levels} level × ${column_count} kolom)<br>
//                 <hr style="margin:8px 0">
//                 <b>Default Kapasitas per Bin:</b><br>
//                 📦 Max Qty &nbsp;&nbsp;&nbsp;: <b>${max_qty || '-'}</b><br>
//                 ⚖️ Max Weight : <b>${max_weight ? max_weight + ' kg' : '-'}</b><br>
//                 🏷️ Bin Type &nbsp;: <b>${bin_type}</b><br>
//                 <hr style="margin:8px 0">
//                 <b>Total Bin: ${total_bins}</b>
//             </div>
//         `);
//     }

//     ['aisle_count', 'sides', 'level_count', 'column_count',
//      'max_qty', 'max_weight_kg', 'bin_type'].forEach(f => {
//         setTimeout(() => {
//             let field = d.fields_dict[f];
//             if (field && field.$input) {
//                 field.$input.on('change', update_preview);
//             }
//         }, 500);
//     });

//     d.show();
//     update_preview();
// }

frappe.ui.form.on('WL Floor', {
    refresh(frm) {
        if (!frm.is_new()) {
            frm.add_custom_button(__('Generate Layout'), function () {
                show_generate_dialog(frm);
            }, __('Actions'));

            frm.add_custom_button(__('Export Bin Template'), function () {
                export_bin_template(frm);
            }, __('Actions'));

            frm.add_custom_button(__('Import Item Assignment'), function () {
                show_import_dialog(frm);
            }, __('Actions'));
        }
    }
});

function export_bin_template(frm) {
    frappe.call({
        method: 'warehouse_layout.warehouse_layout.doctype.wl_floor.wl_floor.export_bin_template',
        args: { floor_id: frm.doc.name },
        freeze: true,
        freeze_message: __('Preparing template...'),
        callback(r) {
            if (r.message && r.message.file_url) {
                window.open(r.message.file_url, '_blank');
            }
        }
    });
}

function show_import_dialog(frm) {
    let d = new frappe.ui.Dialog({
        title: __('Import Item Assignment'),
        fields: [
            {
                fieldname: 'info_html',
                fieldtype: 'HTML',
                options: `
                    <div style="background:#fff8e1; padding:10px; border-radius:6px; 
                                font-size:12px; margin-bottom:10px;">
                        ⚠️ <b>Petunjuk:</b><br>
                        1. Pastikan kolom <b>Bin ID</b> tidak diubah.<br>
                        2. Isi kolom <b>Item Code</b> dengan kode item yang valid di ERPNext.<br>
                        3. Kolom <b>Qty</b> dan <b>Max Qty</b> harus berupa angka.<br>
                        4. Baris yang Item Code-nya kosong akan dilewati.
                    </div>`
            },
            {
                fieldname: 'upload_file',
                fieldtype: 'Attach',
                label: __('Upload Excel File'),
                reqd: 1
            }
        ],
        primary_action_label: __('Import'),
        primary_action(values) {
            d.hide();
            frappe.call({
                method: 'warehouse_layout.warehouse_layout.doctype.wl_floor.wl_floor.import_item_assignment',
                args: {
                    floor_id: frm.doc.name,
                    file_url: values.upload_file
                },
                freeze: true,
                freeze_message: __('Importing item assignment...'),
                callback(r) {
                    if (r.message && r.message.success) {
                        frappe.msgprint({
                            title: __('Import Selesai'),
                            message: `
                                ✅ Berhasil update: <b>${r.message.updated}</b> bin<br>
                                ⏭️ Dilewati (kosong): <b>${r.message.skipped}</b> bin<br>
                                ❌ Error: <b>${r.message.errors.length}</b> baris
                                ${r.message.errors.length > 0
                                    ? '<br><br><b>Detail error:</b><br>' +
                                      r.message.errors.join('<br>')
                                    : ''}
                            `,
                            indicator: r.message.errors.length > 0 ? 'orange' : 'green'
                        });
                    }
                }
            });
        }
    });
    d.show();
}

// ── Generate Layout dialog (tidak berubah) ──────────────────────────────────
function show_generate_dialog(frm) {
    let d = new frappe.ui.Dialog({
        title: __('Generate Layout for Floor: ') + frm.doc.name,
        fields: [
            { fieldtype: 'Section Break', label: __('Aisle Configuration') },
            { fieldname: 'aisle_count',  fieldtype: 'Int',    label: __('Jumlah Aisle'),         reqd: 1, default: 1 },
            { fieldname: 'aisle_start',  fieldtype: 'Int',    label: __('Mulai dari Aisle No.'),  reqd: 1, default: 1 },
            { fieldname: 'sides',        fieldtype: 'Select', label: __('Generate Sisi'),         reqd: 1, default: 'R+L', options: 'R\nL\nR+L' },
            { fieldtype: 'Section Break', label: __('Rack Configuration') },
            { fieldname: 'level_count',  fieldtype: 'Int',    label: __('Jumlah Level per Rack'), reqd: 1, default: 1 },
            { fieldname: 'column_count', fieldtype: 'Int',    label: __('Jumlah Kolom per Level'),reqd: 1, default: 1 },
            { fieldtype: 'Section Break', label: __('Default Kapasitas Bin') },
            { fieldname: 'max_weight_kg',fieldtype: 'Float',  label: __('Max Weight (kg)') },
            { fieldname: 'max_pallets',  fieldtype: 'Int',    label: __('Max Pallets') },
            { fieldname: 'width_cm',     fieldtype: 'Float',  label: __('Width (cm)') },
            { fieldname: 'depth_cm',     fieldtype: 'Float',  label: __('Depth (cm)') },
            { fieldname: 'height_cm',    fieldtype: 'Float',  label: __('Height (cm)') },
            { fieldname: 'shelving_count', fieldtype: 'Int', label: __('Jumlah Shelving per Side'), reqd: 1, default: 1},
            { fieldname: 'bin_type',     fieldtype: 'Select', label: __('Bin Type'), options: '\nStandard\nOversize\nCold', default: 'Standard' },
            { fieldname: 'max_qty',      fieldtype: 'Float',  label: __('Max Qty per Bin') },
            { fieldtype: 'Section Break', label: __('Preview') },
            { fieldname: 'preview_html', fieldtype: 'HTML',   label: __('Preview') }
        ],
        primary_action_label: __('Generate'),
        primary_action(values) {
            d.hide();
            frappe.call({
                method: 'warehouse_layout.warehouse_layout.doctype.wl_floor.wl_floor.generate_layout',
                args: {
                    floor_id:      frm.doc.name,
                    aisle_count:   values.aisle_count,
                    aisle_start:   values.aisle_start,
                    sides:         values.sides,
                    level_count:   values.level_count,
                    column_count:  values.column_count,
                    max_weight_kg: values.max_weight_kg || 0,
                    max_pallets:   values.max_pallets   || 0,
                    width_cm:      values.width_cm      || 0,
                    depth_cm:      values.depth_cm      || 0,
                    height_cm:     values.height_cm     || 0,
                    shelving_count: values.shelving_count,
                    bin_type:      values.bin_type      || 'Standard',
                    max_qty:       values.max_qty       || 0
                },
                freeze: true,
                freeze_message: __('Generating layout, please wait...'),
                callback(r) {
                    if (r.message && r.message.success) {
                        frappe.msgprint({
                            title: __('Success'),
                            message: __(
                                'Berhasil membuat {0} Aisle, {1} Rack, {2} Rack Level, dan {3} Bin.',
                                [r.message.aisle_count, r.message.rack_count,
                                 r.message.level_count, r.message.bin_count]
                            ),
                            indicator: 'green'
                        });
                    }
                }
            });
        }
    });

    function update_preview() {
        let aisle_count  = d.get_value('aisle_count')  || 0;
        let sides        = d.get_value('sides')         || 'R+L';
        let level_count  = d.get_value('level_count')   || 0;
        let column_count = d.get_value('column_count')  || 0;
        let max_qty      = d.get_value('max_qty')       || 0;
        let max_weight   = d.get_value('max_weight_kg') || 0;
        let bin_type     = d.get_value('bin_type')      || '-';

        let side_count   = sides === 'R+L' ? 2 : 1;
        let total_racks  = aisle_count * side_count;
        let total_levels = total_racks * level_count;
        let total_bins   = total_levels * column_count;

        d.fields_dict.preview_html.$wrapper.html(`
            <div style="background:#f4f5f6; padding:12px; border-radius:6px; font-size:13px;">
                <b>Ringkasan yang akan dibuat:</b><br><br>
                🔹 Aisle &nbsp;&nbsp;&nbsp;: <b>${aisle_count}</b><br>
                🔹 Rack &nbsp;&nbsp;&nbsp;&nbsp;: <b>${total_racks}</b> (${aisle_count} aisle × ${side_count} sisi)<br>
                🔹 Level &nbsp;&nbsp;&nbsp;: <b>${total_levels}</b> (${total_racks} rack × ${level_count} level)<br>
                🔹 Bin &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;: <b>${total_bins}</b> (${total_levels} level × ${column_count} kolom)<br>
                <hr style="margin:8px 0">
                <b>Default Kapasitas per Bin:</b><br>
                📦 Max Qty &nbsp;&nbsp;&nbsp;: <b>${max_qty || '-'}</b><br>
                ⚖️ Max Weight : <b>${max_weight ? max_weight + ' kg' : '-'}</b><br>
                🏷️ Bin Type &nbsp;: <b>${bin_type}</b><br>
                <hr style="margin:8px 0">
                <b>Total Bin: ${total_bins}</b>
            </div>
        `);
    }

    ['aisle_count', 'sides', 'level_count', 'column_count',
     'max_qty', 'max_weight_kg', 'bin_type'].forEach(f => {
        setTimeout(() => {
            let field = d.fields_dict[f];
            if (field && field.$input) field.$input.on('change', update_preview);
        }, 500);
    });

    d.show();
    update_preview();
}