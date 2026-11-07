import urllib.request
import urllib.parse
import hashlib
import json
import time
import os

HEADERS = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}

def make_wikimedia_thumb(filename, width=1280):
    clean = filename.replace(' ', '_').strip()
    m = hashlib.md5(clean.encode('utf-8')).hexdigest()
    # URL encode special chars in filename for the path
    quoted = urllib.parse.quote(clean)
    return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{m[0]}/{m[:2]}/{quoted}/{width}px-{quoted}"

def check_url(url):
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=8) as r:
            return r.status == 200
    except Exception as e:
        return False

# Mapping of image_id -> Commons filename
REPLACEMENTS = {
    # Anime & Manga
    "pic_anime_001": "Harbour_City,_Ocean_Terminal_Forecourt_(Hong_Kong).jpg", # Doraemon 100 life-sized statues
    "pic_anime_002": "\"Going_Merry\"_in_Tokyo_Bay;_July_2004.jpg", # Going Merry One Piece ship
    "pic_anime_003": "DETECTIVE_CONAN_CAFE.jpg", # Detective Conan Cafe
    "pic_anime_004": "Goku_cosplay.jpg", # Son Goku
    "pic_anime_005": "Cosplay_of_Naruto_Uzumaki_at_Florida_Supercon_2013_(9361190908).jpg", # Naruto
    "pic_anime_007": "Big_Pikachu_figure_at_Königsbau_Stuttgart_(2022-12-31)_1.jpg", # Pikachu figure
    "pic_anime_008": "Cosplayer_of_Nezuko_Kamado_front_20200201a.jpg", # Demon Slayer Nezuko
    "pic_anime_010": "Cosplay_Sailor_Moon_(Glénat,_Pika)_à_Japan_Expo_2014_(14689765351).jpg", # Sailor Moon
    "pic_anime_011": "Attack_on_Titans_Osaka.jpg", # Attack on Titan
    "pic_anime_012": "Satoru_Gojō_cosplay.jpg", # Jujutsu Kaisen Gojo
    "pic_anime_013": "Cosplay_of_Yor_Forger_from_Spy_x_Family_at_Japan_Expo_2022,_Day_1_(52382522936).jpg", # Spy x Family
    "pic_anime_016": "Light_Yagami_Cosplay.jpg", # Death Note Light
    "pic_anime_017": "Ichigo_kurosaki_cosplay.jpg", # Bleach Ichigo
    "pic_anime_019": "Cosplay_of_the_Chainsaw_Man_(Denji)_at_Japan_Expo_2022,_Day_4_(52441026829).jpg", # Chainsaw Man Denji
    "pic_anime_025": "Pyrkon_2022_-_Fullmetal_Alchemist.jpg", # Fullmetal Alchemist
    "pic_anime_030": "Cosplayer_of_Saitama,_One_Punch-Man_at_CWT41_20151212a.jpg", # One Punch Man Saitama

    # Movies & Series
    "pic_movie_001": "Studio_model_of_Hogwarts_at_Leavesden_Studios.jpg", # Harry Potter Hogwarts
    "pic_movie_003": "Stormtrooper_cosplay_-_2018_Atlanta_Comic_Con.jpg", # Star Wars Stormtrooper
    "pic_movie_010": "Muñeca_Young-hee,_El_juego_de_Calamar_A74000620250204.jpg", # Squid Game Doll
    "pic_movie_012": "T-Rex_maquette_from_Jurassic_Park_(5418588087).jpg", # Jurassic Park T-Rex
    "pic_movie_013": "Dodge_Charger_1969_@_Hockenheim.jpg", # Fast & Furious Dom's Charger
    "pic_movie_016": "BroadwayCon_attendees_in_Frozen_cosplay,_2020.jpg", # Frozen Elsa & Anna
    "pic_movie_017": "The_Lion_King_-_Magic_On_Parade_(11732121894).jpg", # Lion King Simba parade
    "pic_movie_018": "Kung_Fu_Panda_sculpture.jpg", # Kung Fu Panda Po statue
    "pic_movie_019": "Minion_sculpture_in_Brisbane,_2024.jpg", # Minions statue
    "pic_movie_020": "Optimus_Prime_statue_(14334013566).jpg", # Transformers Optimus Prime
    "pic_movie_021": "Iron_Man_Mark_III.jpg", # Iron Man Stark Expo armor
    "pic_movie_022": "Odeon_and_Batman_(49787191543).jpg", # Batman statue Leicester Square
    "pic_movie_025": "NYCC_2016_-_Stranger_Things_(29605401333).jpg", # Stranger Things Eleven cosplay
    "pic_movie_029": "Shrek_Madame_Tussauds_London.jpg", # Shrek Madame Tussauds
    "pic_movie_030": "Godzilla_(1954)_(cropped).jpg", # Godzilla
}

print(f"Testing {len(REPLACEMENTS)} character/scene replacement images...")
verified_map = {}
for item_id, fname in REPLACEMENTS.items():
    url = make_wikimedia_thumb(fname, width=1280)
    ok = check_url(url)
    if not ok:
        # try 960px
        url = make_wikimedia_thumb(fname, width=960)
        ok = check_url(url)
    if not ok:
        # try 500px
        url = make_wikimedia_thumb(fname, width=500)
        ok = check_url(url)
    
    print(f"[{item_id}] {'✅ PASS' if ok else '❌ FAIL'} -> {fname}")
    if ok:
        verified_map[item_id] = url
    time.sleep(0.15)

print(f"\nTotal verified: {len(verified_map)} / {len(REPLACEMENTS)}")
with open("tools/verified_character_photos.json", "w") as f:
    json.dump(verified_map, f, indent=2)
