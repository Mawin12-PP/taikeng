import requests, json, time, os

headers = {
    "User-Agent": "LogoTriviaCurator/1.0 (https://triviagame.internal; trivia-curator@gmail.com)"
}

def resolve_commons_file(title):
    url = f"https://commons.wikimedia.org/w/api.php?action=query&titles=File:{requests.utils.quote(title)}&prop=imageinfo&iiprop=url|mime&format=json"
    try:
        r = requests.get(url, headers=headers, timeout=5)
        pages = r.json().get("query", {}).get("pages", {})
        for pid, p in pages.items():
            if "imageinfo" in p:
                return p["imageinfo"][0]["url"].split("?")[0], p["imageinfo"][0].get("mime")
    except Exception as e:
        print("Error on", title, e)
    return None, None

def search_commons(term):
    url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "list": "search",
        "srsearch": f"{term} filetype:drawing|bitmap",
        "srnamespace": 6,
        "srlimit": 3,
        "format": "json"
    }
    try:
        r = requests.get(url, params=params, headers=headers, timeout=5).json()
        for item in r.get("query", {}).get("search", []):
            t = item["title"].replace("File:", "")
            u, m = resolve_commons_file(t)
            if u and ("svg" in m or "png" in m):
                return u, m, t
    except Exception as e:
        print("Search error:", term, e)
    return None, None, None

print("Resolver ready")
