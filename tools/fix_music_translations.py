# -*- coding: utf-8 -*-
"""Fill missing Thai->English translations and repair broken ones (manual translations, line-aligned with lyrics_hook)."""
import json, os, sys, shutil
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = os.path.join(ROOT, "data", "Music_MasterData.json")
T = {
    'track_curated_276': ["Day and night I listen to a joyful song", "I used to host the show you listened to", "back when you were living abroad", "Your letters came pouring in, thick and fast"],
    'track_curated_282': ["Jat-ja-da-da, jat-jat-ja-da-da, whoo (vocables)", "Jat-ja-da-da, jat-jat-ja-da-da, whoo (vocables)", "Jat-ja-da-da, jat-jat-ja-da-da, whoo (vocables)", "Jat-ja-da-da, jat-jat-ja-da-da (vocables)"],
    'track_curated_288': ["Too late to defuse it, all I got back was tears", "The time bomb, ha ha, started ticking from the day I met him", "You handed what was ours over to him, little by little", "I scramble after you, following your heart, until you return"],
    'track_curated_296': ["My heart is desolate and broken, I'm dying of the pain, you know?", "You never come back, yet my tears keep streaming down", "All I can do is wait and wait, hoo hoo", "If you hear this song, will you come back?"],
    'track_curated_307': ["My longing travels on but never reaches its destination", "He doesn't look at my concern or care for it", "But true love doesn't mean being a fool"],
    'track_curated_313': ["A hidden lover, living in pain, like the \"other woman\"", "My job is to wait and ease your loneliness in my arms", "Not the real one, can't even be a stand-in", "Just the one you sneak to when you're hiding from your partner and your heart is weary"],
    'track_curated_336': ["Still not gone, still not dead, gone from my heart", "How many more times, oh, oh-ey", "So tired, truly sick of this longing", "All I can do is hug the hut post and gaze over at the haystack"],
    'itunes_1684940575': ["On a bitterly cold and lonely night", "Still waiting for you to come back the way you were", "Drowning in love, drowning in the past", "Our story has never faded away"],
    'itunes_1684940282': ["Time turns, and however long it takes you still haven't found", "the one you call your sun", "Months turn into years, however long you keep waiting", "Time drifts by as you wonder where that person is"],
    'itunes_685890337': ["The reality of what we did, I never thought it had any meaning", "But it nearly killed us, writhing in agony, almost giving up our lives; it follows and hurts us"],
    'itunes_285830662': ["Don't think about life, about the cruel things", "About the painful things, just let them do their worst, I understand", "Don't overthink what is left", "It will make you overjoyed, but please be patient"],
    'itunes_326582911': ["Oh, the signal is bad over there, it doesn't work over here", "All I see are dead zones, oh, it feels like a bad omen", "It's starting to look sour, I faintly sense you've changed your mind"],
    'itunes_1684940267': ["People's hearts change, why does true love end?", "I ask fate to inspire you to come back", "Hearts change, I beg the sky and pray", "Let me be the very last teardrop"],
    'itunes_285830663': ["Not fallen from the sky, no intention to haunt or confuse", "What never gets set free, the chaotic thoughts", "The sheer variety of people is war", "In the end it destroys everyone (Boo. Shit!)"],
    'itunes_1684940290': ["Even though the truth is (if you give up, if you stop)", "losing everything (don't give up, don't stop)", "losing it all (if you give up, if you stop)", "I will endure, shedding blood instead of tears"],
    # misaligned / wrong existing translations
    'itunes_1021307958': ["I just want you to know, I just want you to understand", "What we've been through, I never meant to hurt you", "I just want you to know that I still love you"],
    'itunes_1793089546': ["Oh boy, bad boy, bad boy", "Styled bad, sad all the time", "Letting you go with that good boy"],
    'itunes_1684939993': ["This heart never learns", "Same old thing again and again, and I enjoy it", "This heart is so gullible", "It won't listen to any warning"],
    'itunes_1684922937': ["On a day of sorrow", "everyone has tears", "But I don't want you to stop, to stop dreaming of what you've built", "Stand firm and keep going"],
    'itunes_1861533478': ["I always slip and confess my love every time our eyes meet", "Do you know I admire you every time you turn around?", "I wonder if you can hear it, the word \"love\" floating not far away", "coming from someone's heart"],
    'itunes_250984193': ["So I became... a wandering minstrel", "Roaming around... singing for spare change", "What is left over I keep as surplus", "I'll put the savings toward treating my eyes"],
    'itunes_250984291': ["Made in Thailand, our Thai homeland", "Has good things, in a purely Thai way", "Foreigners love it but Thais don't see its value"],
    'itunes_1016906402': ["Right here, there is only loneliness", "Right here, I miss you so much I could die", "When, oh when, will you come back?"],
}


def main():
    d = json.load(open(JS, encoding='utf-8'))
    by = {r['track_id']: r for r in d}
    for k, lines in T.items():
        r = by[k]
        n = len(r['lyrics_hook'].split('\n'))
        assert n == len(lines), (k, n, len(lines))
        r['translated_lyrics'] = '\n'.join(lines)
        if 'mode-cross-translate' not in r['tags']:
            r['tags'] = sorted(set(r['tags']) | {'mode-cross-translate'})
    fixed = 0
    for r in d:
        t = r['translated_lyrics']
        if t and ' / ' in t and '\n' not in t:
            parts = t.split(' / ')
            if len(parts) == len(r['lyrics_hook'].split('\n')):
                r['translated_lyrics'] = '\n'.join(parts)
                fixed += 1
    r = by['track_expanded_4150a91ec4']
    if '^' in r['lyrics_hook']:
        r['lyrics_hook'] = '\n'.join(l.split('^')[0] for l in r['lyrics_hook'].split('\n'))
    print('translated', len(T), 'joined-fixed', fixed)
    bk = os.path.join(ROOT, 'data', 'backups', 'Music_MasterData.backup_pre_translations.json')
    if not os.path.exists(bk):
        shutil.copy(JS, bk)
    json.dump(d, open(JS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    import pandas as pd
    rows = []
    for r in d:
        x = dict(r)
        x['tags'] = ', '.join(x['tags'])
        if 'featured_artists' in x:
            x['featured_artists'] = ', '.join(x['featured_artists'])
        if isinstance(x.get('lyric_sections'), (dict, list)):
            x['lyric_sections'] = json.dumps(x['lyric_sections'], ensure_ascii=False)
        rows.append(x)
    pd.DataFrame(rows).to_excel(os.path.join(ROOT, 'data', 'Music_MasterData.xlsx'), index=False, engine='openpyxl')


main()
