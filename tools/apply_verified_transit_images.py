#!/usr/bin/env python3
"""
Apply verified 100% working image URLs to Transit_MasterData.json and Transit_MasterData.xlsx.
Also add primary_landmark_image column to Sheet 1 (All_Transit_Stations).
"""
import json
import pandas as pd
import openpyxl

def main():
    with open("scratch/verified_transit_images.json", "r", encoding="utf-8") as f:
        img_map = json.load(f)

    with open("Transit_MasterData.json", "r", encoding="utf-8") as f:
        stations = json.load(f)

    updated_landmarks_count = 0
    all_stations_rows = []
    landmarks_flat = []

    for s in stations:
        nearby = s.get("nearby_landmarks", [])
        primary_image = "-"
        for lm in nearby:
            name = lm["landmark_name"]
            if name in img_map:
                lm["image_url"] = img_map[name]
                updated_landmarks_count += 1
            elif name.split("(")[0].strip() in img_map:
                lm["image_url"] = img_map[name.split("(")[0].strip()]
                updated_landmarks_count += 1

            if primary_image == "-" and lm.get("image_url"):
                primary_image = lm["image_url"]

            landmarks_flat.append({
                "landmark_name": lm["landmark_name"],
                "landmark_type": lm.get("landmark_type", "lifestyle"),
                "image_url": lm["image_url"],
                "distance_m": lm.get("distance_m", 200),
                "description": lm.get("description", ""),
                "clue_hint": lm.get("clue_hint", ""),
                "closest_station_th": s["station_name_th"],
                "closest_station_en": s["station_name_en"],
                "line_name": s["line_name"],
                "line_color": s["line_color"],
                "line_color_hex": s["line_color_hex"],
                "station_id": s["station_id"]
            })

        all_stations_rows.append({
            "station_id": s["station_id"],
            "station_name_th": s["station_name_th"],
            "station_name_en": s["station_name_en"],
            "line_name": s["line_name"],
            "line_color": s["line_color"],
            "line_color_hex": s["line_color_hex"],
            "sequence_order": s["sequence_order"],
            "prev_station": s["prev_station"] or "-",
            "next_station": s["next_station"] or "-",
            "interchanges": ", ".join(s["interchanges"]) if s["interchanges"] else "-",
            "latitude": s["latitude"],
            "longitude": s["longitude"],
            "landmark_count": s["landmark_count"],
            "landmarks_summary": "; ".join([lm["landmark_name"] for lm in nearby]) if nearby else "-",
            "primary_landmark_image": primary_image,
            "tags": ", ".join(s["tags"])
        })

    # Save Transit_MasterData.json
    with open("Transit_MasterData.json", "w", encoding="utf-8") as f:
        json.dump(stations, f, ensure_ascii=False, indent=2)

    # Read existing Interchange sheet from Transit_MasterData.xlsx
    wb_old = openpyxl.load_workbook("Transit_MasterData.xlsx", data_only=True)
    ws_int = wb_old["Interchange_Network"]
    int_headers = [c.value for c in ws_int[1]]
    int_rows = []
    for row in ws_int.iter_rows(min_row=2, values_only=True):
        int_rows.append(dict(zip(int_headers, row)))

    # Save Transit_MasterData.xlsx
    with pd.ExcelWriter("Transit_MasterData.xlsx", engine="openpyxl") as writer:
        pd.DataFrame(all_stations_rows).to_excel(writer, sheet_name="All_Transit_Stations", index=False)
        pd.DataFrame(landmarks_flat).to_excel(writer, sheet_name="Landmarks_to_Stations", index=False)
        pd.DataFrame(int_rows).to_excel(writer, sheet_name="Interchange_Network", index=False)

    print(f"Successfully updated Transit_MasterData with {updated_landmarks_count} verified images!")
    print(f"Total stations: {len(all_stations_rows)}")
    print(f"Total landmark quiz rows: {len(landmarks_flat)}")

if __name__ == "__main__":
    main()
