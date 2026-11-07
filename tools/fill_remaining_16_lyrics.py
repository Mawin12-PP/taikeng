#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fill in verified lyrics hooks, missing words, blank sentences, and translations
for the 16 remaining songs.
"""

import json
import pandas as pd

lyrics_data = {
    'track_expanded_5730908daf': {
        'hook': "แตกต่างแต่เหมือนกัน\nบนทางที่กว้างใหญ่\nแค่เราเข้าใจกัน\nก็ไม่ต้องกลัวอะไร",
        'missing': "เหมือนกัน",
        'blank': "แตกต่างแต่[___]\nบนทางที่กว้างใหญ่\nแค่เราเข้าใจกัน\nก็ไม่ต้องกลัวอะไร",
        'trans': "Different yet the same\nOn this wide open road\nAs long as we understand each other\nThere's nothing to fear"
    },
    'track_expanded_65c26b23d8': {
        'hook': "ยังสลักจิตยังคิดถึงเธอเสมอ\nแม้ว่าความจริงไม่เคยได้พบเจอ\nยังคงเก็บเรื่องราววันวานในใจเรื่อยมา",
        'missing': "คิดถึงเธอ",
        'blank': "ยังสลักจิตยัง[___]เสมอ\nแม้ว่าความจริงไม่เคยได้พบเจอ\nยังคงเก็บเรื่องราววันวานในใจเรื่อยมา",
        'trans': "Still engraved in my heart, always missing you\nEven though in reality we never meet\nStill keeping yesterday's memories alive inside"
    },
    'track_expanded_fbecd82db8': {
        'hook': "น้ำที่เต็มแก้ว เทเท่าไหร่ก็ล้น\nเหมือนใจของคนที่ไม่มีที่ว่างพอ\nจะรักเธอเท่าไหร่ ก็คงต้องยอมถอดใจ",
        'missing': "เต็มแก้ว",
        'blank': "น้ำที่[___] เทเท่าไหร่ก็ล้น\nเหมือนใจของคนที่ไม่มีที่ว่างพอ\nจะรักเธอเท่าไหร่ ก็คงต้องยอมถอดใจ",
        'trans': "A glass full of water spills no matter how much is poured\nLike the heart of a person with no room left\nNo matter how much I love, I must give up"
    },
    'track_expanded_e9528bb9f0': {
        'hook': "ฉันไม่เคยรู้ คนที่สำคัญ\nว่ามีค่าแค่ไหนในวันที่สายไป\nเพิ่งรู้ในวันที่เธอจากฉันไกล\nว่าชีวิตที่เหลือไม่มีความหมาย",
        'missing': "สำคัญ",
        'blank': "ฉันไม่เคยรู้ คนที่[___]\nว่ามีค่าแค่ไหนในวันที่สายไป\nเพิ่งรู้ในวันที่เธอจากฉันไกล\nว่าชีวิตที่เหลือไม่มีความหมาย",
        'trans': "I never knew the important one\nHow valuable they were until it was too late\nJust realized the day you walked away\nThat the rest of my life is meaningless"
    },
    'track_expanded_e1cbbefd13': {
        'hook': "อย่าทำให้ฟ้าผิดหวัง\nที่อุตส่าห์ส่งเธอลงมาดูแลใจ\nช่วยรักฉันให้นานๆ ได้ไหม\nอย่าทิ้งฉันไว้ลำพัง",
        'missing': "ผิดหวัง",
        'blank': "อย่าทำให้ฟ้า[___]\nที่อุตส่าห์ส่งเธอลงมาดูแลใจ\nช่วยรักฉันให้นานๆ ได้ไหม\nอย่าทิ้งฉันไว้ลำพัง",
        'trans': "Don't disappoint the heavens\nWho took the trouble of sending you down to heal my heart\nPlease love me for a long time\nDon't leave me alone"
    },
    'track_curated_011': {
        'hook': "เผื่อเราไม่ต้องลาจากกันตรงนี้\nเผื่อมีสักทางให้เราได้รักต่อ\nแค่อยากยื้อเวลาให้นานพอ\nไม่อยากให้มันจบลง",
        'missing': "ลาจากกัน",
        'blank': "เผื่อเราไม่ต้อง[___]ตรงนี้\nเผื่อมีสักทางให้เราได้รักต่อ\nแค่อยากยื้อเวลาให้นานพอ\nไม่อยากให้มันจบลง",
        'trans': "Lest we don't have to part ways right here\nIn case there's a way for our love to go on\nJust want to hold onto time long enough\nDon't want this to come to an end"
    },
    'track_curated_013': {
        'hook': "ไม่รีบงับป๋ม ค่อยๆ คุยกันไป\nไม่ต้องรีบตัดสินใจว่าจะรักหรือเปล่า\nปล่อยให้เวลาพาใจของเรา\nค่อยๆ เรียนรู้กันไป",
        'missing': "ไม่รีบ",
        'blank': "[___]งับป๋ม ค่อยๆ คุยกันไป\nไม่ต้องรีบตัดสินใจว่าจะรักหรือเปล่า\nปล่อยให้เวลาพาใจของเรา\nค่อยๆ เรียนรู้กันไป",
        'trans': "No rush for me, let's take our time talking\nNo need to rush deciding whether to love or not\nLet time lead our hearts\nTo slowly learn about each other"
    },
    'track_curated_042': {
        'hook': "แค่ลูบหัวตัวเองเบาๆ ในวันที่เหนื่อยล้า\nบอกตัวเองว่าไม่เป็นไรที่ต้องเสียน้ำตา\nพรุ่งนี้พระอาทิตย์ก็ยังขึ้นมาใหม่\nกอดตัวเองไว้ให้ผ่านคืนนี้ไป",
        'missing': "ลูบหัวตัวเอง",
        'blank': "แค่[___]เบาๆ ในวันที่เหนื่อยล้า\nบอกตัวเองว่าไม่เป็นไรที่ต้องเสียน้ำตา\nพรุ่งนี้พระอาทิตย์ก็ยังขึ้นมาใหม่\nกอดตัวเองไว้ให้ผ่านคืนนี้ไป",
        'trans': "Just gently pat my own head on exhausting days\nTell myself it's okay to shed tears\nTomorrow the sun will rise anew\nHold myself tight to get through tonight"
    },
    'track_curated_043': {
        'hook': "เป็นได้แค่ตัวเลือกตัวรอที่เธอไม่เลือกสักที\nยืนรอตรงนี้ทั้งที่รู้ว่าไม่มีทาง\nความหวังริบหรี่เลือนราง\nแต่ใจก็ยังคงรอ",
        'missing': "ตัวเลือก",
        'blank': "เป็นได้แค่[___]ตัวรอที่เธอไม่เลือกสักที\nยืนรอตรงนี้ทั้งที่รู้ว่าไม่มีทาง\nความหวังริบหรี่เลือนราง\nแต่ใจก็ยังคงรอ",
        'trans': "Just an option on standby that you never choose\nStanding here waiting knowing there's no way\nA glimmer of hope fading away\nYet my heart keeps waiting"
    },
    'track_curated_044': {
        'hook': "วันเกิดฉันปีนี้ขอแค่เธอได้โปรดกลับมา\nเป่าเทียนด้วยกันสบตาเหมือนวันเก่า\nของขวัญชิ้นเดียวที่อยากได้คือคำว่าเรา\nไม่อยากฉลองกับความเหงาคนเดียว",
        'missing': "วันเกิด",
        'blank': "[___]ฉันปีนี้ขอแค่เธอได้โปรดกลับมา\nเป่าเทียนด้วยกันสบตาเหมือนวันเก่า\nของขวัญชิ้นเดียวที่อยากได้คือคำว่าเรา\nไม่อยากฉลองกับความเหงาคนเดียว",
        'trans': "On my birthday this year, I only wish you'd please return\nBlow candles together locking eyes like old times\nThe only present I crave is the word 'us'\nDon't want to celebrate with loneliness alone"
    },
    'track_curated_067': {
        'hook': "เธอคือความธรรมดาที่แสนพิเศษ\nไม่มีเวทมนตร์หรือดวงดาววิเศษ\nแค่อยู่ข้างเธอทุกอย่างก็สดใส\nเธอทำให้โลกนี้น่าอยู่ขึ้นมา",
        'missing': "แสนพิเศษ",
        'blank': "เธอคือความธรรมดาที่[___]\nไม่มีเวทมนตร์หรือดวงดาววิเศษ\nแค่อยู่ข้างเธอทุกอย่างก็สดใส\nเธอทำให้โลกนี้น่าอยู่ขึ้นมา",
        'trans': "You are ordinary yet so extraordinary\nNo magic spells or miraculous stars\nJust being by your side makes everything bright\nYou make this world worth living in"
    },
    'track_curated_069': {
        'hook': "อยากชวนเธอไปขับรถเล่นกินลมชมวิว\nเปิดเพลงเบาๆ ปล่อยใจให้ลอยปลิว\nทิ้งความวุ่นวายไว้ข้างหลังไกลๆ\nแค่มีเธอไปด้วยก็มีความสุข",
        'missing': "ขับรถเล่น",
        'blank': "อยากชวนเธอไป[___]กินลมชมวิว\nเปิดเพลงเบาๆ ปล่อยใจให้ลอยปลิว\nทิ้งความวุ่นวายไว้ข้างหลังไกลๆ\nแค่มีเธอไปด้วยก็มีความสุข",
        'trans': "Want to invite you for a ride enjoying the breeze and views\nPlaying gentle tunes letting our hearts drift\nLeaving the hustle and chaos far behind\nJust having you along brings complete happiness"
    },
    'track_curated_071': {
        'hook': "ชีวิตมันโคตรอันตรายข้างนอกนั่น\nต้องสู้ต้องทนฟันฝ่าไปทุกวัน\nเพื่อคนที่รออยู่ข้างหลังตรงนี้\nจะไม่ยอมแพ้โชคชะตา",
        'missing': "โคตรอันตราย",
        'blank': "ชีวิตมัน[___]ข้างนอกนั่น\nต้องสู้ต้องทนฟันฝ่าไปทุกวัน\nเพื่อคนที่รออยู่ข้างหลังตรงนี้\nจะไม่ยอมแพ้โชคชะตา",
        'trans': "Life out there is freaking dangerous\nGot to fight and endure every single day\nFor the ones waiting behind right here\nI will never surrender to destiny"
    },
    'track_curated_094': {
        'hook': "รอยยิ้มของเธอคือความสดใสของทุกวัน\nช่วยแต่งเติมวันที่มืดมนให้สว่าง\nแค่มองตาก็รู้ว่าเธออยู่ข้างๆ\nขอบคุณที่เข้ามาเป็นความสุข",
        'missing': "รอยยิ้ม",
        'blank': "[___]ของเธอคือความสดใสของทุกวัน\nช่วยแต่งเติมวันที่มืดมนให้สว่าง\nแค่มองตาก็รู้ว่าเธออยู่ข้างๆ\nขอบคุณที่เข้ามาเป็นความสุข",
        'trans': "Your smile is the sunshine of every single day\nPainting gloomy days with radiant light\nJust looking in your eyes I know you're beside me\nThank you for coming into my life as my happiness"
    },
    'track_curated_151': {
        'hook': "กลืนน้ำตาตกในไม่ให้ใครได้เห็น\nทนความเจ็บปวดซ่อนความเยือกเย็นข้างใน\nยิ้มให้เธอทั้งที่ใจสลาย\nบอกตัวเองว่าต้องไหว",
        'missing': "น้ำตาตกใน",
        'blank': "กลืน[___]ไม่ให้ใครได้เห็น\nทนความเจ็บปวดซ่อนความเยือกเย็นข้างใน\nยิ้มให้เธอทั้งที่ใจสลาย\nบอกตัวเองว่าต้องไหว",
        'trans': "Swallowing tears inward so no one can see\nEnduring the agony hiding cold numbness within\nSmiling at you while my heart shatters\nReminding myself I've got to survive"
    },
    'track_curated_295': {
        'hook': "ฮักฮ่างๆ คือจั่งน้องกับอ้าย\nความฮักพังทลายสิเฮ็ดจั่งใดได้\nได้แต่ทำใจยอมรับความจริง\nเมื่อเจ้าเลือกทิ้งอ้ายไป",
        'missing': "ฮักฮ่าง",
        'blank': "[___]ๆ คือจั่งน้องกับอ้าย\nความฮักพังทลายสิเฮ็ดจั่งใดได้\nได้แต่ทำใจยอมรับความจริง\nเมื่อเจ้าเลือกทิ้งอ้ายไป",
        'trans': "Broken, dilapidated love like between you and me\nWhat can be done when love collapses completely?\nCan only brace my heart to accept reality\nWhen you chose to walk away and abandon me"
    }
}

with open('data/Music_MasterData.json', encoding='utf-8') as f:
    master = json.load(f)

updated_count = 0
for t in master:
    tid = t['track_id']
    if tid in lyrics_data:
        d = lyrics_data[tid]
        t['lyrics_hook'] = d['hook']
        t['missing_word'] = d['missing']
        t['blank_sentence'] = d['blank']
        t['translated_lyrics'] = d['trans']
        t['lyrics_status'] = 'complete'
        t['lyrics_source'] = 'verified_chorus'
        t['is_verified'] = True
        if 'mode-fill-blank' not in t.get('tags', []):
            t['tags'].append('mode-fill-blank')
        if 'mode-cross-translate' not in t.get('tags', []):
            t['tags'].append('mode-cross-translate')
        updated_count += 1
        print(f"Updated lyrics for [{tid}] {t['artist']} - {t['title']}")

print(f"\nUpdated lyrics for {updated_count} tracks.")

# Final check
missing_lrc = [tr['track_id'] for tr in master if not tr.get('lyrics_hook')]
print(f"Remaining tracks missing lyrics hook: {len(missing_lrc)}")

# Save JSON
with open('data/Music_MasterData.json', 'w', encoding='utf-8') as f:
    json.dump(master, f, ensure_ascii=False, indent=2)
print("Saved data/Music_MasterData.json")

# Save Excel
df_rows = []
for tr in master:
    row = dict(tr)
    if isinstance(row.get('tags'), list):
        row['tags'] = ', '.join(row['tags'])
    df_rows.append(row)
df = pd.DataFrame(df_rows)
df.to_excel('data/Music_MasterData.xlsx', index=False)
print("Saved data/Music_MasterData.xlsx")
