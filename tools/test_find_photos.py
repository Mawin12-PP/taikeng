import urllib.request
import json
import urllib.parse
import time

headers = {'User-Agent': 'TriviaQuizBot/1.0 (https://github.com/trivia-backend; lead-data-engineer@trivia-backend.com)'}

def search_wikimedia_photo(query):
    # Search for bitmap images excluding logos
    url = f"https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(query)}&srnamespace=6&format=json&srlimit=10"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read().decode('utf-8'))
            hits = data.get('query', {}).get('search', [])
            titles = [h['title'] for h in hits if any(h['title'].lower().endswith(ext) for ext in ['.jpg', '.jpeg', '.png'])]
            # Filter out titles with logo, wordmark, font, svg
            titles = [t for t in titles if not any(w in t.lower() for w in ['logo', 'wordmark', 'icon', 'symbol'])]
            return titles
    except Exception as e:
        print(f"Error searching {query}: {e}")
        return []

def get_image_url(file_title):
    url = f"https://commons.wikimedia.org/w/api.php?action=query&titles={urllib.parse.quote(file_title)}&prop=imageinfo&iiprop=url&format=json"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read().decode('utf-8'))
            for p in data['query']['pages'].values():
                if 'imageinfo' in p and p['imageinfo']:
                    raw_url = p['imageinfo'][0]['url']
                    # Clean up UTM parameters if any
                    return raw_url.split('?')[0]
    except Exception as e:
        print(f"Error fetching url for {file_title}: {e}")
    return None

test_queries = [
    ("pic_anime_001", "Doraemon", "Doraemon figure"),
    ("pic_anime_002", "One Piece", "Luffy statue"),
    ("pic_anime_003", "Detective Conan", "Conan Edogawa statue"),
    ("pic_movie_001", "Harry Potter", "Hogwarts castle Leavesden"),
    ("pic_movie_003", "Star Wars", "Stormtrooper cosplay"),
    ("pic_kpop_001", "BLACKPINK", "Blackpink concert"),
    ("pic_kpop_002", "BTS", "BTS White House press conference"),
    ("pic_kpop_003", "TWICE", "Twice Golden Disc Awards")
]

for item_id, name, q in test_queries:
    titles = search_wikimedia_photo(q)
    print(f"[{item_id}] {name} ({q}):")
    if titles:
        url = get_image_url(titles[0])
        print(f"  -> {titles[0]} -> {url}")
    else:
        print("  -> No photos found")
    time.sleep(0.3)
