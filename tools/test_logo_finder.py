import requests, urllib.parse

headers = {"User-Agent": "LogoTriviaCurator/1.0 (https://triviagame.internal; trivia-curator@gmail.com)"}

def get_exact_commons_url(file_title):
    url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "titles": f"File:{file_title}",
        "prop": "imageinfo",
        "iiprop": "url|mime",
        "format": "json"
    }
    r = requests.get(url, params=params, headers=headers).json()
    pages = r.get("query", {}).get("pages", {})
    for pid, p in pages.items():
        if "imageinfo" in p:
            return p["imageinfo"][0]["url"].split("?")[0]
    return None

test_files = [
    "McDonald's Golden Arches.svg",
    "Starbucks Corporation Logo 2011.svg",
    "Logo NIKE.svg",
    "Samsung logo.svg",
    "Puma-logo.svg",
    "Uniqlo logo.svg",
    "Toyota carlogo.svg",
    "KFC logo.svg",
    "Lotus's Logo.svg",
    "Pizza Hut 2014 logo.svg",
    "Red Bull logo.svg"
]

for f in test_files:
    u = get_exact_commons_url(f)
    if u:
        print(f"FOUND: {f:<35} -> {u}")
    else:
        print(f"NOT FOUND: {f}")
