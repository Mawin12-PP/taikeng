import json
import re

PHOTO_REPLACEMENTS = {
    # Anime & Manga
    "pic_anime_001": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6c/Harbour_City%2C_Ocean_Terminal_Forecourt_%28Hong_Kong%29.jpg/1280px-Harbour_City%2C_Ocean_Terminal_Forecourt_%28Hong_Kong%29.jpg",
    "pic_anime_002": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/%22Going_Merry%22_in_Tokyo_Bay%3B_July_2004.jpg/1280px-%22Going_Merry%22_in_Tokyo_Bay%3B_July_2004.jpg",
    "pic_anime_003": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d9/DETECTIVE_CONAN_CAFE.jpg/1280px-DETECTIVE_CONAN_CAFE.jpg",
    "pic_anime_004": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9f/Goku_cosplay.jpg/1280px-Goku_cosplay.jpg",
    "pic_anime_005": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9e/Cosplay_of_Naruto_Uzumaki_at_Florida_Supercon_2013_%289361190908%29.jpg/1280px-Cosplay_of_Naruto_Uzumaki_at_Florida_Supercon_2013_%289361190908%29.jpg",
    "pic_anime_007": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7d/Big_Pikachu_figure_at_K%C3%B6nigsbau_Stuttgart_%282022-12-31%29_1.jpg/1280px-Big_Pikachu_figure_at_K%C3%B6nigsbau_Stuttgart_%282022-12-31%29_1.jpg",
    "pic_anime_008": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cd/Cosplayer_of_Nezuko_Kamado_front_20200201a.jpg/1280px-Cosplayer_of_Nezuko_Kamado_front_20200201a.jpg",
    "pic_anime_009": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cb/Kamakurakokomae_station_2020_8_21.jpg/1280px-Kamakurakokomae_station_2020_8_21.jpg",
    "pic_anime_010": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/09/Cosplay_Sailor_Moon_%28Gl%C3%A9nat%2C_Pika%29_%C3%A0_Japan_Expo_2014_%2814689765351%29.jpg/1280px-Cosplay_Sailor_Moon_%28Gl%C3%A9nat%2C_Pika%29_%C3%A0_Japan_Expo_2014_%2814689765351%29.jpg",
    "pic_anime_011": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/36/Attack_on_Titans_Osaka.jpg/1280px-Attack_on_Titans_Osaka.jpg",
    "pic_anime_012": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/73/Satoru_Goj%C5%8D_cosplay.jpg/1280px-Satoru_Goj%C5%8D_cosplay.jpg",
    "pic_anime_013": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7e/Cosplay_of_Yor_Forger_from_Spy_x_Family_at_Japan_Expo_2022%2C_Day_1_%2852382522936%29.jpg/1280px-Cosplay_of_Yor_Forger_from_Spy_x_Family_at_Japan_Expo_2022%2C_Day_1_%2852382522936%29.jpg",
    "pic_anime_014": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/AngewomonCosplay.jpg/1280px-AngewomonCosplay.jpg",
    "pic_anime_015": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/ba/Yu-Gi-Oh%21_-_Yami_Yugi_%28Cosplay%29.jpg/1280px-Yu-Gi-Oh%21_-_Yami_Yugi_%28Cosplay%29.jpg",
    "pic_anime_016": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/32/Light_Yagami_Cosplay.jpg/1280px-Light_Yagami_Cosplay.jpg",
    "pic_anime_017": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/74/Ichigo_kurosaki_cosplay.jpg/1280px-Ichigo_kurosaki_cosplay.jpg",
    "pic_anime_018": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3d/Cosplay_of_Izuku_Midoriya_from_My_Hero_Academia_at_FanimeCon_2023_%2853055048737%29.jpg/1280px-Cosplay_of_Izuku_Midoriya_from_My_Hero_Academia_at_FanimeCon_2023_%2853055048737%29.jpg",
    "pic_anime_019": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d4/Cosplay_of_the_Chainsaw_Man_%28Denji%29_at_Japan_Expo_2022%2C_Day_4_%2852441026829%29.jpg/1280px-Cosplay_of_the_Chainsaw_Man_%28Denji%29_at_Japan_Expo_2022%2C_Day_4_%2852441026829%29.jpg",
    "pic_anime_020": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/ad/Chibi_Maruko_-_House.jpg/1280px-Chibi_Maruko_-_House.jpg",
    "pic_anime_021": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b5/Cosplayer_of_Inuyasha_at_FF19_20120204.jpg/1280px-Cosplayer_of_Inuyasha_at_FF19_20120204.jpg",
    "pic_anime_024": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/15/Hunter_x_Hunter_%2820426115633%29.jpg/1280px-Hunter_x_Hunter_%2820426115633%29.jpg",
    "pic_anime_025": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a3/Pyrkon_2022_-_Fullmetal_Alchemist.jpg/1280px-Pyrkon_2022_-_Fullmetal_Alchemist.jpg",
    "pic_anime_027": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/NYCC_2017_Cosplay_of_Tokyo_Ghoul.jpg/1280px-NYCC_2017_Cosplay_of_Tokyo_Ghoul.jpg",
    "pic_anime_028": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/ab/Cosplay_of_Pegasus_Seiya_at_Asia_Comic_Con_2019.jpg/1280px-Cosplay_of_Pegasus_Seiya_at_Asia_Comic_Con_2019.jpg",
    "pic_anime_030": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d7/Cosplayer_of_Saitama%2C_One_Punch-Man_at_CWT41_20151212a.jpg/1280px-Cosplayer_of_Saitama%2C_One_Punch-Man_at_CWT41_20151212a.jpg",

    # Movies & Series
    "pic_movie_001": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4d/Studio_model_of_Hogwarts_at_Leavesden_Studios.jpg/1280px-Studio_model_of_Hogwarts_at_Leavesden_Studios.jpg",
    "pic_movie_003": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3b/Stormtrooper_cosplay_-_2018_Atlanta_Comic_Con.jpg/1280px-Stormtrooper_cosplay_-_2018_Atlanta_Comic_Con.jpg",
    "pic_movie_010": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/86/Mu%C3%B1eca_Young-hee%2C_El_juego_de_Calamar_A74000620250204.jpg/1280px-Mu%C3%B1eca_Young-hee%2C_El_juego_de_Calamar_A74000620250204.jpg",
    "pic_movie_012": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6f/T-Rex_maquette_from_Jurassic_Park_%285418588087%29.jpg/1280px-T-Rex_maquette_from_Jurassic_Park_%285418588087%29.jpg",
    "pic_movie_013": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/94/Dodge_Charger_1969_%40_Hockenheim.jpg/1280px-Dodge_Charger_1969_%40_Hockenheim.jpg",
    "pic_movie_016": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1a/BroadwayCon_attendees_in_Frozen_cosplay%2C_2020.jpg/1280px-BroadwayCon_attendees_in_Frozen_cosplay%2C_2020.jpg",
    "pic_movie_017": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/64/The_Lion_King_-_Magic_On_Parade_%2811732121894%29.jpg/1280px-The_Lion_King_-_Magic_On_Parade_%2811732121894%29.jpg",
    "pic_movie_018": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/75/Kung_Fu_Panda_sculpture.jpg/1280px-Kung_Fu_Panda_sculpture.jpg",
    "pic_movie_019": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/41/Minion_sculpture_in_Brisbane%2C_2024.jpg/1280px-Minion_sculpture_in_Brisbane%2C_2024.jpg",
    "pic_movie_020": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/07/Optimus_Prime_statue_%2814334013566%29.jpg/1280px-Optimus_Prime_statue_%2814334013566%29.jpg",
    "pic_movie_021": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/01/Iron_Man_Mark_III.jpg/1280px-Iron_Man_Mark_III.jpg",
    "pic_movie_022": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Odeon_and_Batman_%2849787191543%29.jpg/1280px-Odeon_and_Batman_%2849787191543%29.jpg",
    "pic_movie_025": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/NYCC_2016_-_Stranger_Things_%2829605401333%29.jpg/1280px-NYCC_2016_-_Stranger_Things_%2829605401333%29.jpg",
    "pic_movie_029": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b3/Shrek_Madame_Tussauds_London.jpg/1280px-Shrek_Madame_Tussauds_London.jpg",
    "pic_movie_030": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/99/Godzilla_%281954%29_%28cropped%29.jpg/1280px-Godzilla_%281954%29_%28cropped%29.jpg",
}

# Update generators/generate_picture_master.py
gen_path = "generators/generate_picture_master.py"
with open(gen_path, "r", encoding="utf-8") as f:
    content = f.read()

count = 0
for item_id, new_url in PHOTO_REPLACEMENTS.items():
    pattern = rf'("{item_id}"[\s\S]*?"image_url":\s*")[^"]+(")'
    if re.search(pattern, content):
        content = re.sub(pattern, rf'\g<1>{new_url}\g<2>', content, count=1)
        count += 1
    else:
        print(f"Warning: pattern not found for {item_id}")

print(f"Updated {count} / {len(PHOTO_REPLACEMENTS)} image URLs in {gen_path}")
with open(gen_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Done! Now run generate_picture_master.py.")
