frappe.pages['warehouse-layout-map'].on_page_load = function(wrapper) {
    var page = frappe.ui.make_app_page({
        parent: wrapper,
        title: 'Warehouse Layout Map',
        single_column: true
    });

    // 🔥 Tombol Sync Display
    page.add_action_item(__('Sync Display Stock'), function () {
        show_sync_dialog(page);
    });

    frappe.require([
        // '/assets/warehouse_layout/css/warehouse_layout_map.css'
        '/assets/warehouse_layout/css/warehouse_layout_map.css'
    ], function() {
        $(wrapper).find('.layout-main-section').html(
            frappe.render_template('warehouse_layout_map', {})
        );
        init_page();
    });
};

function init_page() {
    load_sites();

    $('#wl-site-sel').on('change', function() {
        let site = $(this).val();
        reset_select('#wl-floor-sel', '-- Pilih Floor --', true);
        reset_select('#wl-aisle-sel', 'Semua Aisle', true);
        $('#wl-map-container').empty();
        hide_stats();
        if (site) load_floors(site);
    });

    $('#wl-floor-sel').on('change', function() {
        let floor = $(this).val();
        reset_select('#wl-aisle-sel', 'Semua Aisle', false);
        $('#wl-map-container').empty();
        hide_stats();
        if (floor) load_aisles(floor);
    });

    $('#wl-load-btn').on('click', function() {
        let floor = $('#wl-floor-sel').val();
        if (!floor) {
            frappe.msgprint(__('Pilih Floor terlebih dahulu.'));
            return;
        }
        load_map(floor);
    });
}

function reset_select(selector, placeholder, disabled) {
    $(selector).html(`<option value="">${placeholder}</option>`).prop('disabled', disabled);
}

function hide_stats() {
    $('#wl-stats, #wl-legend').hide();
    $('#wl-empty-state').show();
}

function load_sites() {
    frappe.call({
        method: 'frappe.client.get_list',
        args: { doctype: 'WL Site', fields: ['name', 'site_name'], limit_page_length: 100 },
        callback(r) {
            if (r.message) {
                r.message.forEach(s => {
                    $('#wl-site-sel').append(`<option value="${s.name}">${s.name} — ${s.site_name}</option>`);
                });
            }
        }
    });
}

function load_floors(site) {
    frappe.call({
        method: 'warehouse_layout.warehouse_layout.page.warehouse_layout_map.warehouse_layout_map.get_floors_by_site',
        args: { site: site },
        callback(r) {
            if (r.message) {
                $('#wl-floor-sel').prop('disabled', false);
                r.message.forEach(f => {
                    $('#wl-floor-sel').append(`<option value="${f.name}">${f.name}</option>`);
                });
            }
        }
    });
}

function load_aisles(floor) {
    frappe.call({
        method: 'frappe.client.get_list',
        args: {
            doctype: 'WL Aisle',
            filters: { floor: floor },
            fields: ['name', 'aisle_number'],
            order_by: 'aisle_number asc',
            limit_page_length: 100
        },
        callback(r) {
            if (r.message) {
                $('#wl-aisle-sel').prop('disabled', false);
                r.message.forEach(a => {
                    $('#wl-aisle-sel').append(`<option value="${a.name}">${a.name}</option>`);
                });
            }
        }
    });
}

function load_map(floor) {
    let aisle_filter = $('#wl-aisle-sel').val();
    let status_filter = $('#wl-status-sel').val();

    frappe.call({
        method: 'warehouse_layout.warehouse_layout.page.warehouse_layout_map.warehouse_layout_map.get_bin_map_data',
        args: {
            floor_id: floor,
            aisle_id: aisle_filter || '',
            status_filter: status_filter || ''
        },
        freeze: true,
        freeze_message: __('Loading layout...'),
        callback(r) {
            if (r.message) {
                render_map(r.message);
            }
        }
    });
}

function get_bin_class(fill_rate, has_item) {
    if (!has_item) return 'wl-empty';
    if (fill_rate >= 100) return 'wl-full';
    if (fill_rate >= 80)  return 'wl-high';
    if (fill_rate >= 50)  return 'wl-mid';
    return 'wl-low';
}

function get_bar_color(fill_rate) {
    if (fill_rate >= 100) return '#E24B4A';
    if (fill_rate >= 80)  return '#F09595';
    if (fill_rate >= 50)  return '#EF9F27';
    return '#639922';
}

function render_map(data) {
    let container = $('#wl-map-container');
    container.empty();
    $('#wl-empty-state').hide();

    // ── STATS ─────────────────────────────
    let total = 0, filled = 0, fill_sum = 0;
    data.aisles.forEach(aisle => {
        aisle.sides.forEach(side => {
            side.shelvings.forEach(sh => {
                sh.levels.forEach(level => {
                    level.bins.forEach(bin => {
                        total++;
                        if (bin.item_code) {
                            filled++;
                            fill_sum += (bin.fill_rate || 0);
                        }
                    });
                });
            });
        });
    });

    let avg_fill = filled > 0 ? (fill_sum / filled).toFixed(1) : 0;
    $('#stat-total').text(total);
    $('#stat-filled').text(filled);
    $('#stat-empty').text(total - filled);
    $('#stat-fill-rate').text(avg_fill + '%');
    $('#wl-stats, #wl-legend').show();

    // ── GRID WRAPPER ──────────────────────
    let wrap = $('<div class="wl-aisle-grid"></div>');

    data.aisles.forEach(aisle => {

        let aisle_col = $(`
            <div class="wl-aisle-col">
                <div class="wl-aisle-title">${aisle.aisle_id}</div>

                <div class="wl-aisle-head">
                    <div>Side L</div>
                    <div>Side R</div>
                </div>

                <div class="wl-aisle-body" id="body-${aisle.aisle_id}"></div>
            </div>
        `);

        wrap.append(aisle_col);

        let body = aisle_col.find(`#body-${aisle.aisle_id}`);

        let left  = aisle.sides.find(s => s.side === 'L') || { shelvings: [] };
        let right = aisle.sides.find(s => s.side === 'R') || { shelvings: [] };

        let max_shelf = Math.max(left.shelvings.length, right.shelvings.length);

        for (let i = 0; i < max_shelf; i++) {

            let l_sh = left.shelvings[i];
            let r_sh = right.shelvings[i];

            let row = $('<div class="wl-shelf-line"></div>');

            // LEFT
            row.append(render_shelf_cell(l_sh));

            // RIGHT
            row.append(render_shelf_cell(r_sh));

            body.append(row);
        }
    });

    container.append(wrap);
}

function render_shelf_cell(sh) {
    if (!sh) {
        return $('<div class="wl-shelf-cell empty"></div>');
    }

    let cell = $(`
        <div class="wl-shelf-cell">
            <div class="wl-shelf-label">${sh.shelving_id.split('-').pop()}</div>
            <div class="wl-shelf-levels" id="lvl-${sh.shelving_id}"></div>
        </div>
    `);

    let lvl_wrap = cell.find(`#lvl-${sh.shelving_id}`);

    sh.levels.forEach(level => {

        let lvl_row = $(`
            <div class="wl-level-row">
                <span class="wl-level-label">${level.level_id.split('-').pop()}</span>
                <div class="wl-bins-row" id="bins-${level.level_id}"></div>
            </div>
        `);

        lvl_wrap.append(lvl_row);

        let bins_el = lvl_row.find(`#bins-${level.level_id}`);

        level.bins.forEach(bin => {
            let cls = get_bin_class(bin.fill_rate, !!bin.item_code);
            let col_n = bin.bin_id.split('-').pop().replace('C', '');

            let bin_el = $(`<div class="wl-bin ${cls}">${col_n}</div>`);

            // tooltip
            bin_el.on('mousemove', function(e) {
                let fill = bin.fill_rate || 0;
                $('#wl-tt-binid').text(bin.bin_id);
                $('#wl-tt-item').text(bin.item_name || bin.item_code || '-');
                $('#wl-tt-qty').text(bin.item_code ? `${bin.qty || 0} / ${bin.max_qty || 0}` : '-');
                $('#wl-tt-fill').text(bin.item_code ? fill.toFixed(1) + '%' : '-');
                $('#wl-tt-wh').text(bin.erpnext_warehouse || '-');
                $('#wl-tt-bar').css({ width: fill + '%', background: get_bar_color(fill) });
                $('#wl-tooltip').css({
                    display: 'block',
                    left: (e.clientX + 14) + 'px',
                    top: (e.clientY - 10) + 'px'
                });
            });

            bin_el.on('mouseleave', function() {
                $('#wl-tooltip').hide();
            });

            bin_el.on('click', function() {
                frappe.set_route('Form', 'WL Bin', bin.bin_id);
            });

            bins_el.append(bin_el);
        });
    });

    return cell;
}


// function show_sync_dialog(page) {
//     let d = new frappe.ui.Dialog({
//         title: __('Sync Display Stock'),
//         fields: [
//             {
//                 fieldname: 'floor',
//                 fieldtype: 'Link',
//                 label: __('Floor'),
//                 options: 'WL Floor',
//                 reqd: 1
//             },
//             {
//                 fieldname: 'posting_date',
//                 fieldtype: 'Date',
//                 label: __('Tanggal'),
//                 default: frappe.datetime.get_today(),
//                 reqd: 1
//             }
//         ],
//         primary_action_label: __('Sync'),
//         primary_action(values) {
//             d.hide();

//             frappe.call({
//                 method: 'warehouse_layout.api.stock_sync.sync_display_stock',
//                 args: {
//                     floor_id: values.floor,
//                     posting_date: values.posting_date   // 🔥 kita upgrade backend nanti
//                 },
//                 freeze: true,
//                 freeze_message: __('Syncing display stock...'),

//                 callback(r) {
//                     if (r.message && r.message.success) {
//                         frappe.msgprint({
//                             title: __('Sync Complete'),
//                             message: `
//                                 Bin Updated: <b>${r.message.updated_bins}</b><br>
//                                 Items Processed: <b>${r.message.items_processed}</b>
//                             `,
//                             indicator: 'green'
//                         });
//                     }
//                 }
//             });
//         }
//     });

//     d.show();
// }

function show_sync_dialog(page) {
    let d = new frappe.ui.Dialog({
        title: __('Sync Display Stock'),
        fields: [
            {
                fieldname: 'floor',
                fieldtype: 'Link',
                label: __('Floor'),
                options: 'WL Floor',
                reqd: 1
            },
            {
                fieldname: 'posting_date',
                fieldtype: 'Date',
                label: __('Tanggal'),
                default: frappe.datetime.get_today(),
                reqd: 1
            }
        ],
        primary_action_label: __('Sync'),
        primary_action(values) {
            d.hide();

            frappe.call({
                method: 'warehouse_layout.api.stock_sync.sync_display_stock',
                args: {
                    floor_id: values.floor,
                    posting_date: values.posting_date   // 🔥 kita upgrade backend nanti
                },
                freeze: true,
                freeze_message: __('Syncing display stock...'),

                callback(r) {
                    if (r.message.updated_bin_list.length) {
                        let list_html = r.message.updated_bin_list.map(b => {
                            let status_color = {
                                "EMPTY": "red",
                                "LOW": "orange",
                                "MEDIUM": "#EF9F27",
                                "HIGH": "#3B6D11",
                                "FULL": "#1F4E79"
                            };

                            return `
                                <div style="margin-bottom:4px;">
                                    • <b>${b.bin_id}</b> 
                                    (${b.old_qty} → ${b.new_qty})
                                    <span style="
                                        color:white;
                                        background:${status_color[b.status]};
                                        padding:2px 6px;
                                        border-radius:4px;
                                        font-size:10px;
                                        margin-left:6px;
                                    ">
                                        ${b.status}
                                    </span>
                                </div>
                            `;
                        }).join('');

                        frappe.msgprint({
                            title: __('Sync Complete'),
                            message: `
                                Bin Updated: <b>${r.message.updated_bins}</b><br>
                                Items Processed: <b>${r.message.items_processed}</b><br><br>

                                <b>Perubahan Bin:</b><br>
                                <div style="max-height:250px; overflow:auto;">
                                    ${list_html}
                                </div>
                            `,
                            indicator: 'green'
                        });
                    }
                }
            });
        }
    });

    d.show();
}