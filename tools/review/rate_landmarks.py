#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Landmark difficulty by how widely known the place is (easy = nearly everyone, medium = travellers / enthusiasts,
hard = few people). Ratings are editorial (Claude), informed by Wikipedia language-edition counts; Thai sites are
rated by how well known they are to Thai players, world sites by global fame.

  python tools/review/rate_landmarks.py
-> data/expansion/landmark_difficulty.json  {code: 'easy'|'medium'|'hard'}   (master landmarks + candidates)
   place_candidates.json gets  difficulty  + a '<level>-diff' tag
   Duplicates of master landmarks (same place, different spelling) are moved to place_rejected.json.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
EXP = os.path.join(ROOT, "data", "expansion")

E, M, H = "easy", "medium", "hard"

# candidate (new) landmarks, by name_en
CAND = {
    # Thai
    "Ko Samui": E, "Democracy Monument": E, "Victory Monument": E,
    "Burma Railway": M, "Khao Sok": M, "Wat Phra Sri Sanphet": M, "Wat Suthat": M, "Wat Phra Sing": M,
    "Ananta Samakhom Throne Hall": M, "Wat Yai Chai Mongkhon": M, "Ancient Siam": M, "Erawan Museum": M,
    "Prang Sam Yot": M, "Wat Traimit": M, "Wat Phumin": M, "Wat Rong Suea Ten": M, "Wat Sothonwararam": M,
    "Doi Chiang Dao": H, "Wat Suan Dok": H, "Namtok Phlio National Park": H, "Wat Phra That Lampang Luang": H,
    "Hellfire Pass": H, "Wat Phra Boromathat Chaiya Rat Worawihan": H, "Phae Mueang Phi": H, "Wat Phra Samut Chedi": H,
    # World
    "Kaaba": E, "Palace of Westminster": E, "Pantheon": E, "CN Tower": E, "United States Capitol": E,
    "Washington Monument": E, "Lincoln Memorial": E, "Space Needle": E, "Tiananmen": E,
    "Mont Blanc": M, "Cologne Cathedral": M, "Windsor Castle": M, "Kiyomizu-dera": M, "Winter Palace": M,
    "Dolomites": M, "Tokyo Skytree": M, "Hoover Dam": M, "Florence Cathedral": M, "Teotihuacan": M,
    "Rijksmuseum": M, "Canterbury Cathedral": M, "St Mark's Basilica": M, "Palais Garnier": M, "Hawa Mahal": M,
    "The Shard": M, "Edinburgh Castle": M, "Château de Chambord": M, "Atomium": M, "Oriental Pearl Tower": M,
    "Casa Batlló": M, "Osaka Castle": M, "Tōdai-ji Temple": M, "Kōtoku-in Temple": M, "Chocolate Hills": M,
    "Basilica Cistern": M, "Heidelberg Castle": M, "Gardens by the Bay": M, "Palm Jumeirah": M,
    "Matsumoto Castle": M, "Meiji Jingū": M, "Ho Chi Minh Mausoleum": M, "Sensō-ji Temple": M,
    "Notre-Dame de Chartres": H, "Berlin Cathedral": H, "Changdeokgung": H, "Hohenzollern Castle": H,
    "Historic Villages of Shirakawa-gō and Gokayama": H, "Pha That Luang": H, "Diamond Tower": H,
}

# new candidates that are the SAME place as a master landmark (spelled differently) -> drop
DUP_OF_MASTER = {
    "Wat Rong Khun": "TLM_012", "Pang Ung": "TLM_017", "Sukhothai Historical Park": "TLM_021", "Ko Kut": "TLM_050",
    "Chiao Lan Lake": "TLM_058", "Ko Lipe": "TLM_063", "Wat Saket": "TLM_005", "Sao Chingcha": "TLM_004",
    "Khao Chi Chan": "TLM_046", "Parthenon": "WLM_023", "Sultan Ahmed Mosque": "WLM_026", "St. Basil's Cathedral": "WLM_024",
    "Uluru": "WLM_084", "The Great Sphinx": "WLM_077", "Petronas Towers": "WLM_045", "Merlion": "WLM_044",
    "Kinkaku-ji Temple": "WLM_034",
}

# master Thai by number (TLM_NNN)
MASTER_TH = {
    1: E, 2: E, 3: E, 4: M, 5: M, 6: M, 7: E, 8: M, 9: H, 10: H, 11: M, 12: E, 13: M, 14: H, 15: M, 16: M, 17: M,
    18: M, 19: H, 20: M, 21: E, 22: H, 23: M, 24: M, 25: H, 26: M, 27: M, 28: M, 29: M, 30: H, 31: M, 32: H, 33: H,
    34: H, 35: M, 36: M, 37: M, 38: M, 39: E, 40: E, 41: M, 42: E, 43: M, 44: M, 45: M, 46: H, 47: M, 48: H, 49: M,
    50: H, 51: M, 52: M, 53: E, 54: M, 55: M, 56: E, 57: M, 58: M, 59: M, 60: M, 61: M, 62: M, 63: M, 64: H, 65: H,
}

# master world by name_en
MASTER_WORLD = {
    "Eiffel Tower": E, "Louvre Museum": E, "Notre-Dame de Paris": E, "Arc de Triomphe": E, "Palace of Versailles": M,
    "Mont Saint-Michel": M, "Colosseum": E, "Leaning Tower of Pisa": E, "Trevi Fountain": E,
    "Milan Cathedral (Duomo di Milano)": M, "Grand Canal Venice": M, "St. Peter's Basilica": M, "Big Ben": E,
    "London Eye": E, "Tower Bridge": E, "Stonehenge": E, "Buckingham Palace": E, "Sagrada Familia": E, "Alhambra": M,
    "Neuschwanstein Castle": E, "Brandenburg Gate": E, "Matterhorn": E, "Parthenon (Acropolis)": E,
    "Saint Basil's Cathedral": E, "Hagia Sophia": E, "Blue Mosque": M, "Cappadocia Hot Air Balloons": M,
    "Charles Bridge": M, "Schönbrunn Palace": H, "Taj Mahal": E, "Golden Temple (Harmandir Sahib)": M, "Mount Fuji": E,
    "Tokyo Tower": E, "Kinkaku-ji (Golden Pavilion)": M, "Itsukushima Floating Torii Gate": M, "Himeji Castle": M,
    "Shibuya Crossing": E, "Great Wall of China": E, "Forbidden City": E, "Terracotta Army": M,
    "Gyeongbokgung Palace": M, "Angkor Wat": E, "Marina Bay Sands": E, "Merlion Park": E, "Petronas Twin Towers": E,
    "Taipei 101": M, "Burj Khalifa": E, "Burj Al Arab": M, "Sheikh Zayed Grand Mosque": M, "Petra": E,
    "Dead Sea": M, "Mount Everest": E, "Borobudur": M, "Ha Long Bay": M, "Shwedagon Pagoda": M, "Statue of Liberty": E,
    "Golden Gate Bridge": E, "Empire State Building": E, "Times Square": E, "Central Park": M, "Grand Canyon": E,
    "Hollywood Sign": E, "Niagara Falls": E, "Mount Rushmore": E, "The White House": E, "Brooklyn Bridge": M,
    "Grand Prismatic Spring (Yellowstone)": H, "Chichen Itza": E, "Machu Picchu": E, "Christ the Redeemer": E,
    "Iguazu Falls": M, "Salar de Uyuni": M, "Rainbow Mountain (Vinicunca)": H, "Moai of Easter Island": E,
    "Panama Canal": M, "Great Pyramid of Giza": E, "Great Sphinx of Giza": E, "Karnak Temple": H,
    "Sahara Desert Dunes": M, "Table Mountain": M, "Victoria Falls": M, "Mount Kilimanjaro": M, "Sydney Opera House": E,
    "Uluru (Ayers Rock)": E, "Great Barrier Reef": E,
}


def main():
    cp = os.path.join(EXP, "place_candidates.json")
    rows = json.load(open(cp, encoding="utf-8"))
    rp = os.path.join(EXP, "place_rejected.json")
    rejected = json.load(open(rp, encoding="utf-8")) if os.path.exists(rp) else []
    master = json.load(open(os.path.join(ROOT, "data", "Geography_MasterData.json"), encoding="utf-8"))
    out, keep, missing = {}, [], []
    for r in rows:
        if r["name_en"] in DUP_OF_MASTER:
            rejected.append({**r, "review_note": f"duplicate of master {DUP_OF_MASTER[r['name_en']]}"})
            continue
        lv = CAND.get(r["name_en"])
        if not lv:
            missing.append(r["name_en"]); continue
        r["difficulty"] = lv
        r["tags"] = [t for t in r.get("tags", []) if not t.endswith("-diff")] + [("medium" if lv == M else lv) + "-diff"]
        out[r["code"]] = lv
        keep.append(r)
    for m in master:
        if m["type"] == "thai_landmark":
            n = int(m["code"].split("_")[1]); lv = MASTER_TH.get(n)
        elif m["type"] == "world_landmark":
            lv = MASTER_WORLD.get(m["name_en"])
        else:
            continue
        if not lv:
            missing.append(m["name_en"]); continue
        out[m["code"]] = lv
    json.dump(keep, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(rejected, open(rp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(out, open(os.path.join(EXP, "landmark_difficulty.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    from collections import Counter
    print("candidates kept", len(keep), "dups removed", len(DUP_OF_MASTER), "| missing rating:", missing)
    for label, sel in (("candidates", [c for c in out if c in {r['code'] for r in keep}]), ("master", [c for c in out if c not in {r['code'] for r in keep}])):
        print(label, dict(Counter(out[c] for c in sel)))


if __name__ == "__main__":
    main()
