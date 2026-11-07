import urllib.request
import urllib.parse
import hashlib
import json
import time

headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'}

file_mapping = {
    # Anime
    "pic_anime_001": "Harbour_City,_Ocean_Terminal_Forecourt_(Hong_Kong).jpg",
    "pic_anime_002": "\"Going_Merry\"_in_Tokyo_Bay;_July_2004.jpg",
    "pic_anime_003": "DETECTIVE_CONAN_CAFE.jpg",
    "pic_anime_004": "Goku_cosplay.jpg",
    "pic_anime_005": "Cosplay_of_Naruto_Uzumaki_at_Florida_Supercon_2013_(9361190908).jpg",
    "pic_anime_007": "Big_Pikachu_figure_at_Königsbau_Stuttgart_(2022-12-31)_1.jpg",
    "pic_anime_008": "Cosplayer_of_Nezuko_Kamado_front_20200201a.jpg",
    "pic_anime_009": "Kamakurakokomae_station_2020_8_21.jpg",
    "pic_anime_010": "Cosplay_Sailor_Moon_(Glénat,_Pika)_à_Japan_Expo_2014_(14689765351).jpg",
    "pic_anime_011": "Attack_on_Titans_Osaka.jpg",
    "pic_anime_012": "Satoru_Gojō_cosplay.jpg",
    "pic_anime_013": "Cosplay_of_Yor_Forger_from_Spy_x_Family_at_Japan_Expo_2022,_Day_1_(52382522936).jpg",
    "pic_anime_014": "AngewomonCosplay.jpg",
    "pic_anime_015": "Yu-Gi-Oh!_-_Yami_Yugi_(Cosplay).jpg",
    "pic_anime_016": "Light_Yagami_Cosplay.jpg",
    "pic_anime_017": "Ichigo_kurosaki_cosplay.jpg",
    "pic_anime_018": "Cosplay_of_Izuku_Midoriya_from_My_Hero_Academia_at_FanimeCon_2023_(53055048737).jpg",
    "pic_anime_019": "Cosplay_of_the_Chainsaw_Man_(Denji)_at_Japan_Expo_2022,_Day_4_(52441026829).jpg",
    "pic_anime_020": "Chibi_Maruko_-_House.jpg",
    "pic_anime_021": "Cosplayer_of_Inuyasha_at_FF19_20120204.jpg",
    "pic_anime_024": "Hunter_x_Hunter_(20426115633).jpg",
    "pic_anime_025": "Pyrkon_2022_-_Fullmetal_Alchemist.jpg",
    "pic_anime_027": "NYCC_2017_Cosplay_of_Tokyo_Ghoul.jpg",
    "pic_anime_028": "Cosplay_of_Pegasus_Seiya_at_Asia_Comic_Con_2019.jpg",
    "pic_anime_030": "Cosplayer_of_Saitama,_One_Punch-Man_at_CWT41_20151212a.jpg",

    # Movies
    "pic_movie_001": "Studio_model_of_Hogwarts_at_Leavesden_Studios.jpg",
    "pic_movie_003": "Stormtrooper_cosplay_-_2018_Atlanta_Comic_Con.jpg",
    "pic_movie_012": "T-Rex_maquette_from_Jurassic_Park_(5418588087).jpg",
    "pic_movie_013": "Dodge_Charger_1969_@_Hockenheim.jpg",
    "pic_movie_016": "BroadwayCon_attendees_in_Frozen_cosplay,_2020.jpg",
    "pic_movie_017": "The_Lion_King_-_Magic_On_Parade_(11732121894).jpg",
    "pic_movie_018": "Kung_Fu_Panda_sculpture.jpg",
    "pic_movie_019": "Minion_sculpture_in_Brisbane,_2024.jpg",
    "pic_movie_020": "Optimus_Prime_statue_(14334013566).jpg",
    "pic_movie_021": "Iron_Man_Mark_III.jpg",
    "pic_movie_022": "Odeon_and_Batman_(49787191543).jpg",
    "pic_movie_025": "NYCC_2016_-_Stranger_Things_(29605401333).jpg",
    "pic_movie_029": "Shrek_Madame_Tussauds_London.jpg",
    "pic_movie_030": "Godzilla_(1954)_(cropped).jpg",
}

results = {}
for k, fname in file_mapping.items():
    m = hashlib.md5(fname.encode('utf-8')).hexdigest()
    q = urllib.parse.quote(fname)
    url = f"https://upload.wikimedia.org/wikipedia/commons/thumb/{m[0]}/{m[:2]}/{q}/1280px-{q}"
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=8) as r:
            if r.status == 200:
                print(f"[{k}] ✅ PASS")
                results[k] = url
            else:
                print(f"[{k}] ❌ Status {r.status}")
    except Exception as e:
        # try 500px fallback
        url500 = f"https://upload.wikimedia.org/wikipedia/commons/thumb/{m[0]}/{m[:2]}/{q}/500px-{q}"
        try:
            req = urllib.request.Request(url500, headers=headers)
            with urllib.request.urlopen(req, timeout=8) as r:
                if r.status == 200:
                    print(f"[{k}] ✅ PASS (500px)")
                    results[k] = url500
                else:
                    print(f"[{k}] ❌ {e}")
        except:
            print(f"[{k}] ❌ {e}")
    time.sleep(0.4)

print(f"\nSuccessfully verified: {len(results)} / {len(file_mapping)}")
with open("tools/verified_character_photos.json", "w") as f:
    json.dump(results, f, indent=2)
