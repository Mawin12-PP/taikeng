import requests, time

headers = {"User-Agent": "LogoTriviaCurator/1.0 (https://triviagame.internal; trivia-curator@gmail.com)"}

# Quick batch test of URLs
urls = [
    ("Apple", "https://upload.wikimedia.org/wikipedia/commons/f/fa/Apple_logo_black.svg"),
    ("Google", "https://upload.wikimedia.org/wikipedia/commons/2/2f/Google_2015_logo.svg"),
    ("Microsoft", "https://upload.wikimedia.org/wikipedia/commons/9/96/Microsoft_logo_%282012%29.svg"),
    ("Meta", "https://upload.wikimedia.org/wikipedia/commons/7/7b/Meta_Platforms_Inc._logo.svg"),
    ("Instagram", "https://upload.wikimedia.org/wikipedia/commons/e/e7/Instagram_logo_2016.svg"),
    ("YouTube", "https://upload.wikimedia.org/wikipedia/commons/0/09/YouTube_full-color_icon_%282017%29.svg"),
    ("Netflix", "https://upload.wikimedia.org/wikipedia/commons/0/08/Netflix_2015_logo.svg"),
    ("Spotify", "https://upload.wikimedia.org/wikipedia/commons/8/84/Spotify_icon.svg"),
    ("Amazon", "https://upload.wikimedia.org/wikipedia/commons/a/a9/Amazon_logo.svg"),
    ("LINE", "https://upload.wikimedia.org/wikipedia/commons/4/41/LINE_logo.svg"),
    ("Shopee", "https://upload.wikimedia.org/wikipedia/commons/f/fe/Shopee_logo.svg"),
    ("Grab", "https://upload.wikimedia.org/wikipedia/commons/f/f6/Grab_Logo.svg"),
    ("McDonalds", "https://upload.wikimedia.org/wikipedia/commons/3/36/McDonald%27s_Golden_Arches.svg"),
    ("KFC", "https://upload.wikimedia.org/wikipedia/commons/b/bf/KFC_logo.svg"),
    ("Burger King", "https://upload.wikimedia.org/wikipedia/commons/8/85/Burger_King_logo_%282021%29.svg"),
    ("Subway", "https://upload.wikimedia.org/wikipedia/commons/5/5c/Subway_2016_logo.svg"),
    ("Coca-Cola", "https://upload.wikimedia.org/wikipedia/commons/c/ce/Coca-Cola_logo.svg"),
    ("Pepsi", "https://upload.wikimedia.org/wikipedia/commons/0/0f/Pepsi_logo_2014.svg"),
    ("Nike", "https://upload.wikimedia.org/wikipedia/commons/a/a6/Logo_NIKE.svg"),
    ("Adidas", "https://upload.wikimedia.org/wikipedia/commons/2/20/Adidas_Logo.svg"),
    ("7-Eleven", "https://upload.wikimedia.org/wikipedia/commons/e/e0/7-Eleven_logo_2021.svg"),
    ("Lotus", "https://upload.wikimedia.org/wikipedia/commons/c/c6/Lotus%27s_Logo.svg"),
    ("Big C", "https://upload.wikimedia.org/wikipedia/commons/a/a5/Big_C_Logo.svg"),
    ("KBank", "https://upload.wikimedia.org/wikipedia/commons/9/97/Kasikornbank_Logo.svg"),
    ("SCB", "https://upload.wikimedia.org/wikipedia/commons/f/f5/Siam_Commercial_Bank_Logo.svg"),
    ("Bangkok Bank", "https://upload.wikimedia.org/wikipedia/commons/1/14/Bangkok_Bank_2023_%28Thai_version%29.svg"),
    ("Krungsri", "https://upload.wikimedia.org/wikipedia/commons/f/f0/Krungsri_Logo.svg"),
    ("PTT", "https://upload.wikimedia.org/wikipedia/commons/a/a8/PTT_Public_Company_logo.svg"),
    ("Bangchak", "https://upload.wikimedia.org/wikipedia/commons/2/2c/Bangchak_Corporation_logo.svg"),
    ("Thai Airways", "https://upload.wikimedia.org/wikipedia/commons/3/3e/Thai_Airways_logo.svg"),
    ("Bangkok Airways", "https://upload.wikimedia.org/wikipedia/commons/d/d5/Bangkok_Airways_Logo.svg"),
    ("AirAsia", "https://upload.wikimedia.org/wikipedia/commons/f/f5/AirAsia_New_Logo.svg"),
    ("Central Group", "https://upload.wikimedia.org/wikipedia/commons/6/69/Central_Group_Logo.svg"),
    ("CP ALL", "https://upload.wikimedia.org/wikipedia/commons/f/fb/CP_ALL_Logo.svg"),
    ("AIS", "https://upload.wikimedia.org/wikipedia/commons/3/3b/Advanced_Info_Service_logo.svg"),
    ("Singha", "https://upload.wikimedia.org/wikipedia/commons/0/08/Singha_Beer_Logo.png"),
    ("Flash Express", "https://upload.wikimedia.org/wikipedia/commons/b/b5/Flash_Express_Logo.svg"),
    ("Kerry Express", "https://upload.wikimedia.org/wikipedia/commons/0/07/Kerrry_Express.svg"),
    ("BTS Skytrain", "https://upload.wikimedia.org/wikipedia/commons/3/33/BTS-Logo_Dark_Green.svg"),
    ("MRT Bangkok", "https://upload.wikimedia.org/wikipedia/commons/a/ae/MRT_%28Bangkok%29_logo_with_name.svg"),
    ("Major Cineplex", "https://upload.wikimedia.org/wikipedia/commons/6/6a/Major_Cineplex_Logo.svg"),
    ("Ichitan", "https://upload.wikimedia.org/wikipedia/commons/5/5e/Ichitan_Logo.svg"),
    ("BAAC", "https://upload.wikimedia.org/wikipedia/commons/1/17/BAAC_Logo.svg")
]

failed = []
for name, u in urls:
    time.sleep(0.1)
    try:
        r = requests.get(u, headers=headers, timeout=5)
        if r.status_code != 200:
            failed.append((name, u, r.status_code))
    except Exception as e:
        failed.append((name, u, str(e)))

print(f"Tested: {len(urls)}, Failed: {len(failed)}")
if failed:
    for f in failed:
        print("  FAIL:", f)
else:
    print("ALL 43 SAMPLE URLS RETURNED HTTP 200 OK!")
