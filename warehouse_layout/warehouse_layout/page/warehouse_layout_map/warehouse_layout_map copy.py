import frappe


@frappe.whitelist()
def get_floors_by_site(site):
    return frappe.db.sql("""
        SELECT f.name
        FROM `tabWL Floor` f
        JOIN `tabWL Warehouse Area` wa ON wa.name = f.warehouse_area
        WHERE wa.site = %s
        ORDER BY f.name
    """, site, as_dict=True)


@frappe.whitelist()
def get_bin_map_data(floor_id, aisle_id='', status_filter=''):
    # Ambil semua bin untuk floor ini
    filters = "f.name = %(floor_id)s"
    params  = {"floor_id": floor_id}

    if aisle_id:
        filters += " AND a.name = %(aisle_id)s"
        params["aisle_id"] = aisle_id

    bins = frappe.db.sql(f"""
        SELECT
            b.name          AS bin_id,
            b.item_code,
            b.item_name,
            b.qty,
            b.max_qty,
            b.fill_rate,
            b.bin_type,
            b.is_active,
            rl.name         AS level_id,
            rl.level_number,
            r.side,
            a.name          AS aisle_id,
            a.aisle_number,
            s.erpnext_warehouse
        FROM `tabWL Bin` b
        JOIN `tabWL Rack Level` rl ON rl.name = b.rack_level
        JOIN `tabWL Rack`       r  ON r.name  = rl.rack
        JOIN `tabWL Aisle`      a  ON a.name  = r.aisle
        JOIN `tabWL Floor`      f  ON f.name  = a.floor
        JOIN `tabWL Warehouse Area` wa ON wa.name = f.warehouse_area
        JOIN `tabWL Site`       s  ON s.name  = wa.site
        WHERE {filters}
        ORDER BY a.aisle_number, r.side, rl.level_number, b.column_number
    """, params, as_dict=True)

    # Apply status filter
    if status_filter:
        def match_status(b):
            if status_filter == 'empty': return not b.item_code
            if status_filter == 'low':   return b.item_code and (b.fill_rate or 0) < 50
            if status_filter == 'mid':   return b.item_code and 50 <= (b.fill_rate or 0) < 80
            if status_filter == 'high':  return b.item_code and 80 <= (b.fill_rate or 0) < 100
            if status_filter == 'full':  return b.item_code and (b.fill_rate or 0) >= 100
            return True
        bins = [b for b in bins if match_status(b)]

    # Susun struktur hierarki: aisle → side → level → bins
    aisles_map = {}
    for b in bins:
        a_key = b.aisle_id
        if a_key not in aisles_map:
            aisles_map[a_key] = {
                "aisle_id":     b.aisle_id,
                "aisle_number": b.aisle_number,
                "sides":        {}
            }

        s_key = b.side
        if s_key not in aisles_map[a_key]["sides"]:
            aisles_map[a_key]["sides"][s_key] = {"side": s_key, "levels": {}}

        l_key = b.level_id
        if l_key not in aisles_map[a_key]["sides"][s_key]["levels"]:
            aisles_map[a_key]["sides"][s_key]["levels"][l_key] = {
                "level_id":     b.level_id,
                "level_number": b.level_number,
                "bins":         []
            }

        aisles_map[a_key]["sides"][s_key]["levels"][l_key]["bins"].append(b)

    # Convert ke list terurut
    result = []
    for a in sorted(aisles_map.values(), key=lambda x: x["aisle_number"]):
        sides_list = []
        for s_key in sorted(a["sides"].keys()):
            s = a["sides"][s_key]
            levels_list = []
            for l in sorted(s["levels"].values(), key=lambda x: x["level_number"]):
                levels_list.append(l)
            sides_list.append({"side": s_key, "levels": levels_list})
        result.append({
            "aisle_id":     a["aisle_id"],
            "aisle_number": a["aisle_number"],
            "sides":        sides_list
        })

    return {"aisles": result}