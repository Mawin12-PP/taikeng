import urllib.request
import urllib.parse
import sys

headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'}

def test_url(url):
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=8) as r:
            code = r.status
            content_type = r.headers.get('Content-Type', '')
            if code == 200 and content_type.startswith('image/'):
                return True, code, content_type
            return False, code, content_type
    except Exception as e:
        return False, str(e), None

candidates = [
    # Anime
    ("pic_anime_001", "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6c/Harbour_City%2C_Ocean_Terminal_Forecourt_%28Hong_Kong%29.jpg/1200px-Harbour_City%2C_Ocean_Terminal_Forecourt_%28Hong_Kong%29.jpg"),
    ("pic_anime_002", "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/%22Going_Merry%22_in_Tokyo_Bay%3B_July_2004.jpg/1200px-%22Going_Merry%22_in_Tokyo_Bay%3B_July_2004.jpg"),
    ("pic_anime_003", "https://upload.wikimedia.org/wikipedia/commons/thumb/2/23/Hokuei_Agasa_Hakase_No_Aisya_1.jpg/1200px-Hokuei_Agasa_Hakase_No_Aisya_1.jpg"),
    ("pic_anime_004", "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9f/Goku_cosplay.jpg/1200px-Goku_cosplay.jpg"),
    ("pic_anime_005", "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9e/Cosplay_of_Naruto_Uzumaki_at_Florida_Supercon_2013_%289361190908%29.jpg/1200px-Cosplay_of_Naruto_Uzumaki_at_Florida_Supercon_2013_%289361190908%29.jpg"),
    ("pic_anime_007", "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7d/Big_Pikachu_figure_at_K%C3%B6nigsbau_Stuttgart_%282022-12-31%29_1.jpg/1200px-Big_Pikachu_figure_at_K%C3%B6nigsbau_Stuttgart_%282022-12-31%29_1.jpg"),
    ("pic_anime_010", "https://upload.wikimedia.org/wikipedia/commons/thumb/0/09/Cosplay_Sailor_Moon_%28Gl%C3%A9nat%2C_Pika%29_%C3%A0_Japan_Expo_2014_%2814689765351%29.jpg/1200px-Cosplay_Sailor_Moon_%28Gl%C3%A9nat%2C_Pika%29_%C3%A0_Japan_Expo_2014_%2814689765351%29.jpg"),
    ("pic_anime_011", "https://upload.wikimedia.org/wikipedia/commons/thumb/3/36/Attack_on_Titans_Osaka.jpg/1200px-Attack_on_Titans_Osaka.jpg"),
    # Movies
    ("pic_movie_001", "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4d/Studio_model_of_Hogwarts_at_Leavesden_Studios.jpg/1200px-Studio_model_of_Hogwarts_at_Leavesden_Studios.jpg"),
    ("pic_movie_003", "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3b/Stormtrooper_cosplay_-_2018_Atlanta_Comic_Con.jpg/1200px-Stormtrooper_cosplay_-_2018_Atlanta_Comic_Con.jpg"),
    ("pic_movie_030", "https://upload.wikimedia.org/wikipedia/commons/thumb/9/99/Godzilla_%281954%29_%28cropped%29.jpg/1200px-Godzilla_%281954%29_%28cropped%29.jpg")
]

for item_id, url in candidates:
    ok, status, ctype = test_url(url)
    print(f"[{item_id}] {'✅' if ok else '❌'} status={status} type={ctype}")
