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
            rl.name         AS level_id,
            rl.level_number,
            sh.name         AS shelving_id,
            sh.shelving_number,
            r.side,
            a.name          AS aisle_id,
            a.aisle_number,
            s.erpnext_warehouse
        FROM `tabWL Bin` b
        JOIN `tabWL Rack Level` rl ON rl.name = b.rack_level
        JOIN `tabWL Shelving` sh ON sh.name = rl.shelving
        JOIN `tabWL Rack` r ON r.name = sh.rack
        JOIN `tabWL Aisle` a ON a.name = r.aisle
        JOIN `tabWL Floor` f ON f.name = a.floor
        JOIN `tabWL Warehouse Area` wa ON wa.name = f.warehouse_area
        JOIN `tabWL Site` s ON s.name = wa.site
        WHERE {filters}
        ORDER BY a.aisle_number, r.side, sh.shelving_number, rl.level_number, b.column_number
    """, params, as_dict=True)

    # FILTER STATUS (tetap)
    if status_filter:
        def match_status(b):
            if status_filter == 'empty': return not b.item_code
            if status_filter == 'low':   return b.item_code and (b.fill_rate or 0) < 50
            if status_filter == 'mid':   return b.item_code and 50 <= (b.fill_rate or 0) < 80
            if status_filter == 'high':  return b.item_code and 80 <= (b.fill_rate or 0) < 100
            if status_filter == 'full':  return b.item_code and (b.fill_rate or 0) >= 100
            return True
        bins = [b for b in bins if match_status(b)]

    # 🔥 HIERARCHY BARU
    aisles_map = {}

    for b in bins:
        a = aisles_map.setdefault(b.aisle_id, {
            "aisle_id": b.aisle_id,
            "aisle_number": b.aisle_number,
            "sides": {}
        })

        s = a["sides"].setdefault(b.side, {
            "side": b.side,
            "shelvings": {}
        })

        sh = s["shelvings"].setdefault(b.shelving_id, {
            "shelving_id": b.shelving_id,
            "shelving_number": b.shelving_number,
            "levels": {}
        })

        l = sh["levels"].setdefault(b.level_id, {
            "level_id": b.level_id,
            "level_number": b.level_number,
            "bins": []
        })

        l["bins"].append(b)

    # CONVERT → LIST
    result = []
    for a in sorted(aisles_map.values(), key=lambda x: x["aisle_number"]):
        sides_list = []
        for side_key in sorted(a["sides"].keys()):
            side = a["sides"][side_key]

            shelvings_list = []
            for sh in sorted(side["shelvings"].values(), key=lambda x: x["shelving_number"]):

                levels_list = []
                for l in sorted(sh["levels"].values(), key=lambda x: x["level_number"]):
                    levels_list.append(l)

                shelvings_list.append({
                    "shelving_id": sh["shelving_id"],
                    "shelving_number": sh["shelving_number"],
                    "levels": levels_list
                })

            sides_list.append({
                "side": side_key,
                "shelvings": shelvings_list
            })

        result.append({
            "aisle_id": a["aisle_id"],
            "aisle_number": a["aisle_number"],
            "sides": sides_list
        })

    return {"aisles": result}