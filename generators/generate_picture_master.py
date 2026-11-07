#!/usr/bin/env python3
"""
Picture Reveal Trivia Master Data Builder (210 Items Mega-Famous Edition)
Lead Data Engineer & Content Creator
7 Categories x 30 Iconic Items = 210 Production-Grade Master Trivia Questions
Optimized for casual-friendly gameplay: No obscure breeds or deep-niche terms.
Generous and natural accept_aliases for Thai players.
"""

import os
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

MASTER_PICTURE_DATA = [
    # ==========================================================================
    # 1. Anime & Manga (30 items - Mega Famous Hits)
    # ==========================================================================
    {
        "image_id": "pic_anime_001",
        "category": "Anime & Manga",
        "answer_name": "โดราเอมอน (Doraemon)",
        "accept_aliases": "โดราเอมอน, โดเรมอน, Doraemon, โดราเอม่อน, โดเรม่อน",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6c/Harbour_City%2C_Ocean_Terminal_Forecourt_%28Hong_Kong%29.jpg/1280px-Harbour_City%2C_Ocean_Terminal_Forecourt_%28Hong_Kong%29.jpg",
        "hint": "หุ่นยนต์แมวสีฟ้าจากโลกอนาคตที่มีกระเป๋าสี่มิติและของวิเศษมากมาย"
    },
    {
        "image_id": "pic_anime_002",
        "category": "Anime & Manga",
        "answer_name": "วันพีซ (One Piece)",
        "accept_aliases": "วันพีซ, วันพีช, One Piece, ลูฟี่, โจรสลัดหมวกฟาง",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/%22Going_Merry%22_in_Tokyo_Bay%3B_July_2004.jpg/1280px-%22Going_Merry%22_in_Tokyo_Bay%3B_July_2004.jpg",
        "hint": "การผจญภัยตามหาขุมทรัพย์ของกลุ่มโจรสลัดหมวกฟาง มังกี้ ดี. ลูฟี่"
    },
    {
        "image_id": "pic_anime_003",
        "category": "Anime & Manga",
        "answer_name": "ยอดนักสืบจิ๋วโคนัน (Detective Conan)",
        "accept_aliases": "โคนัน, ยอดนักสืบจิ๋วโคนัน, Detective Conan, Conan, ชินอิจิ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d9/DETECTIVE_CONAN_CAFE.jpg/1280px-DETECTIVE_CONAN_CAFE.jpg",
        "hint": "นักสืบม.ปลายที่ถูกยาพิษจนร่างกายหดเล็กลงเหลือตัวเท่าเด็กประถม"
    },
    {
        "image_id": "pic_anime_004",
        "category": "Anime & Manga",
        "answer_name": "ดราก้อนบอล (Dragon Ball)",
        "accept_aliases": "ดราก้อนบอล, Dragon Ball, ดรากอนบอล, โกคู, ซงโกคู",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9f/Goku_cosplay.jpg/1280px-Goku_cosplay.jpg",
        "hint": "การรวบรวมลูกแก้วมังกร 7 ลูกเพื่อขอพรจากเทพเจ้ามังกรและปล่อยพลังคลื่นเต่า"
    },
    {
        "image_id": "pic_anime_005",
        "category": "Anime & Manga",
        "answer_name": "นารูโตะ (Naruto)",
        "accept_aliases": "นารูโตะ, Naruto, นารุโตะ, นินจาจอมคาถา, โตะ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9e/Cosplay_of_Naruto_Uzumaki_at_Florida_Supercon_2013_%289361190908%29.jpg/1280px-Cosplay_of_Naruto_Uzumaki_at_Florida_Supercon_2013_%289361190908%29.jpg",
        "hint": "เด็กหนุ่มผู้มีจิ้งจอกเก้าหางสถิตในร่างที่ใฝ่ฝันอยากเป็นโฮคาเงะแห่งหมู่บ้านโคโนฮะ"
    },
    {
        "image_id": "pic_anime_006",
        "category": "Anime & Manga",
        "answer_name": "ชินจังจอมแก่น (Crayon Shin-chan)",
        "accept_aliases": "ชินจัง, ชินจังจอมแก่น, Crayon Shin-chan, Shin-chan, ชินโนะสุเกะ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Crayon_Shin-chan_logo.png/1200px-Crayon_Shin-chan_logo.png",
        "hint": "เด็กอนุบาล 5 ขวบคิ้วหนา เสื้อแดงกางเกงเหลือง เจ้าของท่ามนุษย์ต่างดาวก้นเปลือย"
    },
    {
        "image_id": "pic_anime_007",
        "category": "Anime & Manga",
        "answer_name": "โปเกมอน (Pokemon)",
        "accept_aliases": "โปเกมอน, Pokemon, โปเกม่อน, ปิกาจู, Pikachu, พ็อกเก็ตมอนสเตอร์",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7d/Big_Pikachu_figure_at_K%C3%B6nigsbau_Stuttgart_%282022-12-31%29_1.jpg/1280px-Big_Pikachu_figure_at_K%C3%B6nigsbau_Stuttgart_%282022-12-31%29_1.jpg",
        "hint": "การจับมอนสเตอร์ด้วยลูกบอล ปิกาจูปล่อยไฟฟ้าแสนโวลต์ และซาโตชิ"
    },
    {
        "image_id": "pic_anime_008",
        "category": "Anime & Manga",
        "answer_name": "ดาบพิฆาตอสูร (Demon Slayer)",
        "accept_aliases": "ดาบพิฆาตอสูร, Demon Slayer, Kimetsu no Yaiba, ไยบะ, ทันจิโร่",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cd/Cosplayer_of_Nezuko_Kamado_front_20200201a.jpg/1280px-Cosplayer_of_Nezuko_Kamado_front_20200201a.jpg",
        "hint": "เด็กหนุ่มที่ฝึกปราณและดาบคาตานะเพื่อล้างแค้นและรักษาน้องสาวที่กลายเป็นอสูร"
    },
    {
        "image_id": "pic_anime_009",
        "category": "Anime & Manga",
        "answer_name": "สแลมดังก์ (Slam Dunk)",
        "accept_aliases": "สแลมดังก์, Slam Dunk, สแลมดังค์, ซากุรางิ, โชโฮคุ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cb/Kamakurakokomae_station_2020_8_21.jpg/1280px-Kamakurakokomae_station_2020_8_21.jpg",
        "hint": "หนุ่มนักเลงผมแดงที่เข้าชมรมบาสเกตบอลมัธยมปลายโชโฮคุเพราะตามจีบหญิงสาว"
    },
    {
        "image_id": "pic_anime_010",
        "category": "Anime & Manga",
        "answer_name": "เซเลอร์มูน (Sailor Moon)",
        "accept_aliases": "เซเลอร์มูน, Sailor Moon, เซเลอร์ มูน, อุซางิ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/09/Cosplay_Sailor_Moon_%28Gl%C3%A9nat%2C_Pika%29_%C3%A0_Japan_Expo_2014_%2814689765351%29.jpg/1280px-Cosplay_Sailor_Moon_%28Gl%C3%A9nat%2C_Pika%29_%C3%A0_Japan_Expo_2014_%2814689765351%29.jpg",
        "hint": "ตัวแทนแห่งดวงจันทร์จะลงทัณฑ์แกเอง! สาวน้อยเวทมนตร์ในชุดกะลาสีแปลงร่างปราบเหล่าร้าย"
    },
    {
        "image_id": "pic_anime_011",
        "category": "Anime & Manga",
        "answer_name": "ผ่าพิภพไททัน (Attack on Titan)",
        "accept_aliases": "ผ่าพิภพไททัน, Attack on Titan, ไททัน, AOT, Shingeki no Kyojin",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/36/Attack_on_Titans_Osaka.jpg/1280px-Attack_on_Titans_Osaka.jpg",
        "hint": "มนุษยชาติต้องอาศัยอยู่หลังกำแพงสูงเพื่อป้องกันยักษ์กินคนและใช้เครื่องย้ายสามมิติ"
    },
    {
        "image_id": "pic_anime_012",
        "category": "Anime & Manga",
        "answer_name": "มหาเวทย์ผนึกมาร (Jujutsu Kaisen)",
        "accept_aliases": "มหาเวทย์ผนึกมาร, Jujutsu Kaisen, JJK, จูจุทสึ ไคเซ็น, โกโจ ซาโตรุ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/73/Satoru_Goj%C5%8D_cosplay.jpg/1280px-Satoru_Goj%C5%8D_cosplay.jpg",
        "hint": "โรงเรียนไสยเวทที่เหล่านักเรียนต้องต่อสู้กับคำสาปและกลืนกินนิ้วของราชาคำสาปสุคุนะ"
    },
    {
        "image_id": "pic_anime_013",
        "category": "Anime & Manga",
        "answer_name": "สปาย x แฟมิลี (Spy x Family)",
        "accept_aliases": "สปาย x แฟมิลี, Spy x Family, สปายแฟมิลี่, สปาย x แฟมิลี่, อาเนีย",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7e/Cosplay_of_Yor_Forger_from_Spy_x_Family_at_Japan_Expo_2022%2C_Day_1_%2852382522936%29.jpg/1280px-Cosplay_of_Yor_Forger_from_Spy_x_Family_at_Japan_Expo_2022%2C_Day_1_%2852382522936%29.jpg",
        "hint": "ครอบครัวปลอมๆ ที่พ่อเป็นสปาย แม่เป็นมือสังหาร และลูกสาวเป็นเด็กพลังจิตอ่านใจคนได้"
    },
    {
        "image_id": "pic_anime_014",
        "category": "Anime & Manga",
        "answer_name": "ดิจิมอน (Digimon)",
        "accept_aliases": "ดิจิมอน, Digimon, ดิจิม่อน, ดิจิตอลมอนสเตอร์, อากูมอน",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/AngewomonCosplay.jpg/1280px-AngewomonCosplay.jpg",
        "hint": "เด็กที่ถูกเลือกข้ามมิติไปยังโลกดิจิทัล จับคู่กับสัตว์ประหลาดแปลงร่างสู้รบ"
    },
    {
        "image_id": "pic_anime_015",
        "category": "Anime & Manga",
        "answer_name": "ยูกิโอ เกมกลคนอัจฉริยะ (Yu-Gi-Oh!)",
        "accept_aliases": "ยูกิโอ, ยูกิ, Yu-Gi-Oh, การ์ดยูกิ, ยูกิโอะ, เกมกลคนอัจฉริยะ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/ba/Yu-Gi-Oh%21_-_Yami_Yugi_%28Cosplay%29.jpg/1280px-Yu-Gi-Oh%21_-_Yami_Yugi_%28Cosplay%29.jpg",
        "hint": "การดวลการ์ดเกมมอนสเตอร์ เวทมนตร์ กับดัก และตัวต่อปริศนาพันปีของฟาโรห์"
    },
    {
        "image_id": "pic_anime_016",
        "category": "Anime & Manga",
        "answer_name": "เดธโน้ต (Death Note)",
        "accept_aliases": "เดธโน้ต, Death Note, เดธโนต, ไลท์, ยมทูตลุค",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/32/Light_Yagami_Cosplay.jpg/1280px-Light_Yagami_Cosplay.jpg",
        "hint": "สมุดมรณะสีดำที่หากเขียนชื่อใครลงไป คนผู้นั้นจะต้องถึงแก่ความตาย"
    },
    {
        "image_id": "pic_anime_017",
        "category": "Anime & Manga",
        "answer_name": "บลีช เทพมรณะ (Bleach)",
        "accept_aliases": "บลีช, Bleach, บลีช เทพมรณะ, เทพมรณะ, อิจิโกะ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/74/Ichigo_kurosaki_cosplay.jpg/1280px-Ichigo_kurosaki_cosplay.jpg",
        "hint": "ยมทูตตัวแทนผมสีส้มที่ถือดาบฟันวิญญาณเล่มยักษ์และต่อสู้กับเหล่าฮอลโลว์"
    },
    {
        "image_id": "pic_anime_018",
        "category": "Anime & Manga",
        "answer_name": "มายฮีโร่ อคาเดเมีย (My Hero Academia)",
        "accept_aliases": "มายฮีโร่ อคาเดเมีย, My Hero Academia, MHA, มายฮีโร่, เดกุ, ออลไมท์",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3d/Cosplay_of_Izuku_Midoriya_from_My_Hero_Academia_at_FanimeCon_2023_%2853055048737%29.jpg/1280px-Cosplay_of_Izuku_Midoriya_from_My_Hero_Academia_at_FanimeCon_2023_%2853055048737%29.jpg",
        "hint": "โลกที่ประชากรส่วนใหญ่มีพลังอัตลักษณ์ และเด็กหนุ่มไร้อัตลักษณ์ที่สืบทอดพลังวันฟอร์ออล"
    },
    {
        "image_id": "pic_anime_019",
        "category": "Anime & Manga",
        "answer_name": "เชนซอว์แมน (Chainsaw Man)",
        "accept_aliases": "เชนซอว์แมน, Chainsaw Man, มนุษย์เลื่อยยนต์, โปชิตะ, เดンジ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d4/Cosplay_of_the_Chainsaw_Man_%28Denji%29_at_Japan_Expo_2022%2C_Day_4_%2852441026829%29.jpg/1280px-Cosplay_of_the_Chainsaw_Man_%28Denji%29_at_Japan_Expo_2022%2C_Day_4_%2852441026829%29.jpg",
        "hint": "ชายหนุ่มที่รวมร่างกับปีศาจเลื่อยยนต์โปชิตะ ดึงเชือกที่อกแล้วหัวกลายเป็นเลื่อยไฟฟ้า"
    },
    {
        "image_id": "pic_anime_020",
        "category": "Anime & Manga",
        "answer_name": "หนูน้อยจอมซ่า มารูโกะจัง (Chibi Maruko-chan)",
        "accept_aliases": "มารูโกะ, มารูโกะจัง, Chibi Maruko-chan, มารุโกะ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/ad/Chibi_Maruko_-_House.jpg/1280px-Chibi_Maruko_-_House.jpg",
        "hint": "เด็กหญิง ป.3 ผมสั้นหน้าม้าเต่อแก้มแดง เสื้อขาวเอี๊ยมแดง และชีวิตครอบครัวแสนอบอุ่น"
    },
    {
        "image_id": "pic_anime_021",
        "category": "Anime & Manga",
        "answer_name": "อินุยาฉะ เทพอสูรจิ้งจอกเงิน (Inuyasha)",
        "accept_aliases": "อินุยาฉะ, Inuyasha, เทพอสูรจิ้งจอกเงิน, ลูกครึ่งอสูร",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b5/Cosplayer_of_Inuyasha_at_FF19_20120204.jpg/1280px-Cosplayer_of_Inuyasha_at_FF19_20120204.jpg",
        "hint": "ครึ่งอสูรจิ้งจอกผมขาวหูสุนัข เสื้อแดง ออกตามหาเศษลูกแก้วสี่วิญญาณร่วมกับคาโงเมะ"
    },
    {
        "image_id": "pic_anime_022",
        "category": "Anime & Manga",
        "answer_name": "เบย์เบลด ศึกลูกข่างสะท้านฟ้า (Beyblade)",
        "accept_aliases": "เบย์เบลด, Beyblade, เบเบลด, ลูกข่างเบย์เบลด, 3 2 1 Go Shoot",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4b/Beyblade_Burst_logo.png/1200px-Beyblade_Burst_logo.png",
        "hint": "การแข่งขันลูกข่างประลองพลังในลานประลอง สัตว์สถิตในลูกข่าง และคำพูดติดปาก 3 2 1 Go Shoot!"
    },
    {
        "image_id": "pic_anime_023",
        "category": "Anime & Manga",
        "answer_name": "กัปตันสึบาสะ (Captain Tsubasa)",
        "accept_aliases": "สึบาสะ, กัปตันสึบาสะ, Captain Tsubasa, เจ้าหนูสิงห์นักเตะ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/01/Captain_Tsubasa_logo.svg/1200px-Captain_Tsubasa_logo.svg.png",
        "hint": "การ์ตูนฟุตบอลระดับตำนาน บอลคือเพื่อน ท่าเตะไดรฟ์ชู้ต และสนามแข่งที่ยาวจนมองไม่เห็นโกล"
    },
    {
        "image_id": "pic_anime_024",
        "category": "Anime & Manga",
        "answer_name": "ฮันเตอร์ x ฮันเตอร์ (Hunter x Hunter)",
        "accept_aliases": "ฮันเตอร์ x ฮันเตอร์, Hunter x Hunter, Hunter Hunter, HxH, กอน ฟรีคส์",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/15/Hunter_x_Hunter_%2820426115633%29.jpg/1280px-Hunter_x_Hunter_%2820426115633%29.jpg",
        "hint": "การเดินทางสอบเป็นฮันเตอร์ของกอน คิรัวร์ คุราปิก้า และการต่อสู้ด้วยพลังเน็น"
    },
    {
        "image_id": "pic_anime_025",
        "category": "Anime & Manga",
        "answer_name": "แขนกลคนแปรธาตุ (Fullmetal Alchemist)",
        "accept_aliases": "แขนกลคนแปรธาตุ, Fullmetal Alchemist, FMA, เอ็ดเวิร์ด เอลริค, แอลเคมิสต์",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a3/Pyrkon_2022_-_Fullmetal_Alchemist.jpg/1280px-Pyrkon_2022_-_Fullmetal_Alchemist.jpg",
        "hint": "สองพี่น้องนักเล่นแร่แปรธาตุที่ฝ่าฝืนกฎชุบชีวิตแม่จนต้องออกตามหาศิลาพิลึกฟื้นฟูร่างกาย"
    },
    {
        "image_id": "pic_anime_026",
        "category": "Anime & Manga",
        "answer_name": "ไฮคิว!! คู่ตบฟ้าประทาน (Haikyu!!)",
        "accept_aliases": "ไฮคิว, Haikyu, Haikyuu, คู่ตบฟ้าประทาน, คาราสึโนะ, ฮินาตะ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b3/Haikyu_logo.svg/1200px-Haikyu_logo.svg.png",
        "hint": "กีฬาและมิตรภาพของชมรมวอลเลย์บอลโรงเรียนคาราสึโนะกับการกระโดดตบลูกบอลเหนือตาข่าย"
    },
    {
        "image_id": "pic_anime_027",
        "category": "Anime & Manga",
        "answer_name": "โตเกียวกูล (Tokyo Ghoul)",
        "accept_aliases": "โตเกียวกูล, Tokyo Ghoul, โตเกียว กูล, คาเนกิ, ผีปอบโตเกียว",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/NYCC_2017_Cosplay_of_Tokyo_Ghoul.jpg/1280px-NYCC_2017_Cosplay_of_Tokyo_Ghoul.jpg",
        "hint": "เด็กหนุ่มที่กลายเป็นสิ่งมีชีวิตครึ่งคนครึ่งกูลกินเนื้อมนุษย์และสวมหน้ากากหนังสีดำพร้อมตาแดง"
    },
    {
        "image_id": "pic_anime_028",
        "category": "Anime & Manga",
        "answer_name": "เซนต์เซย่า (Saint Seiya)",
        "accept_aliases": "เซนต์เซย่า, Saint Seiya, เซย่า, เพกาซัส เซย่า, หมัดดาวตก",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/ab/Cosplay_of_Pegasus_Seiya_at_Asia_Comic_Con_2019.jpg/1280px-Cosplay_of_Pegasus_Seiya_at_Asia_Comic_Con_2019.jpg",
        "hint": "เหล่านักรบแห่งเทพีอาเธน่าสวมชุดเกราะคลอธทองคำและปล่อยพลังเพกาซัสหมัดดาวตก"
    },
    {
        "image_id": "pic_anime_029",
        "category": "Anime & Manga",
        "answer_name": "กินทามะ (Gintama)",
        "accept_aliases": "กินทามะ, Gintama, คุณกิน, ซามูไรกินทามะ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/67/Gintama_Logo.svg/1200px-Gintama_Logo.svg.png",
        "hint": "ซามูไรผมเงินถือดาบไม้กับร้านรับจ้างสารพัดในยุคเอโดะที่ถูกเอเลี่ยนชาวสวรรค์ยึดครอง"
    },
    {
        "image_id": "pic_anime_030",
        "category": "Anime & Manga",
        "answer_name": "วันพันช์แมน (One Punch Man)",
        "accept_aliases": "วันพันช์แมน, One Punch Man, ไซตามะ, ฮีโร่หมัดเดียว, โล้นซ่า",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d7/Cosplayer_of_Saitama%2C_One_Punch-Man_at_CWT41_20151212a.jpg/1280px-Cosplayer_of_Saitama%2C_One_Punch-Man_at_CWT41_20151212a.jpg",
        "hint": "ฮีโร่หัวโล้นในชุดสีเหลืองผ้าคลุมขาวที่ฝึกหนักจนเก่งเกินไป ชกสัตว์ประหลาดหมัดเดียวจอด"
    },

    # ==========================================================================
    # 2. K-Pop & T-Pop Idols (30 items - Mega Famous Groups)
    # ==========================================================================
    {
        "image_id": "pic_kpop_001",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "BLACKPINK (แบล็กพิงก์)",
        "accept_aliases": "BLACKPINK, แบล็กพิงก์, แบล็คพิงค์, Blackpink, BP, 블랙핑크",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4b/Blackpink_logo.svg/1200px-Blackpink_logo.svg.png",
        "hint": "เกิร์ลกรุ๊ป 4 สาวระดับโลก จีซู เจนนี่ โรเซ่ ลิซ่า แท่งไฟค้อนชมพูดำ"
    },
    {
        "image_id": "pic_kpop_002",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "BTS (บังทันโซนยอนดัน)",
        "accept_aliases": "BTS, บีทีเอส, บังทัน, Bangtan Boys, บังทันโซนยอนดัน, 방탄소년단",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/0b/BTS_Logo.svg/1200px-BTS_Logo.svg.png",
        "hint": "บอยกรุ๊ประดับโลก 7 หนุ่ม เพลง Dynamite, Butter และกองทัพแฟนคลับ ARMY"
    },
    {
        "image_id": "pic_kpop_003",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "TWICE (ทไวซ์)",
        "accept_aliases": "TWICE, ทไวซ์, Twice, 트와이스, วันซ์",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b3/Twice_logo.svg/1200px-Twice_logo.svg.png",
        "hint": "เกิร์ลกรุ๊ป 9 สาวสดใสค่าย JYP เจ้าของเพลงฮิต Cheer Up, TT และ What is Love?"
    },
    {
        "image_id": "pic_kpop_004",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "NewJeans (นิวจีนส์)",
        "accept_aliases": "NewJeans, นิวจีนส์, New Jeans, นิวจีน, 뉴진스",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/NewJeans_logo.svg/1200px-NewJeans_logo.svg.png",
        "hint": "เกิร์ลกรุ๊ปแนวเพลง Y2K ฟีเวอร์ เพลง Hype Boy, OMG และสัญลักษณ์กระต่าย"
    },
    {
        "image_id": "pic_kpop_005",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "Girls' Generation (เกิร์ลส์เจเนอเรชัน)",
        "accept_aliases": "Girls' Generation, SNSD, เกิร์ลส์เจเนอเรชัน, โซนยอชิแด, โซชิ, 소녀시대",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/Girls%27_Generation_Logo.svg/1200px-Girls%27_Generation_Logo.svg.png",
        "hint": "เกิร์ลกรุ๊ปแห่งชาติเกาหลี ยุคกางเกงสกินนี่หลากสีกับเพลงระดับตำนาน Gee และ The Boys"
    },
    {
        "image_id": "pic_kpop_006",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "BIGBANG (บิ๊กแบง)",
        "accept_aliases": "BIGBANG, บิ๊กแบง, Big Bang, 빅뱅, วีไอพี",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Big_Bang_logo.svg/1200px-Big_Bang_logo.svg.png",
        "hint": "ราชาแห่งเคป็อปยุคเจนสอง แท่งไฟมงกุฎสีเหลือง เพลง Fantastic Baby และ Bang Bang Bang"
    },
    {
        "image_id": "pic_kpop_007",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "4EVE (โฟร์อีฟ)",
        "accept_aliases": "4EVE, โฟร์อีฟ, โฟอีฟ, 4eve, For Eve, วัดปะหล่ะ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3f/4EVE_logo.png/1200px-4EVE_logo.png",
        "hint": "เกิร์ลกรุ๊ป T-Pop 7 สาวแถวหน้าของเมืองไทย เจ้าของเพลงฮิต 'วัดปะหล่ะ?'"
    },
    {
        "image_id": "pic_kpop_008",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "PROXIE (พร็อกซี)",
        "accept_aliases": "PROXIE, พร็อกซี, พร็อกซี่, Proxie, คนไม่คุย",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9c/Proxie_Logo.png/1200px-Proxie_Logo.png",
        "hint": "บอยแบนด์ T-Pop 6 หนุ่ม เจ้าของเพลงฮิตไวรัล 'คนไม่คุย (Silent Mode)'"
    },
    {
        "image_id": "pic_kpop_009",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "BUS (Because of You I Shine)",
        "accept_aliases": "BUS, บัส, Because of You I Shine, 789, บอยกรุ๊ป BUS",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1e/BUS_because_of_you_i_shine_logo.png/1200px-BUS_because_of_you_i_shine_logo.png",
        "hint": "บอยแบนด์ T-Pop 12 หนุ่มสุดฮอตที่เดบิวต์จากรายการเซอร์ไววัล 789 SURVIVAL"
    },
    {
        "image_id": "pic_kpop_010",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "BNK48 (บีเอ็นเคโฟร์ตีเอต)",
        "accept_aliases": "BNK48, บีเอ็นเค48, บีเอ็นเค, BNK, คุกกี้เสี่ยงทาย",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/53/BNK48_logo.svg/1200px-BNK48_logo.svg.png",
        "hint": "วงไอดอลสาวไทยตระกูล 48 วงแรก ผู้สร้างปรากฏการณ์เพลง 'คุกกี้เสี่ยงทาย'"
    },
    {
        "image_id": "pic_kpop_011",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "GOT7 (ก็อตเซเว่น)",
        "accept_aliases": "GOT7, ก็อตเซเว่น, ก๊อตเซเว่น, Got7, อากาเซ่, แบมแบม, แจ็คสัน หวัง",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/19/GOT7_logo.svg/1200px-GOT7_logo.svg.png",
        "hint": "บอยแบนด์ 7 หนุ่มที่มีแบมแบมและแจ็คสัน หวัง ขวัญใจแฟนคลับชาวไทย 'อากาเซ่'"
    },
    {
        "image_id": "pic_kpop_012",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "EXO (เอ็กโซ)",
        "accept_aliases": "EXO, เอ็กโซ, เอ็กโซแอล, 엑소, Exo",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cd/Exo-logo-vector.svg/1200px-Exo-logo-vector.svg.png",
        "hint": "บอยกรุ๊ปพลังเหนือธรรมชาติจากนอกโลก โลโก้หกเหลี่ยม เพลง Growl และ Monster"
    },
    {
        "image_id": "pic_kpop_013",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "Super Junior (ซูเปอร์จูเนียร์)",
        "accept_aliases": "Super Junior, ซูเปอร์จูเนียร์, ซูจู, SJ, เอลฟ์, Sorry Sorry",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e0/Super_Junior_logo.svg/1200px-Super_Junior_logo.svg.png",
        "hint": "บอยแบนด์เกาหลีระดับตำนานยุคบุกเบิก เจ้าของเพลงชาติเคป็อปถูมือ 'Sorry, Sorry'"
    },
    {
        "image_id": "pic_kpop_014",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "2NE1 (ทูเอนี่วัน)",
        "accept_aliases": "2NE1, ทูเอนี่วัน, ทูเอนีวัน, ซีแอล, แบล็คแจ็ค, I Am the Best",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/91/2NE1_logo.svg/1200px-2NE1_logo.svg.png",
        "hint": "เกิร์ลกรุ๊ปสายเกิร์ลครัชตัวแม่แห่งค่าย YG นำโดยซีแอล เจ้าของเพลง 'I Am the Best'"
    },
    {
        "image_id": "pic_kpop_015",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "Red Velvet (เรดเวลเวต)",
        "accept_aliases": "Red Velvet, เรดเวลเวต, เรดเวลเวท, รวว, Psycho",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Red_Velvet_wordmark.svg/1200px-Red_Velvet_wordmark.svg.png",
        "hint": "5 สาวเกิร์ลกรุ๊ปค่าย SM เจ้าของคอนเซปต์สดใสปนลึกลับ เพลงฮิต Psycho และ Red Flavor"
    },
    {
        "image_id": "pic_kpop_016",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "aespa (เอสปา)",
        "accept_aliases": "aespa, เอสปา, เอสป้า, æspa, 에스파, มาย",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c5/Aespa_Logo.svg/1200px-Aespa_Logo.svg.png",
        "hint": "เกิร์ลกรุ๊ปคอนเซปต์โลกเสมือนจริงและอวตาร ae ท่าเต้นหักข้อมือ Next Level และ Supernova"
    },
    {
        "image_id": "pic_kpop_017",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "BABYMONSTER (เบบี้มอนสเตอร์)",
        "accept_aliases": "BABYMONSTER, เบบี้มอนสเตอร์, เบม่อน, Babymonster, ชิกิต้า, ภริตา",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/BabyMonster_logo.svg/1200px-BabyMonster_logo.svg.png",
        "hint": "เกิร์ลกรุ๊ปน้องใหม่พลังล้นแห่งค่าย YG มีสมาชิกคนไทยสุดเก่ง ชิกิต้า และ ภริตา"
    },
    {
        "image_id": "pic_kpop_018",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "SEVENTEEN (เซเว่นทีน)",
        "accept_aliases": "SEVENTEEN, เซเว่นทีน, SVT, กะรัต, 세븐틴",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f6/Seventeen_Logo.svg/1200px-Seventeen_Logo.svg.png",
        "hint": "บอยแบนด์ 13 คน 3 ยูนิต ขึ้นชื่อเรื่องท่าเต้นพร้อมเพรียงระดับองศาเป๊ะ เพลง Super"
    },
    {
        "image_id": "pic_kpop_019",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "Stray Kids (สเตรย์คิดส์)",
        "accept_aliases": "Stray Kids, สเตรย์คิดส์, SKZ, สเตย์, 스트레이 키즈",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7b/Stray_Kids_Logo.svg/1200px-Stray_Kids_Logo.svg.png",
        "hint": "บอยกรุ๊ปที่โปรดิวซ์เพลงเองสไตล์ดุดัน เจ้าของเพลง God's Menu และ Maniac"
    },
    {
        "image_id": "pic_kpop_020",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "ITZY (อิทจี)",
        "accept_aliases": "ITZY, อิทจี, อิดจี, มิดจี, Dalla Dalla, Wannabe",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/ab/Itzy_logo.svg/1200px-Itzy_logo.svg.png",
        "hint": "เกิร์ลกรุ๊ปสายแดนซ์ทรงพลัง ท่าเต้นโยกไหล่ระดับไวรัลในเพลง WANNABE"
    },
    {
        "image_id": "pic_kpop_021",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "PiXXiE (พิกซี่)",
        "accept_aliases": "PiXXiE, พิกซี่, Pixxie, มูเตลู, สามสาวพิกซี่",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d7/PiXXiE_Logo.png/1200px-PiXXiE_Logo.png",
        "hint": "สามสาว T-Pop เกิร์ลกรุ๊ปเสียงหวานค่าย LIT Entertainment เพลงฮิต 'มูเตลู'"
    },
    {
        "image_id": "pic_kpop_022",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "ATLAS (แอทลาส)",
        "accept_aliases": "ATLAS, แอทลาส, Atlas, แอทลัส",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/69/ATLAS_official_logo.png/1200px-ATLAS_official_logo.png",
        "hint": "บอยแบนด์ 7 หนุ่มเปี่ยมพลังแห่งค่าย XOXO Entertainment เพลง 'MAYDAY MAYDAY'"
    },
    {
        "image_id": "pic_kpop_023",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "PERSES (เพอร์เซส)",
        "accept_aliases": "PERSES, เพอร์เซส, Perses, เพอร์ซิส",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b2/PERSES_logo.png/1200px-PERSES_logo.png",
        "hint": "บอยกรุ๊ป 5 หนุ่ม T-Pop ทักษะการเต้นระดับดุดันคมกริบ ค่าย G'NEST เพลง 'MY TIME'"
    },
    {
        "image_id": "pic_kpop_024",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "LYKN (ไลแคน)",
        "accept_aliases": "LYKN, ไลแคน, Lykn, หมาป่า LYKN",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1a/LYKN_logo.png/1200px-LYKN_logo.png",
        "hint": "บอยกรุ๊ป 5 หนุ่มสายเพอร์ฟอร์มสุดเท่จากรายการ Project Alpha ค่าย Riser Music"
    },
    {
        "image_id": "pic_kpop_025",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "DICE (ไดซ์)",
        "accept_aliases": "DICE, ไดซ์, Dice, 789 DICE",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/75/DICE_sonray_logo.png/1200px-DICE_sonray_logo.png",
        "hint": "บอยกรุ๊ป 10 หนุ่มน้องใหม่สุดสดใสจากสังกัด Sonray Music เพลง 'Mona Lisa'"
    },
    {
        "image_id": "pic_kpop_026",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "NCT (เอ็นซีที)",
        "accept_aliases": "NCT, เอ็นซีที, NCT 127, NCT DREAM, WayV, 엔시티",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/91/NCT_Logo.svg/1200px-NCT_Logo.svg.png",
        "hint": "บอยแบนด์ระบบสมาชิกไม่จำกัดจำนวน ยูนิตย่อย 127, Dream แท่งไฟลูกบาศก์เขียวนีออน"
    },
    {
        "image_id": "pic_kpop_027",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "IVE (ไอฟ์)",
        "accept_aliases": "IVE, ไอฟ์, Ive, วอนยอง, Love Dive, After Like",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b8/IVE_logo.svg/1200px-IVE_logo.svg.png",
        "hint": "เกิร์ลกรุ๊ป 6 สาวเจ้าเสน่ห์ นำโดยจางวอนยอง เจ้าของเพลงฮิตกวาดแดซัง LOVE DIVE"
    },
    {
        "image_id": "pic_kpop_028",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "LE SSERAFIM (เลอเซราฟิม)",
        "accept_aliases": "LE SSERAFIM, เลอเซราฟิม, เลสเซราฟิม, Le Sserafim, ฟิมมี่, Antifragile",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/be/LE_SSERAFIM_logo.svg/1200px-LE_SSERAFIM_logo.svg.png",
        "hint": "เกิร์ลกรุ๊ป 5 สาวกล้ามเนื้อแข็งแรงไร้ความกลัว เจ้าของเพลงฮิต ANTIFRAGILE และ EASY"
    },
    {
        "image_id": "pic_kpop_029",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "Wonder Girls (วันเดอร์เกิร์ลส์)",
        "accept_aliases": "Wonder Girls, วันเดอร์เกิร์ลส์, วันเดอร์เกิลส์, Nobody",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/92/Wonder_Girls_logo.svg/1200px-Wonder_Girls_logo.svg.png",
        "hint": "เกิร์ลกรุ๊ปเกาหลียุคบุกเบิก เจ้าของท่าเต้นชี้มือและเพลงที่ร้องกันได้ทั่วบ้านทั่วเมือง 'Nobody'"
    },
    {
        "image_id": "pic_kpop_030",
        "category": "K-Pop & T-Pop Idols",
        "answer_name": "2PM (ทูพีเอ็ม)",
        "accept_aliases": "2PM, ทูพีเอ็ม, นิชคุณ, ไอดอลสัตว์ป่า, Heartbeat",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/53/2PM_logo.png/1200px-2PM_logo.png",
        "hint": "บอยแบนด์ไอดอลสัตว์ป่าค่าย JYP ที่มีสมาชิกสัญชาติไทย นิชคุณ และเพลงฮิต Heartbeat"
    },

    # ==========================================================================
    # 3. Thai Celebs & Artists (30 items - Household Legends & Stars)
    # ==========================================================================
    {
        "image_id": "pic_celeb_001",
        "category": "Thai Celebs & Artists",
        "answer_name": "ลิซ่า (Lisa)",
        "accept_aliases": "ลิซ่า, Lisa, ลลิษา, Lalisa, ลลิษา มโนบาล, Lisa Blackpink",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/Blackpink_Lisa_at_Coachella_2023.jpg/800px-Blackpink_Lisa_at_Coachella_2023.jpg",
        "hint": "ศิลปินสาวชาวไทยซูเปอร์สตาร์ระดับโลก สมาชิกวง BLACKPINK เจ้าของเพลง Rockstar"
    },
    {
        "image_id": "pic_celeb_002",
        "category": "Thai Celebs & Artists",
        "answer_name": "ณเดชน์ คูกิมิยะ (Nadech)",
        "accept_aliases": "ณเดชน์, ณเดชน์ คูกิมิยะ, แบร์รี่, Nadech, Nadech Kugimiya",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f6/Nadech_Kugimiya_2023.jpg/800px-Nadech_Kugimiya_2023.jpg",
        "hint": "พระเอกเบอร์หนึ่งช่อง 3 เจ้าของบทพี่ยักษ์ถือปืนลูกซองล่าผีในหนัง ธี่หยด"
    },
    {
        "image_id": "pic_celeb_003",
        "category": "Thai Celebs & Artists",
        "answer_name": "ญาญ่า อุรัสยา (Yaya)",
        "accept_aliases": "ญาญ่า, ญาญ่า อุรัสยา, อุรัสยา เสปอร์บันด์, Yaya, Urassaya",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9f/Urassaya_Sperbund_2022.jpg/800px-Urassaya_Sperbund_2022.jpg",
        "hint": "นางเอกแถวหน้าขวัญใจคนไทย หวานใจณเดชน์ ผลงานละคร กลิ่นกาสะลอง และหนึ่งในทรวง"
    },
    {
        "image_id": "pic_celeb_004",
        "category": "Thai Celebs & Artists",
        "answer_name": "เบลล่า ราณี (Bella Ranee)",
        "accept_aliases": "เบลล่า, เบลล่า ราณี, ราณี แคมเปน, Bella, Bella Ranee, แม่หญิงการะเกด",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/20/Ranee_Campen_2022.jpg/800px-Ranee_Campen_2022.jpg",
        "hint": "นางเอกแม่หญิงการะเกดและพุดตาน ผู้สร้างกระแสฟีเวอร์จากละคร บุพเพสันนิวาส"
    },
    {
        "image_id": "pic_celeb_005",
        "category": "Thai Celebs & Artists",
        "answer_name": "เบิร์ด ธงไชย (Bird Thongchai)",
        "accept_aliases": "เบิร์ด ธงไชย, พี่เบิร์ด, Bird Thongchai, ธงไชย แมคอินไตย์, เบิร์ด",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b5/Bird_Thongchai_McIntyre.jpg/800px-Bird_Thongchai_McIntyre.jpg",
        "hint": "ซูเปอร์สตาร์ตลอดกาลแห่งเมืองไทย เจ้าของเพลงฮิต 'คู่กัด', 'บูมเมอแรง' และ 'แฟนจ๋า'"
    },
    {
        "image_id": "pic_celeb_006",
        "category": "Thai Celebs & Artists",
        "answer_name": "อั้ม พัชราภา (Aum)",
        "accept_aliases": "อั้ม, อั้ม พัชราภา, Aum Patchrapa, พัชราภา ไชยเชื้อ, อั้ม พัชราภา ไชยเชื้อ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/90/Patchrapa_Chaichua_2018.jpg/800px-Patchrapa_Chaichua_2018.jpg",
        "hint": "ซูเปอร์สตาร์ตัวแม่เบอร์ 1 ของวงการบันเทิงไทย ละคร โซ่เสน่หา และ เพลิงพระนาง"
    },
    {
        "image_id": "pic_celeb_007",
        "category": "Thai Celebs & Artists",
        "answer_name": "หนุ่ม กรรชัย (Kanchai)",
        "accept_aliases": "หนุ่ม กรรชัย, กรรชัย กำเนิดพลอย, หนุ่ม, พี่หนุ่ม, โหนกระแส",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1d/Kanchai_Kamnerdploy_2023.jpg/800px-Kanchai_Kamnerdploy_2023.jpg",
        "hint": "พิธีกรรายการข่าวดังอันดับหนึ่ง 'โหนกระแส' พร้อมคำพูดติดปาก 'อย่าเพิ่งพูดแทรกนะครับ'"
    },
    {
        "image_id": "pic_celeb_008",
        "category": "Thai Celebs & Artists",
        "answer_name": "หม่ำ จ๊กมก (Mum Jokmok)",
        "accept_aliases": "หม่ำ, หม่ำ จ๊กมก, เพ็ชรทาย วงษ์คำเหลา, พี่หม่ำ, บอดี้การ์ดหน้าเหลี่ยม, แก๊งสามช่า",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5c/Petchtai_Wongkamlao.jpg/800px-Petchtai_Wongkamlao.jpg",
        "hint": "ตลกซูเปอร์สตาร์เบอร์ 1 ของไทย หัวหน้าแก๊งสามช่า หนัง บอดี้การ์ดหน้าเหลี่ยม และ แหยม ยโสธร"
    },
    {
        "image_id": "pic_celeb_009",
        "category": "Thai Celebs & Artists",
        "answer_name": "เท่ง เถิดเทิง (Teng Terdterng)",
        "accept_aliases": "เท่ง, เท่ง เถิดเทิง, พงษ์ศักดิ์ พงษ์สุวรรณ, พี่เท่ง, แก๊งสามช่า, กินตับ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f0/Teng_Terdterng.jpg/800px-Teng_Terdterng.jpg",
        "hint": "ตลกแก๊งสามช่าระดับตำนาน เจ้าของเพลงฮิต 'กินตับ' และมุกตลกเปิดอกชิงร้อยชิงล้าน"
    },
    {
        "image_id": "pic_celeb_010",
        "category": "Thai Celebs & Artists",
        "answer_name": "โหน่ง ชะชะช่า (Nong Chachacha)",
        "accept_aliases": "โหน่ง, โหน่ง ชะชะช่า, ชูศักดิ์ เอี่ยมสุข, พี่โหน่ง, บะหมี่โหน่ง, แก๊งสามช่า",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4b/Nong_Chachacha.jpg/800px-Nong_Chachacha.jpg",
        "hint": "ตลกหุ่นท้วมหัวโล้นอารมณ์ดี สมาชิกแก๊งสามช่า เจ้าของร้านบะหมี่โหน่ง ชะชะช่า"
    },
    {
        "image_id": "pic_celeb_011",
        "category": "Thai Celebs & Artists",
        "answer_name": "ตูน บอดี้สแลม (Toon Bodyslam)",
        "accept_aliases": "ตูน, ตูน บอดี้สแลม, พี่ตูน, อาทิวราห์ คงมาลัย, บอดี้สแลม, ก้าวคนละก้าว",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/Artiwara_Kongmalai_2018.jpg/800px-Artiwara_Kongmalai_2018.jpg",
        "hint": "ร็อกเกอร์ขวัญใจคนไทยทั้งประเทศ วงบอดี้สแลม และโครงการวิ่งระดมทุน 'ก้าวคนละก้าว'"
    },
    {
        "image_id": "pic_celeb_012",
        "category": "Thai Celebs & Artists",
        "answer_name": "โน้ต อุดม แต้พานิช (Udom Taepanich)",
        "accept_aliases": "โน้ต อุดม, โน้ต, อุดม แต้พานิช, พี่โน้ต, เดี่ยวไมโครโฟน, เดี่ยว",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4c/Udom_Taepanich.jpg/800px-Udom_Taepanich.jpg",
        "hint": "เจ้าพ่อเดี่ยวไมโครโฟนของเมืองไทย ยืนพูดตลกสะท้อนสังคมคนเดียวบนเวทีหลายชั่วโมง"
    },
    {
        "image_id": "pic_celeb_013",
        "category": "Thai Celebs & Artists",
        "answer_name": "น้าค่อม ชวนชื่น (Kom Chauncheun)",
        "accept_aliases": "น้าค่อม, น้าค่อม ชวนชื่น, อาคม ปรีดากุล, ค่อม ชวนชื่น, ไอ้สอง",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/02/Kom_Chauncheun.jpg/800px-Kom_Chauncheun.jpg",
        "hint": "ตลกระดับตำนานผู้ล่วงลับที่คนไทยรักที่สุด เจ้าของคำด่าที่ฟังแล้วอบอุ่นหัวใจและเสียงหัวเราะ"
    },
    {
        "image_id": "pic_celeb_014",
        "category": "Thai Celebs & Artists",
        "answer_name": "สรยุทธ สุทัศนะจินดา (Sorrayuth)",
        "accept_aliases": "สรยุทธ, สรยุทธ สุทัศนะจินดา, พี่ยุทธ, เรื่องเล่าเช้านี้, กรรมกรข่าว",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b3/Sorrayuth_Suthassanachinda.jpg/800px-Sorrayuth_Suthassanachinda.jpg",
        "hint": "ผู้ประกาศข่าวอันดับหนึ่งของเมืองไทย รายการเรื่องเล่าเช้านี้ ฉายากรรมกรข่าว"
    },
    {
        "image_id": "pic_celeb_015",
        "category": "Thai Celebs & Artists",
        "answer_name": "ชมพู่ อารยา (Chompoo)",
        "accept_aliases": "ชมพู่, ชมพู่ อารยา, Araya A. Hargate, Chompoo Araya, แม่ชม",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/41/Chompoo_Araya_Cannes_2019.jpg/800px-Chompoo_Araya_Cannes_2019.jpg",
        "hint": "แฟชั่นนิสต้าตัวแม่บนพรมแดงเทศกาลหนังเมืองคานส์ คุณแม่ของสายฟ้า พายุ และแอบิเกล"
    },
    {
        "image_id": "pic_celeb_016",
        "category": "Thai Celebs & Artists",
        "answer_name": "มาริโอ้ เมาเร่อ (Mario)",
        "accept_aliases": "มาริโอ้, มาริโอ้ เมาเร่อ, Mario Maurer, พี่โชน, พี่มาก",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5f/Mario_Maurer_2019.jpg/800px-Mario_Maurer_2019.jpg",
        "hint": "พระเอกหนุ่มลูกครึ่งสุดหล่อ พี่โชนจาก สิ่งเล็กเล็กที่เรียกว่า...รัก และ พี่มาก..พระโขนง"
    },
    {
        "image_id": "pic_celeb_017",
        "category": "Thai Celebs & Artists",
        "answer_name": "ไบรท์ วชิรวิชญ์ (Bright)",
        "accept_aliases": "ไบรท์, ไบรท์ วชิรวิชญ์, Bright, Bright Vachirawit, สารวัตร",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/36/Bright_Vachirawit_Met_Gala_2024.jpg/800px-Bright_Vachirawit_Met_Gala_2024.jpg",
        "hint": "นักแสดงและนักร้องหนุ่มสุดฮอตระดับโกลบอล แจ้งเกิดจากซีรีส์ เพราะเราคู่กัน (2gether)"
    },
    {
        "image_id": "pic_celeb_018",
        "category": "Thai Celebs & Artists",
        "answer_name": "วิน เมธวิน (Win)",
        "accept_aliases": "วิน, วิน เมธวิน, Win, Win Metawin, ไทน์",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e8/Win_Metawin_Prada_2023.jpg/800px-Win_Metawin_Prada_2023.jpg",
        "hint": "นักแสดงหนุ่มหน้าหวาน แบรนด์แอมบาสเดอร์ระดับโลก คู่ขวัญของไบรท์ วชิรวิชญ์"
    },
    {
        "image_id": "pic_celeb_019",
        "category": "Thai Celebs & Artists",
        "answer_name": "นนท์ ธนนท์ (Nont Tanont)",
        "accept_aliases": "นนท์ ธนนท์, นนท์, Nont Tanont, ธนนท์ จำเริญ, หน้ากากเป็ดน้อย",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Nont_Tanont_2022.jpg/800px-Nont_Tanont_2022.jpg",
        "hint": "นักร้องหนุ่มสายฮาขวัญใจมหาชน แชมป์ The Voice ซีซั่น 1 เพลง 'โต๊ะริม' และ 'พิง'"
    },
    {
        "image_id": "pic_celeb_020",
        "category": "Thai Celebs & Artists",
        "answer_name": "เจฟ ซาเตอร์ (Jeff Satur)",
        "accept_aliases": "เจฟ, เจฟ ซาเตอร์, Jeff Satur, Jeff, คุณวันเสาร์",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/Jeff_Satur_2023.jpg/800px-Jeff_Satur_2023.jpg",
        "hint": "ศิลปินหนุ่มเสียงสวรรค์ทรงเสน่ห์ เจ้าของเพลงฮิต 'ซ่อน(ไม่)หา' และ 'ลืมไปแล้วว่าลืมยังไง'"
    },
    {
        "image_id": "pic_celeb_021",
        "category": "Thai Celebs & Artists",
        "answer_name": "โบกี้ไลออน (BOWKYLION)",
        "accept_aliases": "โบกี้ไลออน, โบกี้ไลอ้อน, Bowkylion, โบกี้, พิชญ์สินี วีระสุทธิมาศ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Bowkylion_2023.jpg/800px-Bowkylion_2023.jpg",
        "hint": "นักร้องสาวเสียงเอกลักษณ์ เจ้าแม่แฟชั่น เจ้าของเพลงฮิต 'วาดไว้' และ 'บานปลาย'"
    },
    {
        "image_id": "pic_celeb_022",
        "category": "Thai Celebs & Artists",
        "answer_name": "บิวกิ้น พุฒิพงศ์ (Billkin)",
        "accept_aliases": "บิวกิ้น, บิวกิ้น พุฒิพงศ์, Billkin, พุฒิพงศ์ อัสสรัตนกุล, พระเอกหลานม่า",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7b/Billkin_Putthipong_2024.jpg/800px-Billkin_Putthipong_2024.jpg",
        "hint": "นักร้องและนักแสดงหนุ่มเสียงนุ่ม พระเอกภาพยนตร์ร้อยล้าน หลานม่า เพลง 'ชอบตัวเองตอนอยู่กับเธอ'"
    },
    {
        "image_id": "pic_celeb_023",
        "category": "Thai Celebs & Artists",
        "answer_name": "พีพี กฤษฏ์ (PP Krit)",
        "accept_aliases": "พีพี, พีพี กฤษฏ์, PP Krit, กฤษฏ์ อำนวยเดชกร, ไฟร์บอย",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/PP_Krit_Amnuaydechkorn_2023.jpg/800px-PP_Krit_Amnuaydechkorn_2023.jpg",
        "hint": "ศิลปินและไอคอนแฟชั่นตัวแม่ เจ้าของเพลงแดนซ์สุดฮิต 'Fire Boy' และ 'ลังเล'"
    },
    {
        "image_id": "pic_celeb_024",
        "category": "Thai Celebs & Artists",
        "answer_name": "ปาล์มมี่ (Palmy)",
        "accept_aliases": "ปาล์มมี่, Palmy, อีฟ ปานเจริญ, มี่",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d4/Palmy_Eve_Pancharoen.jpg/800px-Palmy_Eve_Pancharoen.jpg",
        "hint": "นักร้องสาวสายติสต์เท้าเปล่าบนเวทีคอนเสิร์ต เจ้าของเพลงฮิต 'ซ่อนกลิ่น' และ 'อยากร้องดังดัง'"
    },
    {
        "image_id": "pic_celeb_025",
        "category": "Thai Celebs & Artists",
        "answer_name": "ซันนี่ สุวรรณเมธานนท์ (Sunny)",
        "accept_aliases": "ซันนี่, ซันนี่ สุวรรณเมธานนท์, Sunny, Sunny Suwanmethanont",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Sunny_Suwanmethanont_2019.jpg/800px-Sunny_Suwanmethanont_2019.jpg",
        "hint": "พระเอกหนุ่มมาดกวนสายฮาประจำค่าย GDH หนัง ไอฟาย..แต๊งกิ้ว..เลิฟยู้ และ น้อง.พี่.ที่รัก"
    },
    {
        "image_id": "pic_celeb_026",
        "category": "Thai Celebs & Artists",
        "answer_name": "ก้อง ห้วยไร่ (Kong Huayrai)",
        "accept_aliases": "ก้อง ห้วยไร่, ก้อง, Kong Huayrai, อัครเดช ยอดจำปา",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/91/Kong_Huayrai_2023.jpg/800px-Kong_Huayrai_2023.jpg",
        "hint": "ศิลปินลูกทุ่งอินดี้สายฮา เจ้าของเพลง 'ไสว่าสิบ่ถิ่มกัน' และของฝากหน้าเวทีสุดแปลกประหลาด"
    },
    {
        "image_id": "pic_celeb_027",
        "category": "Thai Celebs & Artists",
        "answer_name": "มิลลิ (MILLI)",
        "accept_aliases": "มิลลิ, MILLI, ดนุภา คณาธีรกุล, Milli, นวย",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5f/MILLI_Coachella_2022.jpg/800px-MILLI_Coachella_2022.jpg",
        "hint": "แร็ปเปอร์สาวไทยสุดจี๊ดที่ขึ้นเวทีระดับโลก Coachella โชว์กินข้าวเหนียวมะม่วงกลางเวที"
    },
    {
        "image_id": "pic_celeb_028",
        "category": "Thai Celebs & Artists",
        "answer_name": "น้าเน็ก (Na Nek)",
        "accept_aliases": "น้าเน็ก, เกตุเสพย์สวัสดิ์ ปาลกะวงศ์ ณ อยุธยา, น้าเนก, อย่าหาว่าน้าสอน",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Na_Nek_2022.jpg/800px-Na_Nek_2022.jpg",
        "hint": "พิธีกรฝีปากกล้าใส่หมวกแว่นตาดำ เจ้าของรายการตอบปัญหาชีวิต 'อย่าหาว่าน้าสอน'"
    },
    {
        "image_id": "pic_celeb_029",
        "category": "Thai Celebs & Artists",
        "answer_name": "เป๊ก ผลิตโชค (Peck Palitchoke)",
        "accept_aliases": "เป๊ก ผลิตโชค, เป๊ก, Peck Palitchoke, หน้ากากจิงโจ้, นุช",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/36/Peck_Palitchoke_2018.jpg/800px-Peck_Palitchoke_2018.jpg",
        "hint": "นักร้องหนุ่มเสียงใส หน้ากากจิงโจ้แห่ง The Mask Singer ขวัญใจกลุ่มแฟนคลับ 'นุช'"
    },
    {
        "image_id": "pic_celeb_030",
        "category": "Thai Celebs & Artists",
        "answer_name": "จินตหรา พูนลาภ (Jintara Poonlarp)",
        "accept_aliases": "จินตหรา, จินตหรา พูนลาภ, พี่จิน, เต่างอย, สาวเสียงพิณ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e4/Jintara_Poonlarp_2019.jpg/800px-Jintara_Poonlarp_2019.jpg",
        "hint": "นักร้องลูกทุ่งหมอลำสาวเสียงพิณ เอกลักษณ์ผมม้าสั้นเต่อตลอดกาล เจ้าของเพลงฮิต 'เต่างอย'"
    },

    # ==========================================================================
    # 4. Movies & Series (30 items - Blockbusters & Cultural Hits)
    # ==========================================================================
    {
        "image_id": "pic_movie_001",
        "category": "Movies & Series",
        "answer_name": "แฮร์รี่ พอตเตอร์ (Harry Potter)",
        "accept_aliases": "แฮร์รี่ พอตเตอร์, แฮรี่ พอตเตอร์, Harry Potter, แฮร์รี่, แฮรี่",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4d/Studio_model_of_Hogwarts_at_Leavesden_Studios.jpg/1280px-Studio_model_of_Hogwarts_at_Leavesden_Studios.jpg",
        "hint": "เด็กชายผู้รอดชีวิต ไม้กายสิทธิ์ แผลเป็นรูปสายฟ้า และโรงเรียนเวทมนตร์ฮอกวอตส์"
    },
    {
        "image_id": "pic_movie_002",
        "category": "Movies & Series",
        "answer_name": "ไททานิค (Titanic)",
        "accept_aliases": "ไททานิค, Titanic, ไททานิก, แจ็คกับโรส",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/fd/RMS_Titanic_3.jpg/800px-RMS_Titanic_3.jpg",
        "hint": "โศกนาฏกรรมเรือเดินสมุทรยักษ์ชนภูเขาน้ำแข็ง และฉากรักกางแขนที่หัวเรือของแจ็คกับโรส"
    },
    {
        "image_id": "pic_movie_003",
        "category": "Movies & Series",
        "answer_name": "สตาร์ วอร์ส (Star Wars)",
        "accept_aliases": "สตาร์ วอร์ส, Star Wars, สตาร์วอร์, สตาร์วอร์ส, เจได, ดาร์ธเวเดอร์",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3b/Stormtrooper_cosplay_-_2018_Atlanta_Comic_Con.jpg/1280px-Stormtrooper_cosplay_-_2018_Atlanta_Comic_Con.jpg",
        "hint": "สงครามอวกาศข้ามจักรวาล ดาบเลเซอร์ไลท์เซเบอร์ อัศวินเจได และซิธลอร์ด ดาร์ธ เวเดอร์"
    },
    {
        "image_id": "pic_movie_004",
        "category": "Movies & Series",
        "answer_name": "อเวนเจอร์ส (The Avengers)",
        "accept_aliases": "อเวนเจอร์ส, The Avengers, Avengers, อเวนเจอร์, เอนด์เกม, มาร์เวล",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/0c/Avengers_logo.svg/1200px-Avengers_logo.svg.png",
        "hint": "การรวมตัวของซูเปอร์ฮีโร่มาร์เวล ไอรอนแมน กัปตันอเมริกา ต่อกรกับธานอสและถุงมืออัญมณี"
    },
    {
        "image_id": "pic_movie_005",
        "category": "Movies & Series",
        "answer_name": "สไปเดอร์-แมน (Spider-Man)",
        "accept_aliases": "สไปเดอร์แมน, สไปเดอร์-แมน, Spider-Man, Spiderman, ปีเตอร์ ปาร์คเกอร์, ไอ้แมงมุม",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Spider-Man.jpg/800px-Spider-Man.jpg",
        "hint": "ไอ้แมงมุม ปีเตอร์ ปาร์คเกอร์ ผู้มีพลังพ่นใยไต่ตึก 'พลังอันยิ่งใหญ่มาพร้อมความรับผิดชอบอันใหญ่ยิ่ง'"
    },
    {
        "image_id": "pic_movie_006",
        "category": "Movies & Series",
        "answer_name": "บุพเพสันนิวาส (Love Destiny)",
        "accept_aliases": "บุพเพสันนิวาส, Love Destiny, บุพเพ, แม่หญิงการะเกด, พี่หมื่น, ออเจ้า",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7b/Love_Destiny_Thai_drama.jpg/800px-Love_Destiny_Thai_drama.jpg",
        "hint": "ละครย้อนยุคกรุงศรีอยุธยาฟีเวอร์ ออเจ้า มะม่วงน้ำปลาหวาน และมนต์กฤษณะกาลี"
    },
    {
        "image_id": "pic_movie_007",
        "category": "Movies & Series",
        "answer_name": "พี่มาก..พระโขนง (Pee Mak)",
        "accept_aliases": "พี่มากพระโขนง, พี่มาก..พระโขนง, พี่มาก, Pee Mak, นางนาก",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9f/Pee_Mak_poster.jpg/800px-Pee_Mak_poster.jpg",
        "hint": "หนังตลกสยองขวัญพันล้านเรื่องแรกของไทย นากจ้ะพี่มากจ้ะ กับแก๊งเพื่อนสี่คนฟันดำ"
    },
    {
        "image_id": "pic_movie_008",
        "category": "Movies & Series",
        "answer_name": "หลานม่า (How to Make Millions Before Grandma Dies)",
        "accept_aliases": "หลานม่า, How to Make Millions Before Grandma Dies, หลานม่า GDH, Lahn Mah",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/ab/How_to_Make_Millions_Before_Grandma_Dies_poster.jpg/800px-How_to_Make_Millions_Before_Grandma_Dies_poster.jpg",
        "hint": "ภาพยนตร์ครอบครัวเรียกน้ำตาของหลานชายที่มาดูแลอาม่าช่วงบั้นปลายชีวิตเพื่อหวังมรดก"
    },
    {
        "image_id": "pic_movie_009",
        "category": "Movies & Series",
        "answer_name": "ธี่หยด (Death Whisperer)",
        "accept_aliases": "ธี่หยด, Death Whisperer, ผีธี่หยด, พี่ยักษ์ธี่หยด",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5c/Tee_Yod_film_poster.jpg/800px-Tee_Yod_film_poster.jpg",
        "hint": "ภาพยนตร์สยองขวัญจากเรื่องเล่าสุดหลอน เสียงแว่วประหลาด 'ธี่หยด...' ยามค่ำคืนในป่าดงพญาเย็น"
    },
    {
        "image_id": "pic_movie_010",
        "category": "Movies & Series",
        "answer_name": "สควิดเกม เล่นลุ้นตาย (Squid Game)",
        "accept_aliases": "สควิดเกม, Squid Game, สควิดเกมส์, โอจิงอเกม, ยองฮี",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/86/Mu%C3%B1eca_Young-hee%2C_El_juego_de_Calamar_A74000620250204.jpg/1280px-Mu%C3%B1eca_Young-hee%2C_El_juego_de_Calamar_A74000620250204.jpg",
        "hint": "ซีรีส์เกาหลีเล่นเกมวัยเด็กเดิมพันด้วยชีวิตชิงเงินรางวัล 4.56 หมื่นล้านวอน ตุ๊กตายองฮี"
    },
    {
        "image_id": "pic_movie_011",
        "category": "Movies & Series",
        "answer_name": "อวตาร (Avatar)",
        "accept_aliases": "อวตาร, Avatar, อวตาร 2, เจมส์ คาเมรอน, ชาวนาวี",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/54/Avatar_logo.svg/1200px-Avatar_logo.svg.png",
        "hint": "การผจญภัยบนดวงดาวแพนดอร่าของชนเผ่าสิ่งมีชีวิตตัวสีฟ้าชาวนาวีและต้นไม้แห่งวิญญาณ"
    },
    {
        "image_id": "pic_movie_012",
        "category": "Movies & Series",
        "answer_name": "จูราสสิค พาร์ค (Jurassic Park)",
        "accept_aliases": "จูราสสิค พาร์ค, Jurassic Park, จูราสสิค เวิลด์, ไดโนเสาร์, ทีเร็กซ์",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6f/T-Rex_maquette_from_Jurassic_Park_%285418588087%29.jpg/1280px-T-Rex_maquette_from_Jurassic_Park_%285418588087%29.jpg",
        "hint": "สวนสนุกเพาะพันธุ์ไดโนเสาร์จากดีเอ็นเอในยุงอำพัน ทีเร็กซ์และเวโลซีแรปเตอร์หลุดกรง"
    },
    {
        "image_id": "pic_movie_013",
        "category": "Movies & Series",
        "answer_name": "ฟาสต์ แอนด์ ฟิวเรียส (Fast & Furious)",
        "accept_aliases": "Fast & Furious, ฟาสต์ แอนด์ ฟิวเรียส, เร็วแรงทะลุนรก, ฟาส, ดอม ทอเร็ตโต, ฟาสต์",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/94/Dodge_Charger_1969_%40_Hockenheim.jpg/1280px-Dodge_Charger_1969_%40_Hockenheim.jpg",
        "hint": "ภาพยนตร์แอ็กชันแข่งรถซิ่งทะลุไมล์ วิน ดีเซล กับคติประจำใจ 'เพราะเราคือครอบครัว (Family)'"
    },
    {
        "image_id": "pic_movie_014",
        "category": "Movies & Series",
        "answer_name": "แฟนฉัน (My Girl)",
        "accept_aliases": "แฟนฉัน, My Girl, หนังแฟนฉัน, เจี๊ยบกับน้อยหน่า, ตัดหนังยาง",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Fan_Chan_poster.jpg/800px-Fan_Chan_poster.jpg",
        "hint": "ภาพยนตร์ไทยย้อนรอยความทรงจำวัยเด็ก เจี๊ยบกับน้อยหน่า เป่ายิ้งฉุบ และฉากตัดหนังยางลานทราย"
    },
    {
        "image_id": "pic_movie_015",
        "category": "Movies & Series",
        "answer_name": "สิ่งเล็กเล็กที่เรียกว่า...รัก (First Love)",
        "accept_aliases": "สิ่งเล็กเล็กที่เรียกว่ารัก, สิ่งเล็กๆที่เรียกว่ารัก, First Love, น้องน้ำพี่โชน, สิ่งเล็กเล็ก",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4b/First_Love_2010_poster.jpg/800px-First_Love_2010_poster.jpg",
        "hint": "น้องน้ำแอบชอบพี่โชน ทาขมิ้นขัดตัวเปลี่ยนลุค ถือคทาดรัมเมเยอร์ และสารภาพรักริมสระว่ายน้ำ"
    },
    {
        "image_id": "pic_movie_016",
        "category": "Movies & Series",
        "answer_name": "โฟรเซ่น (Frozen)",
        "accept_aliases": "โฟรเซ่น, Frozen, เจ้าหญิงหิมะ, เอลซ่า, อันนา, โอลาฟ, Let It Go",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1a/BroadwayCon_attendees_in_Frozen_cosplay%2C_2020.jpg/1280px-BroadwayCon_attendees_in_Frozen_cosplay%2C_2020.jpg",
        "hint": "ราชินีหิมะเอลซ่าเสกน้ำแข็ง เจ้าหญิงอันนา ตุ๊กตาหิมะโอลาฟ และเพลงดังระดับโลก 'Let It Go'"
    },
    {
        "image_id": "pic_movie_017",
        "category": "Movies & Series",
        "answer_name": "เดอะ ไลออน คิง (The Lion King)",
        "accept_aliases": "ไลออนคิง, The Lion King, เดอะ ไลออน คิง, ซิมบ้า, สิงโตเจ้าป่า",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/64/The_Lion_King_-_Magic_On_Parade_%2811732121894%29.jpg/1280px-The_Lion_King_-_Magic_On_Parade_%2811732121894%29.jpg",
        "hint": "ลูกสิงโตซิมบ้า ชูตัวบนผาหินทุ่งหญ้าสะวันนา และคติประจำใจ 'ฮาคูน่า มาทาท่า'"
    },
    {
        "image_id": "pic_movie_018",
        "category": "Movies & Series",
        "answer_name": "กังฟูแพนด้า (Kung Fu Panda)",
        "accept_aliases": "กังฟูแพนด้า, Kung Fu Panda, โป, นักรบมังกร",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/75/Kung_Fu_Panda_sculpture.jpg/1280px-Kung_Fu_Panda_sculpture.jpg",
        "hint": "หมีแพนด้าอ้วนต้วมเตี้ยมที่รักการกินบะหมี่และฝึกวิชากังฟูจนกลายเป็นสุดยอดนักรบมังกร"
    },
    {
        "image_id": "pic_movie_019",
        "category": "Movies & Series",
        "answer_name": "มินเนี่ยน (Minions)",
        "accept_aliases": "มินเนี่ยน, Minions, มิสเตอร์แสบ ร้ายเกินพิกัด, Despicable Me, มินเนียน",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/41/Minion_sculpture_in_Brisbane%2C_2024.jpg/1280px-Minion_sculpture_in_Brisbane%2C_2024.jpg",
        "hint": "สิ่งมีชีวิตตัวเล็กสีเหลืองใส่ชุดเอี๊ยมยีนส์ ชอบกินกล้วยและพูดภาษาบานาน่าเป็นลูกสมุนกรู"
    },
    {
        "image_id": "pic_movie_020",
        "category": "Movies & Series",
        "answer_name": "ทรานส์ฟอร์เมอร์ส (Transformers)",
        "accept_aliases": "ทรานส์ฟอร์เมอร์ส, Transformers, ทรานส์ฟอร์เมอร์, ออพติมัส, บัมเบิลบี",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/07/Optimus_Prime_statue_%2814334013566%29.jpg/1280px-Optimus_Prime_statue_%2814334013566%29.jpg",
        "hint": "สงครามหุ่นยนต์ต่างดาวแปลงร่างเป็นรถยนต์ ออพติมัส ไพรม์ และรถเต่าสีเหลืองบัมเบิลบี"
    },
    {
        "image_id": "pic_movie_021",
        "category": "Movies & Series",
        "answer_name": "ไอรอนแมน (Iron Man)",
        "accept_aliases": "ไอรอนแมน, Iron Man, โทนี่ สตาร์ค, มหาประลัยคนเกราะเหล็ก, มาร์เวล",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/01/Iron_Man_Mark_III.jpg/1280px-Iron_Man_Mark_III.jpg",
        "hint": "มหาเศรษฐีอัจฉริยะ โทนี่ สตาร์ค ผู้สร้างชุดเกราะเหล็กสีแดงทองและเตาปฏิกรณ์อาร์กที่หน้าอก"
    },
    {
        "image_id": "pic_movie_022",
        "category": "Movies & Series",
        "answer_name": "แบทแมน (Batman)",
        "accept_aliases": "แบทแมน, Batman, อัศวินรัตติกาล, มนุษย์ค้างคาว, บรูซ เวย์น",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Odeon_and_Batman_%2849787191543%29.jpg/1280px-Odeon_and_Batman_%2849787191543%29.jpg",
        "hint": "อัศวินรัตติกาลแห่งเมืองก็อตแธม สัญลักษณ์ค้างคาวบนท้องฟ้า และรถแบทโมบิลสุดล้ำ"
    },
    {
        "image_id": "pic_movie_023",
        "category": "Movies & Series",
        "answer_name": "ชัตเตอร์ กดติดวิญญาณ (Shutter)",
        "accept_aliases": "ชัตเตอร์ กดติดวิญญาณ, ชัตเตอร์, Shutter, หนังผีขี่คอ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/77/Shutter_2004_poster.jpg/800px-Shutter_2004_poster.jpg",
        "hint": "หนังผีไทยระดับตำนาน ภาพถ่ายโพลารอยด์ติดเงาผู้หญิง และฉากจบสุดช็อกผีสาวขี่คอพระเอก"
    },
    {
        "image_id": "pic_movie_024",
        "category": "Movies & Series",
        "answer_name": "ฉลาดเกมส์โกง (Bad Genius)",
        "accept_aliases": "ฉลาดเกมส์โกง, Bad Genius, ลอกข้อสอบ STIC, ลินฉลาดเกมส์โกง",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/07/Bad_Genius_poster.jpg/800px-Bad_Genius_poster.jpg",
        "hint": "ธุรกิจลอกข้อสอบระดับมัธยมสู่การโกงสอบข้ามไทม์โซนระดับโลก STIC ด้วยโค้ดเปียโน"
    },
    {
        "image_id": "pic_movie_025",
        "category": "Movies & Series",
        "answer_name": "สเตรนเจอร์ ธิงส์ (Stranger Things)",
        "accept_aliases": "สเตรนเจอร์ ธิงส์, Stranger Things, สเตรนเจอร์ทิงส์, โลกกลับด้าน, แอล",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/NYCC_2016_-_Stranger_Things_%2829605401333%29.jpg/1280px-NYCC_2016_-_Stranger_Things_%2829605401333%29.jpg",
        "hint": "ซีรีส์แนวไซไฟย้อนยุค 80s เด็กปั่นจักรยาน ประตูมิติโลกกลับด้าน และเด็กสาวพลังจิตเบอร์ 11"
    },
    {
        "image_id": "pic_movie_026",
        "category": "Movies & Series",
        "answer_name": "อินเซปชั่น จิตพิฆาตโลก (Inception)",
        "accept_aliases": "อินเซปชั่น, Inception, จิตพิฆาตโลก, ลูกข่างหมุน, ฝันซ้อนฝัน",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7f/Inception_ver3.jpg/800px-Inception_ver3.jpg",
        "hint": "ปฏิบัติการจารกรรมในจิตใต้สำนึก ดำดิ่งสู่ความฝันซ้อนความฝัน และลูกข่างหมุนทดสอบความจริง"
    },
    {
        "image_id": "pic_movie_027",
        "category": "Movies & Series",
        "answer_name": "แดซังกึม จอมนางแห่งวังหลวง (Dae Jang Geum)",
        "accept_aliases": "แดซังกึม, Dae Jang Geum, จอมนางแห่งวังหลวง, แดจังกึม, ซังกึม",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1b/Dae_Jang_Geum_title.jpg/800px-Dae_Jang_Geum_title.jpg",
        "hint": "ซีรีส์เกาหลียุคบุกเบิกเรื่องราวของแม่ครัวหลวงปรุงอาหารชาววังที่ก้าวสู่แพทย์หญิงคนแรกในวัง"
    },
    {
        "image_id": "pic_movie_028",
        "category": "Movies & Series",
        "answer_name": "เดอะ เมทริกซ์ (The Matrix)",
        "accept_aliases": "เดอะ เมทริกซ์, The Matrix, เมทริกซ์, นีโอ, หลบกระสุน",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c1/The_Matrix_Poster.jpg/800px-The_Matrix_Poster.jpg",
        "hint": "โลกเสมือนไซเบอร์ เลือกระหว่างเม็ดยาสีแดงหรือสีฟ้า ท่าเอนตัวหลบกระสุน และนีโอในชุดโค้ตดำ"
    },
    {
        "image_id": "pic_movie_029",
        "category": "Movies & Series",
        "answer_name": "เชร็ค (Shrek)",
        "accept_aliases": "เชร็ค, Shrek, เชร็ค ยักษ์เขียว, ยักษ์เขียว, ลาพูดได้",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b3/Shrek_Madame_Tussauds_London.jpg/1280px-Shrek_Madame_Tussauds_London.jpg",
        "hint": "ยักษ์ตัวเขียวใจดีที่อาศัยอยู่ในหนองน้ำ เจ้าลาพูดได้ไม่หยุด และเจ้าหญิงฟิโอน่า"
    },
    {
        "image_id": "pic_movie_030",
        "category": "Movies & Series",
        "answer_name": "ก็อดซิลล่า (Godzilla)",
        "accept_aliases": "ก็อดซิลล่า, Godzilla, ก๊อดซิลล่า, ราชันย์แห่งสัตว์ประหลาด, ไคจู",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/99/Godzilla_%281954%29_%28cropped%29.jpg/1280px-Godzilla_%281954%29_%28cropped%29.jpg",
        "hint": "ราชันย์แห่งสัตว์ประหลาดยักษ์ใต้ทะเล ลมหายใจปรมาณูลำแสงสีฟ้าทำลายล้างตึกรามบ้านช่อง"
    },

    # ==========================================================================
    # 5. Food & Snacks (30 items - Daily Thai Food & Iconic Snacks)
    # ==========================================================================
    {
        "image_id": "pic_food_001",
        "category": "Food & Snacks",
        "answer_name": "ส้มตำ (Som Tum)",
        "accept_aliases": "ส้มตำ, Som Tum, ส้มตำไทย, ส้มตำปูปลาร้า, ตำบักหุ่ง, Papaya Salad",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b3/Som_tam_thai.jpg/800px-Som_tam_thai.jpg",
        "hint": "อาหารอีสานยอดฮิต ตำเส้นมะละกอดิบในครกไม้พร้อมพริก มะนาว มะเขือเทศ ถั่วฝักยาว"
    },
    {
        "image_id": "pic_food_002",
        "category": "Food & Snacks",
        "answer_name": "ต้มยำกุ้ง (Tom Yum Goong)",
        "accept_aliases": "ต้มยำกุ้ง, Tom Yum Goong, ต้มยำ, Tom Yum, ต้มยำกุ้งน้ำข้น",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5a/Tom_Yam_Kung_by_Takeaway.jpg/800px-Tom_Yam_Kung_by_Takeaway.jpg",
        "hint": "ซุปสมุนไพรไทยรสจัดจ้าน เปรี้ยวเผ็ด กุ้งแม่น้ำตัวโต ข่า ตะไคร้ ใบมะกรูด น้ำพริกเผา"
    },
    {
        "image_id": "pic_food_003",
        "category": "Food & Snacks",
        "answer_name": "ผัดไทย (Pad Thai)",
        "accept_aliases": "ผัดไทย, ผัดไท, Pad Thai, ผัดไทยกุ้งสด",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/39/Pad_thai_pack_lunch.jpg/800px-Pad_thai_pack_lunch.jpg",
        "hint": "ก๋วยเตี๋ยวเส้นจันท์ผัดซอสมะขามเปียก เต้าหู้เหลือง ถั่วงอก กุ้งสด โรยถั่วลิสงคั่วบด"
    },
    {
        "image_id": "pic_food_004",
        "category": "Food & Snacks",
        "answer_name": "ข้าวเหนียวมะม่วง (Mango Sticky Rice)",
        "accept_aliases": "ข้าวเหนียวมะม่วง, Mango Sticky Rice, ข้าวเหนียวมูนมะม่วง",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6c/Mango_sticky_rice_by_Takeaway.jpg/800px-Mango_sticky_rice_by_Takeaway.jpg",
        "hint": "ของหวานไทยชื่อก้องโลก มะม่วงน้ำดอกไม้สุกสีทองทานคู่ข้าวเหนียวมูนราดกะทิข้นหวานมัน"
    },
    {
        "image_id": "pic_food_005",
        "category": "Food & Snacks",
        "answer_name": "ผัดกะเพรา (Pad Krapow)",
        "accept_aliases": "ผัดกะเพรา, กะเพรา, ผัดกระเพรา, Pad Krapow, ข้าวกะเพรา, กะเพราหมูสับ, กะเพราไก่ไข่ดาว",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/Phat_kaphrao_kai_dao.jpg/800px-Phat_kaphrao_kai_dao.jpg",
        "hint": "เมนูสิ้นคิดยอดฮิตตลอดกาล เนื้อสัตว์ผัดใบกะเพราพริกกระเทียม ทานคู่ไข่ดาวกรอบไข่แดงเยิ้ม"
    },
    {
        "image_id": "pic_food_006",
        "category": "Food & Snacks",
        "answer_name": "ชาไทย (Thai Tea)",
        "accept_aliases": "ชาไทย, ชาเย็น, Thai Tea, ชานมเย็น, ชาส้ม",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/ba/Thai_iced_tea.jpg/800px-Thai_iced_tea.jpg",
        "hint": "เครื่องดื่มชาสีส้มสดใสกลิ่นหอมกรุ่น ใส่นมข้นหวานราดหน้าด้วยนมสดข้นจืด น้ำแข็งแน่นแก้ว"
    },
    {
        "image_id": "pic_food_007",
        "category": "Food & Snacks",
        "answer_name": "ข้าวมันไก่ (Chicken Rice)",
        "accept_aliases": "ข้าวมันไก่, ข้าวมันไก่ต้ม, ข้าวมันไก่ทอด, Chicken Rice",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/71/Hainanese_Chicken_Rice.jpg/800px-Hainanese_Chicken_Rice.jpg",
        "hint": "ข้าวหุงน้ำมันกระเทียมหอมนุ่ม โปะเนื้อไก่ตอนต้มเนื้อแน่น ราดน้ำจิ้มเต้าเจี้ยวขิงพริกสับ"
    },
    {
        "image_id": "pic_food_008",
        "category": "Food & Snacks",
        "answer_name": "ข้าวขาหมู (Pork Leg Rice)",
        "accept_aliases": "ข้าวขาหมู, ขาหมู, ขาหมูพะโล้, Pork Leg Rice",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d4/Khao_kha_mu_at_Bangkok.jpg/800px-Khao_kha_mu_at_Bangkok.jpg",
        "hint": "ขาหมูต้มซีอิ๊วพะโล้เนื้อเปื่อยนุ่ม หนังดึ๋ง ทานคู่ผักกาดดอง ไข่พะโล้ และน้ำส้มพริกดอง"
    },
    {
        "image_id": "pic_food_009",
        "category": "Food & Snacks",
        "answer_name": "หมูกระทะ (Moo Kratha)",
        "accept_aliases": "หมูกระทะ, หมูกะทะ, Moo Kratha, หมูกระทะบุฟเฟต์",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3b/Mu_kratha_buffet.jpg/800px-Mu_kratha_buffet.jpg",
        "hint": "เตาถ่านพร้อมกระทะทรงโดมย่างหมูด้านบนและมีร่องต้มน้ำซุปผักกะหล่ำปลีรอบกระทะ"
    },
    {
        "image_id": "pic_food_010",
        "category": "Food & Snacks",
        "answer_name": "มาม่า (Mama)",
        "accept_aliases": "มาม่า, Mama, บะหมี่กึ่งสำเร็จรูป, ไวไว, ยำยำ, บะหมี่ซอง",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/07/Instant_noodles_raw.jpg/800px-Instant_noodles_raw.jpg",
        "hint": "ก้อนบะหมี่แห้งหยักพร้อมซองเครื่องปรุงต้มยำกุ้ง เติมน้ำร้อนปิดฝา 3 นาที อิ่มอร่อยยามดึก"
    },
    {
        "image_id": "pic_food_011",
        "category": "Food & Snacks",
        "answer_name": "เลย์ (Lay's)",
        "accept_aliases": "เลย์, Lay's, เลย์ส, Lays, มันฝรั่งทอดเลย์",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c2/Lays-Classic-Chips.jpg/800px-Lays-Classic-Chips.jpg",
        "hint": "ขนมขบเคี้ยวมันฝรั่งทอดกรอบแผ่นหยัก/แผ่นเรียบยอดฮิตในซองฟอยล์สีเหลืองสดใส"
    },
    {
        "image_id": "pic_food_012",
        "category": "Food & Snacks",
        "answer_name": "ชานมไข่มุก (Boba Milk Tea)",
        "accept_aliases": "ชานมไข่มุก, ชานม, Boba Milk Tea, Bubble Tea, ชาไข่มุก",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b5/Bubble_Tea.png/800px-Bubble_Tea.png",
        "hint": "เครื่องดื่มชานมสีน้ำตาลอ่อนพร้อมเม็ดไข่มุกแป้งมันสำปะหลังสีดำเหนียวนุ่มและหลอดดูดขนาดใหญ่"
    },
    {
        "image_id": "pic_food_013",
        "category": "Food & Snacks",
        "answer_name": "ข้าวไข่เจียว (Thai Omelette)",
        "accept_aliases": "ข้าวไข่เจียว, ไข่เจียว, ไข่เจียวหมูสับ, Omelette",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/70/Khai_chiao.JPG/800px-Khai_chiao.JPG",
        "hint": "ไข่ไก่ตีฟองทอดในน้ำมันท่วมกระทะร้อนจัดจนกรอบฟูสีเหลืองทอง โปะบนข้าวสวยร้อนๆ"
    },
    {
        "image_id": "pic_food_014",
        "category": "Food & Snacks",
        "answer_name": "ปาท่องโก๋ (Pa Tong Go)",
        "accept_aliases": "ปาท่องโก๋, ปาทองโก๋, Pa Tong Go, ยูเถียว",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/29/Patongko.JPG/800px-Patongko.JPG",
        "hint": "แป้งสาลีทอดเป็นคู่สีเหลืองทองกรอบนอกนุ่มใน เมนูอาหารเช้าคู่กับน้ำเต้าหู้หรือจิ้มนมข้นหวาน"
    },
    {
        "image_id": "pic_food_015",
        "category": "Food & Snacks",
        "answer_name": "ก๋วยเตี๋ยวเรือ (Boat Noodles)",
        "accept_aliases": "ก๋วยเตี๋ยวเรือ, ก๋วยเตี๋ยวน้ำตก, เตี๋ยวเรือ, Boat Noodles",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Kuaitiao_ruea.jpg/800px-Kuaitiao_ruea.jpg",
        "hint": "ก๋วยเตี๋ยวน้ำซุปสีเข้มปรุงเลือดหมูสดหอมเครื่องเทศ โรยกากหมูเจียวและแคบหมูชามเล็ก"
    },
    {
        "image_id": "pic_food_016",
        "category": "Food & Snacks",
        "answer_name": "ข้าวหลาม (Khao Lam)",
        "accept_aliases": "ข้าวหลาม, Khao Lam, ข้าวหลามหนองมน",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/13/Khao_lam_Nong_Mon.JPG/800px-Khao_lam_Nong_Mon.JPG",
        "hint": "ข้าวเหนียวถั่วดำผสมกะทิหวานมัน บรรจุในกระบอกไม้ไผ่เผาไฟจนสุกหอมกะทิด้านบน"
    },
    {
        "image_id": "pic_food_017",
        "category": "Food & Snacks",
        "answer_name": "น้ำพริกกะปิ (Nam Prik Kapi)",
        "accept_aliases": "น้ำพริกกะปิ, น้ำพริก, Nam Prik Kapi, น้ำพริกผักต้ม",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/Nam_phrik_kapi.JPG/800px-Nam_phrik_kapi.JPG",
        "hint": "น้ำพริกตำในครกหิน กะปิ พริกขี้หนู มะนาว มะเขือพวง เคียงข้างปลาทูทอดและชะอมชุบไข่"
    },
    {
        "image_id": "pic_food_018",
        "category": "Food & Snacks",
        "answer_name": "ขนมครก (Khanom Krok)",
        "accept_aliases": "ขนมครก, Khanom Krok, ขนมครกโบราณ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7b/Khanom_khrok.jpg/800px-Khanom_khrok.jpg",
        "hint": "ขนมไทยโบราณหยอดในเตาหลุมดินเผา แป้งกรอบนอกกะทิหวานมันด้านใน โรยหน้าต้นหอมหรือข้าวโพด"
    },
    {
        "image_id": "pic_food_019",
        "category": "Food & Snacks",
        "answer_name": "หมูปิ้ง (Moo Ping)",
        "accept_aliases": "หมูปิ้ง, Moo Ping, หมูปิ้งนมสด, ข้าวเหนียวหมูปิ้ง",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/90/Mu_ping_grilled_pork.JPG/800px-Mu_ping_grilled_pork.JPG",
        "hint": "เนื้อหมูเสียบไม้หมักสามเกลอรากผักชีกระเทียมพริกไทย ย่างบนเตาถ่านควันฉุย ทานคู่ข้าวเหนียวร้อนๆ"
    },
    {
        "image_id": "pic_food_020",
        "category": "Food & Snacks",
        "answer_name": "ข้าวซอย (Khao Soi)",
        "accept_aliases": "ข้าวซอย, ข้าวซอยไก่, Khao Soi, ข้าวซอยเหนือ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d4/Khao_soi_kai.JPG/800px-Khao_soi_kai.JPG",
        "hint": "แกงเส้นบะหมี่กะทิรสเข้มข้นอาหารขึ้นชื่อของภาคเหนือ โรยหน้าด้วยบะหมี่กรอบ มะนาว และหอมแดง"
    },
    {
        "image_id": "pic_food_021",
        "category": "Food & Snacks",
        "answer_name": "ทุเรียน (Durian)",
        "accept_aliases": "ทุเรียน, Durian, หมอนทอง, ราชาผลไม้, ชะนี, ก้านยาว",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7b/Durian_in_black.jpg/800px-Durian_in_black.jpg",
        "hint": "ราชาแห่งผลไม้ เปลือกหนามแหลมคม เนื้อสีเหลืองทองครีมนุ่มละมุน กลิ่นหอมฟุ้งอันเป็นเอกลักษณ์"
    },
    {
        "image_id": "pic_food_022",
        "category": "Food & Snacks",
        "answer_name": "ไก่ทอดหาดใหญ่ (Hat Yai Fried Chicken)",
        "accept_aliases": "ไก่ทอดหาดใหญ่, ไก่ทอด, Hat Yai Fried Chicken, ไก่ทอดหอมเจียว",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Hat_Yai_fried_chicken.jpg/800px-Hat_Yai_fried_chicken.jpg",
        "hint": "ไก่ทอดชิ้นโตหมักเครื่องเทศลูกผักชียี่หร่า หนังกรอบแห้งไม่อมน้ำมัน โรยหอมแดงเจียวกรอบจนพูนจาน"
    },
    {
        "image_id": "pic_food_023",
        "category": "Food & Snacks",
        "answer_name": "ป๊อกกี้ (Pocky)",
        "accept_aliases": "ป๊อกกี้, Pocky, ป็อกกี้, กลิโกะ ป๊อกกี้",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1a/Pocky_chocolate.jpg/800px-Pocky_chocolate.jpg",
        "hint": "ขนมปังกรอบแบบแท่งเคลือบครีมช็อกโกแลตหรือสตรอว์เบอร์รี มีส่วนด้ามจับเว้นไว้ไม่ให้เลอะมือ"
    },
    {
        "image_id": "pic_food_024",
        "category": "Food & Snacks",
        "answer_name": "เบนโตะ (Bento)",
        "accept_aliases": "เบนโตะ, Bento, ปลาหมึกเบนโตะ, ปลาหมึกอบเบนโตะ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/18/Bento_squid_snack.jpg/800px-Bento_squid_snack.jpg",
        "hint": "ปลาหมึกอบทรงเครื่องรสเผ็ดแซ่บในซองฟอยล์สีแดง/สีน้ำเงิน ขวัญใจคนชอบเคี้ยวขนมรสจัดจ้าน"
    },
    {
        "image_id": "pic_food_025",
        "category": "Food & Snacks",
        "answer_name": "ลูกชิ้นปลาระเบิด (Crispy Fish Balls)",
        "accept_aliases": "ลูกชิ้นปลาระเบิด, ลูกชิ้นระเบิด, ลูกชิ้นทอด, ลูกชิ้นปลาทอด, ลูกชิ้น",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f6/Fried_fish_balls_Thailand.jpg/800px-Fried_fish_balls_Thailand.jpg",
        "hint": "สตรีทฟู้ดหน้าโรงเรียน ลูกชิ้นปลาทอดในน้ำมันร้อนจัดจนพองกรอบกลวง ราดน้ำจิ้มมะขามเปียกหวานเผ็ด"
    },
    {
        "image_id": "pic_food_026",
        "category": "Food & Snacks",
        "answer_name": "ขนมโตเกียว (Khanom Tokyo)",
        "accept_aliases": "ขนมโตเกียว, โตเกียว, Khanom Tokyo",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/91/Khanom_Tokyo_batter.jpg/800px-Khanom_Tokyo_batter.jpg",
        "hint": "แป้งแพนเค้กละเลงบนเตาแบนแล้วม้วนกลม ใส่ไส้กรอก ไข่นกกระทา หมูสับ หรือไส้ครีมคัสตาร์ด"
    },
    {
        "image_id": "pic_food_027",
        "category": "Food & Snacks",
        "answer_name": "โรตีสายไหม (Roti Sai Mai)",
        "accept_aliases": "โรตีสายไหม, Roti Sai Mai, สายไหมอยุธยา, โรตี",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Roti_sai_mai_Ayutthaya.JPG/800px-Roti_sai_mai_Ayutthaya.JPG",
        "hint": "ของฝากขึ้นชื่อเมืองอยุธยา แป้งโรตีแผ่นกลมบางสีเขียวใบเตย ม้วนห่อเส้นน้ำตาลสายไหมหลากสี"
    },
    {
        "image_id": "pic_food_028",
        "category": "Food & Snacks",
        "answer_name": "กล้วยแขก (Fried Banana)",
        "accept_aliases": "กล้วยแขก, กล้วยทอด, Fried Banana",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/13/Kluai_khaek.jpg/800px-Kluai_khaek.jpg",
        "hint": "กล้วยน้ำว้าหั่นชิ้นชุบแป้งผสมมะพร้าวขูดและงาขาว ทอดในกระทะน้ำมันเดือดจนกรอบสะเด็ดน้ำมัน"
    },
    {
        "image_id": "pic_food_029",
        "category": "Food & Snacks",
        "answer_name": "แคบหมู (Pork Crackling)",
        "accept_aliases": "แคบหมู, แคบหมูไร้มัน, แคบหมูติดมัน, หนังหมูทอด, Pork Crackling",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/36/Khaep_mu.jpg/800px-Khaep_mu.jpg",
        "hint": "หนังหมูตากแห้งทอดในน้ำมันจนพองกรอบฟูเสียงดังกร๊อบ ทานคู่น้ำพริกหนุ่มและก๋วยเตี๋ยวเรือ"
    },
    {
        "image_id": "pic_food_030",
        "category": "Food & Snacks",
        "answer_name": "ฮานามิ (Hanami)",
        "accept_aliases": "ฮานามิ, Hanami, ข้าวเกรียบกุ้งฮานามิ, ข้าวเกรียบกุ้ง",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cd/Prawn_crackers_snack.jpg/800px-Prawn_crackers_snack.jpg",
        "hint": "ข้าวเกรียบกุ้งอบกรอบรสดั้งเดิมในซองสีแดง เจ้าของสโลแกนในตำนาน 'ข้าวเกรียบรวยเพื่อน'"
    },

    # ==========================================================================
    # 6. Animals & Viral Creatures (30 items - Universal Animals & Top Virals)
    # No confusing breeds! Iconic, unmistakable creatures everyone calls by name.
    # ==========================================================================
    {
        "image_id": "pic_animal_001",
        "category": "Animals & Viral Creatures",
        "answer_name": "ช้าง (Elephant)",
        "accept_aliases": "ช้าง, Elephant, ช้างไทย, พลาย",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/37/African_Bush_Elephant.jpg/800px-African_Bush_Elephant.jpg",
        "hint": "สัตว์บกขนาดใหญ่ที่สุด สัตว์สัญลักษณ์ประจำชาติไทย มีงวงยาวและงาสีขาวงดงาม"
    },
    {
        "image_id": "pic_animal_002",
        "category": "Animals & Viral Creatures",
        "answer_name": "ยีราฟ (Giraffe)",
        "accept_aliases": "ยีราฟ, Giraffe",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9e/Giraffe_Mikumi_National_Park.jpg/800px-Giraffe_Mikumi_National_Park.jpg",
        "hint": "สัตว์บกที่สูงที่สุดในโลก ลำคอยาว ลายตารางสีน้ำตาล กินยอดไม้สูงในทุ่งสะวันนา"
    },
    {
        "image_id": "pic_animal_003",
        "category": "Animals & Viral Creatures",
        "answer_name": "ม้าลาย (Zebra)",
        "accept_aliases": "ม้าลาย, Zebra",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e3/Plains_Zebra_Equus_quagga.jpg/800px-Plains_Zebra_Equus_quagga.jpg",
        "hint": "สัตว์กีบตระกูลม้า ลำตัวมีแถบลายเส้นสีขาวสลับดำทั้งตัวเหมือนทางม้าลาย"
    },
    {
        "image_id": "pic_animal_004",
        "category": "Animals & Viral Creatures",
        "answer_name": "หมูเด้ง (Moo Deng)",
        "accept_aliases": "หมูเด้ง, Moo Deng, น้องหมูเด้ง, ฮิปโป, ฮิปโปแคระ, ฮิปโปโปเตมัสแคระ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a9/Moo_Deng_at_Khao_Kheow_Open_Zoo.jpg/800px-Moo_Deng_at_Khao_Kheow_Open_Zoo.jpg",
        "hint": "ลูกฮิปโปโปเตมัสแคระแก้มชมพู สวนสัตว์เปิดเขาเขียว ไวรัลเด้งดึ๋งโด่งดังไปทั่วโลก"
    },
    {
        "image_id": "pic_animal_005",
        "category": "Animals & Viral Creatures",
        "answer_name": "คาปิบารา (Capybara)",
        "accept_aliases": "คาปิบารา, Capybara, คาปิบาร่า, หมามะพร้าว, กะปิปลาร้า",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/ec/Capybara_%28Hydrochoerus_hydrochaeris%29.JPG/800px-Capybara_%28Hydrochoerus_hydrochaeris%29.JPG",
        "hint": "สัตว์ฟันแทะขนาดใหญ่ที่สุดในโลก ฉายาหมามะพร้าว หน้าตานิ่งสงบเป็นมิตรกับสัตว์ทุกชนิด"
    },
    {
        "image_id": "pic_animal_006",
        "category": "Animals & Viral Creatures",
        "answer_name": "แพนด้า (Panda)",
        "accept_aliases": "แพนด้า, แพนด้ายักษ์, Giant Panda, Panda, หมีแพนด้า",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/0f/Grosser_Panda.JPG/800px-Grosser_Panda.JPG",
        "hint": "หมีขนปุยสีขาวดำ ขอบตาดำ กินใบไผ่และกิ่งไผ่ทั้งวัน สัตว์สัญลักษณ์ประจำชาติจีน"
    },
    {
        "image_id": "pic_animal_007",
        "category": "Animals & Viral Creatures",
        "answer_name": "สิงโต (Lion)",
        "accept_aliases": "สิงโต, Lion, เจ้าป่า",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/73/Lion_waiting_in_Namibia.jpg/800px-Lion_waiting_in_Namibia.jpg",
        "hint": "เจ้าป่าแห่งทุ่งหญ้าสะวันนา ตัวผู้มีแผงคอหนาดกฟูสง่างามและเสียงคำรามกึกก้อง"
    },
    {
        "image_id": "pic_animal_008",
        "category": "Animals & Viral Creatures",
        "answer_name": "เสือ (Tiger)",
        "accept_aliases": "เสือ, Tiger, เสือโคร่ง",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b9/PikiWiki_Israel_42958_Bengal_Tiger_in_Ramat_Gan_Safari.JPG/800px-PikiWiki_Israel_42958_Bengal_Tiger_in_Ramat_Gan_Safari.JPG",
        "hint": "สัตว์ตระกูลแมวขนาดใหญ่ที่สุด ขนสีส้มพาดลายกลอนสีดำ นักล่าผู้ยิ่งใหญ่แห่งผืนป่า"
    },
    {
        "image_id": "pic_animal_009",
        "category": "Animals & Viral Creatures",
        "answer_name": "จระเข้ (Crocodile)",
        "accept_aliases": "จระเข้, Crocodile, จระเข้ไทย",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/bd/Nile_crocodile_head.jpg/800px-Nile_crocodile_head.jpg",
        "hint": "สัตว์เลื้อยคลานครึ่งบกครึ่งน้ำขนาดใหญ่ ปากยาวฟันแหลมคม ชอบลอยตัวนิ่งโผล่แต่ดวงตาเหนือน้ำ"
    },
    {
        "image_id": "pic_animal_010",
        "category": "Animals & Viral Creatures",
        "answer_name": "ฉลาม (Shark)",
        "accept_aliases": "ฉลาม, Shark, ปลาฉลาม",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/56/White_shark.jpg/800px-White_shark.jpg",
        "hint": "ปลากระดูกอ่อนนักล่าใต้ท้องทะเล มีครีบหลังรูปสามเหลี่ยมโผล่พ้นผิวน้ำและฟันคมกริบหลายแถว"
    },
    {
        "image_id": "pic_animal_011",
        "category": "Animals & Viral Creatures",
        "answer_name": "เพนกวิน (Penguin)",
        "accept_aliases": "เพนกวิน, Penguin, นกเพนกวิน, นกเพ็นกวิน",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/07/Emperor_Penguin_Manchot_empereur.jpg/800px-Emperor_Penguin_Manchot_empereur.jpg",
        "hint": "นกที่บินไม่ได้แต่ว่ายน้ำเก่งมาก ตัวสีขาวดำเหมือนใส่ชุดทักซิโด้ เดินเตาะแตะบนน้ำแข็งขั้วโลกใต้"
    },
    {
        "image_id": "pic_animal_012",
        "category": "Animals & Viral Creatures",
        "answer_name": "โคอาล่า (Koala)",
        "accept_aliases": "โคอาล่า, Koala, หมีโคอาล่า, โคอาลา",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/49/Koala_climbing_tree.jpg/800px-Koala_climbing_tree.jpg",
        "hint": "สัตว์มีกระเป๋าหน้าท้องจากออสเตรเลีย เกาะกอดต้นยูคาลิปตัสและนอนหลับวันละเกือบ 20 ชั่วโมง"
    },
    {
        "image_id": "pic_animal_013",
        "category": "Animals & Viral Creatures",
        "answer_name": "จิงโจ้ (Kangaroo)",
        "accept_aliases": "จิงโจ้, Kangaroo",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/0c/Kangaroo_Australia_01_11_2008_-_retouch.JPG/800px-Kangaroo_Australia_01_11_2008_-_retouch.JPG",
        "hint": "สัตว์สัญลักษณ์ออสเตรเลีย มีกระเป๋าหน้าท้องเลี้ยงลูก ขาหลังยาวแข็งแรงกระโดดไปข้างหน้า"
    },
    {
        "image_id": "pic_animal_014",
        "category": "Animals & Viral Creatures",
        "answer_name": "ลิง (Monkey)",
        "accept_aliases": "ลิง, Monkey, ชิมแปนซี",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/43/Bonnet_macaque_%28Macaca_radiata%29_Photograph_By_Shantanu_Kuveskar.jpg/800px-Bonnet_macaque_%28Macaca_radiata%29_Photograph_By_Shantanu_Kuveskar.jpg",
        "hint": "สัตว์เลี้ยงลูกด้วยนมแสนฉลาด คล่องแคล่วว่องไว ปีนป่ายต้นไม้และชอบกินกล้วย"
    },
    {
        "image_id": "pic_animal_015",
        "category": "Animals & Viral Creatures",
        "answer_name": "นกฟลามิงโก (Flamingo)",
        "accept_aliases": "ฟลามิงโก, นกฟลามิงโก, Flamingo, นกฟลามิงโก้",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/94/Phoenicopterus_ruber_in_S%C3%A3o_Paulo_Zoo.jpg/800px-Phoenicopterus_ruber_in_S%C3%A3o_Paulo_Zoo.jpg",
        "hint": "นกขายาวเรียว ขนสีชมพูสดใส ชอบยืนขาเดียวริมทะเลสาบและกินกุ้งเคยเป็นอาหาร"
    },
    {
        "image_id": "pic_animal_016",
        "category": "Animals & Viral Creatures",
        "answer_name": "นกฮูก (Owl)",
        "accept_aliases": "นกฮูก, นกเค้าแมว, Owl",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/85/Great_Horned_Owl_%28Bubo_virginianus%29_2.jpg/800px-Great_Horned_Owl_%28Bubo_virginianus%29_2.jpg",
        "hint": "นกนักล่ากลางคืน ดวงตากลมโตหันหน้าตรง และสามารถหมุนคอได้เกือบ 270 องศา"
    },
    {
        "image_id": "pic_animal_017",
        "category": "Animals & Viral Creatures",
        "answer_name": "กบ (Frog)",
        "accept_aliases": "กบ, Frog, เขียด, คางคก",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d6/Rana_temporaria_sitting.jpg/800px-Rana_temporaria_sitting.jpg",
        "hint": "สัตว์ครึ่งบกครึ่งน้ำ ตาโปนโต ขาหลังยาวกระโดดไกล ลิ้นยาวพุ่งจับแมลง ร้องเสียงอ๊บๆ"
    },
    {
        "image_id": "pic_animal_018",
        "category": "Animals & Viral Creatures",
        "answer_name": "ปลาหมึก (Squid / Octopus)",
        "accept_aliases": "ปลาหมึก, หมึก, Squid, Octopus, หมึกยักษ์",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4b/Octopus_vulgaris2.jpg/800px-Octopus_vulgaris2.jpg",
        "hint": "สัตว์ทะเลไร้กระดูกสันหลัง มีหนวดหลายเส้นพร้อมปุ่มดูด และพ่นหมึกสีดำเพื่อพรางตัวหลบศัตรู"
    },
    {
        "image_id": "pic_animal_019",
        "category": "Animals & Viral Creatures",
        "answer_name": "เต่า (Turtle)",
        "accept_aliases": "เต่า, Turtle, เต่าทะเล, เต่าตนุ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e0/Chelonia_mydas_01.jpg/800px-Chelonia_mydas_01.jpg",
        "hint": "สัตว์เลื้อยคลานอายุยืน เคลื่อนไหวช้า มีกระดองแข็งหุ้มลำตัวที่สามารถหดหัวและขาเข้าไปหลบภัยได้"
    },
    {
        "image_id": "pic_animal_020",
        "category": "Animals & Viral Creatures",
        "answer_name": "วาฬ (Whale)",
        "accept_aliases": "วาฬ, ปลาวาฬ, Whale, วาฬสีน้ำเงิน",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1c/Southern_right_whale.jpg/800px-Southern_right_whale.jpg",
        "hint": "สัตว์เลี้ยงลูกด้วยนมที่ตัวใหญ่ที่สุดในโลก อาศัยในมหาสมุทร พ่นละอองน้ำขึ้นจากรูบนหัว"
    },
    {
        "image_id": "pic_animal_021",
        "category": "Animals & Viral Creatures",
        "answer_name": "โลมา (Dolphin)",
        "accept_aliases": "โลมา, ปลาโลมา, Dolphin",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/10/Tursiops_truncatus_01.jpg/800px-Tursiops_truncatus_01.jpg",
        "hint": "สัตว์เลี้ยงลูกด้วยนมในทะเลแสนรู้ ขี้เล่น มีรอยยิ้มบนริมฝีปาก และชอบกระโดดโชว์เหนือน้ำ"
    },
    {
        "image_id": "pic_animal_022",
        "category": "Animals & Viral Creatures",
        "answer_name": "ม้าน้ำ (Seahorse)",
        "accept_aliases": "ม้าน้ำ, Seahorse",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Hippocampus_whitei_1.jpg/800px-Hippocampus_whitei_1.jpg",
        "hint": "ปลาทะเลรูปร่างแปลก หัวคล้ายม้า หางม้วนเกี่ยวสาหร่าย และตัวผู้เป็นฝ่ายตั้งท้องออกลูก"
    },
    {
        "image_id": "pic_animal_023",
        "category": "Animals & Viral Creatures",
        "answer_name": "อูฐ (Camel)",
        "accept_aliases": "อูฐ, Camel",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/43/07._Camel_Profile%2C_near_Silverton%2C_NSW%2C_07.07.2007.jpg/800px-07._Camel_Profile%2C_near_Silverton%2C_NSW%2C_07.07.2007.jpg",
        "hint": "สัตว์พาหนะแห่งทะเลทราย มีโหนกบนหลังสำหรับกักเก็บไขมัน อดน้ำได้นานหลายสัปดาห์"
    },
    {
        "image_id": "pic_animal_024",
        "category": "Animals & Viral Creatures",
        "answer_name": "แรด (Rhino)",
        "accept_aliases": "แรด, Rhino, Rhinoceros",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/10/Ceratotherium_simum_krugeri_1.jpg/800px-Ceratotherium_simum_krugeri_1.jpg",
        "hint": "สัตว์เลี้ยงลูกด้วยนมตัวมหึมา หนังหนาเหมือนเกราะเหล็ก และมีนอแหลมเด่นอยู่เหนือจมูก"
    },
    {
        "image_id": "pic_animal_025",
        "category": "Animals & Viral Creatures",
        "answer_name": "ฮิปโปโปเตมัส (Hippo)",
        "accept_aliases": "ฮิปโป, ฮิปโปโปเตมัส, Hippo, Hippopotamus",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/24/Hippo_pod_edit.jpg/800px-Hippo_pod_edit.jpg",
        "hint": "สัตว์บกตัวอ้วนกลมผิวหนา ชอบแช่น้ำคลายร้อนทั้งวัน และสามารถอ้าปากได้กว้างเกือบ 180 องศา"
    },
    {
        "image_id": "pic_animal_026",
        "category": "Animals & Viral Creatures",
        "answer_name": "สลอธ (Sloth)",
        "accept_aliases": "สลอธ, สลอท, Sloth, ตัวสลอธ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/18/Bradypus.jpg/800px-Bradypus.jpg",
        "hint": "สัตว์เลี้ยงลูกด้วยนมที่เคลื่อนไหวช้าที่สุดในโลก นอนห้อยหัวบนกิ่งไม้และมีตะไคร่น้ำขึ้นบนขน"
    },
    {
        "image_id": "pic_animal_027",
        "category": "Animals & Viral Creatures",
        "answer_name": "แมงกะพรุน (Jellyfish)",
        "accept_aliases": "แมงกะพรุน, Jellyfish, แมงกะพรุนไฟ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/44/Jelly_cck.jpg/800px-Jelly_cck.jpg",
        "hint": "สัตว์ทะเลลำตัวนิ่มใสเรืองแสง ลอยล่องตามกระแสน้ำ และมีหนวดยาวพร้อมเข็มพิษ"
    },
    {
        "image_id": "pic_animal_028",
        "category": "Animals & Viral Creatures",
        "answer_name": "หมีขั้วโลก (Polar Bear)",
        "accept_aliases": "หมีขั้วโลก, Polar Bear, หมีขาว",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/66/Polar_Bear_-_Alaska_%28cropped%29.jpg/800px-Polar_Bear_-_Alaska_%28cropped%29.jpg",
        "hint": "หมีตัวยักษ์ใหญ่ขนหนาสีขาว ว่ายน้ำเก่ง อาศัยอยู่ท่ามกลางธารน้ำแข็งขั้วโลกเหนือ"
    },
    {
        "image_id": "pic_animal_029",
        "category": "Animals & Viral Creatures",
        "answer_name": "ผึ้ง (Bee)",
        "accept_aliases": "ผึ้ง, Bee, ตัวผึ้ง",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4d/Apis_mellifera_Western_honey_bee.jpg/800px-Apis_mellifera_Western_honey_bee.jpg",
        "hint": "แมลงมีปีกตัวลายสีเหลืองสลับดำ บินตอมเกสรดอกไม้และผลิตน้ำผึ้งหวานในรัง"
    },
    {
        "image_id": "pic_animal_030",
        "category": "Animals & Viral Creatures",
        "answer_name": "แมวส้ม (Orange Tabby Cat)",
        "accept_aliases": "แมวส้ม, แมว, แมวลายส้ม, Cat, การ์ฟิลด์, เจ้าแมวส้ม",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b6/Felis_catus-cat_on_snow.jpg/800px-Felis_catus-cat_on_snow.jpg",
        "hint": "มีมแมวยอดฮิต ขนสีส้มลายสลิด ตัวตึงประจำซอย อ้วนท้วน ขี้อ้อน และมักสร้างวีรกรรมแสบๆ"
    },

    # ==========================================================================
    # 7. Everyday Items (30 items - Obvious Daily Objects)
    # ==========================================================================
    {
        "image_id": "pic_item_001",
        "category": "Everyday Items",
        "answer_name": "ยาดม (Inhaler)",
        "accept_aliases": "ยาดม, ยาดมโป๊ยเซียน, โป๊ยเซียน, Inhaler, Poy-Sian, Poysian, ยาดมสองรู",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Poy-Sian_inhaler.jpg/800px-Poy-Sian_inhaler.jpg",
        "hint": "หลอดยาดมกระบอกสองชั้นแถบสี ใช้ดมใช้ทาในหลอดเดียวกัน ไอเทมคู่กายคนไทยทุกกระเป๋า"
    },
    {
        "image_id": "pic_item_002",
        "category": "Everyday Items",
        "answer_name": "ปลั๊กพ่วง (Power Strip)",
        "accept_aliases": "ปลั๊กพ่วง, รางปลั๊กไฟ, ปลั๊กสามตา, Power Strip, ปลั๊กต่อ, ปลั๊ก",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b2/Power_strip_with_switch.jpg/800px-Power_strip_with_switch.jpg",
        "hint": "รางจ่ายกระแสไฟฟ้ามีหลายเต้ารับ พร้อมสวิตช์เปิดปิดไฟสีแดงและสายไฟยาว"
    },
    {
        "image_id": "pic_item_003",
        "category": "Everyday Items",
        "answer_name": "บะหมี่ถ้วย (Cup Noodles)",
        "accept_aliases": "บะหมี่ถ้วย, มาม่าคัพ, Cup Noodles, บะหมี่คัพ, ถ้วยบะหมี่, มาม่าถ้วย, มาม่า",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d5/Cup_Noodle_shrimp.jpg/800px-Cup_Noodle_shrimp.jpg",
        "hint": "ถ้วยกระดาษใส่เส้นบะหมี่แห้ง มีฝาฟอยล์ปิด เติมน้ำร้อนหักส้อมพลาสติกรอ 3 นาที"
    },
    {
        "image_id": "pic_item_004",
        "category": "Everyday Items",
        "answer_name": "ไม้แขวนเสื้อ (Clothes Hanger)",
        "accept_aliases": "ไม้แขวนเสื้อ, Clothes Hanger, ไม้แขวนผ้า, ไม้แขวน",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b5/Coat_hanger.jpg/800px-Coat_hanger.jpg",
        "hint": "อุปกรณ์พลาสติกหรือลวดรูปสามเหลี่ยม มีตะขอเกี่ยวตรงกลางสำหรับตากและแขวนเสื้อผ้าในตู้"
    },
    {
        "image_id": "pic_item_005",
        "category": "Everyday Items",
        "answer_name": "ที่เย็บกระดาษ / แม็ก (Stapler)",
        "accept_aliases": "แม็ก, ที่เย็บกระดาษ, แม็กเย็บกระดาษ, Stapler, ตัวแม็ก",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Stapler_Rexel.jpg/800px-Stapler_Rexel.jpg",
        "hint": "อุปกรณ์สำนักงานโลหะสปริงกด ใส่ลวดเย็บเบอร์ 10 ใช้รวมปึกกระดาษเข้าด้วยกัน"
    },
    {
        "image_id": "pic_item_006",
        "category": "Everyday Items",
        "answer_name": "กรรไกรตัดเล็บ (Nail Clipper)",
        "accept_aliases": "กรรไกรตัดเล็บ, Nail Clipper, ที่ตัดเล็บ, มีดตัดเล็บ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/20/Nail_clippers.jpg/800px-Nail_clippers.jpg",
        "hint": "อุปกรณ์สแตนเลสมีคานงัดประกบคู่ใบมีดโค้ง ใช้สำหรับตัดแต่งเล็บมือและเล็บเท้า"
    },
    {
        "image_id": "pic_item_007",
        "category": "Everyday Items",
        "answer_name": "แปรงสีฟัน (Toothbrush)",
        "accept_aliases": "แปรงสีฟัน, Toothbrush, แปรงฟัน",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Toothbrush_macro.jpg/800px-Toothbrush_macro.jpg",
        "hint": "ด้ามจับยาวพร้อมหัวแปรงขนไนลอนนุ่ม ใช้ทำความสะอาดช่องปากร่วมกับยาสีฟันเช้า-เย็น"
    },
    {
        "image_id": "pic_item_008",
        "category": "Everyday Items",
        "answer_name": "กรรไกร (Scissors)",
        "accept_aliases": "กรรไกร, Scissors, กรรไกรตัดกระดาษ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/74/Scissors_with_plastic_handles.jpg/800px-Scissors_with_plastic_handles.jpg",
        "hint": "เครื่องมือตัดที่มีใบมีดคมสองเล่มยึดจุดหมุนตรงกลาง พร้อมด้ามจับห่วงสองข้างสำหรับสอดนิ้ว"
    },
    {
        "image_id": "pic_item_009",
        "category": "Everyday Items",
        "answer_name": "ร่ม (Umbrella)",
        "accept_aliases": "ร่ม, ร่มพับ, Umbrella, ร่มกันฝน, ร่มกันแดด",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Folded_umbrella.jpg/800px-Folded_umbrella.jpg",
        "hint": "อุปกรณ์กันแดดกันฝนที่มีโครงก้านยืดหดได้ กางออกเป็นทรงโดมกันหยดน้ำฝน"
    },
    {
        "image_id": "pic_item_010",
        "category": "Everyday Items",
        "answer_name": "แว่นตา (Eyeglasses)",
        "accept_aliases": "แว่นตา, แว่น, Glasses, Eyeglasses, แว่นสายตา",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4b/Glasses_front.jpg/800px-Glasses_front.jpg",
        "hint": "เลนส์ใสสองข้างพร้อมกรอบและขาแว่นสำหรับเกี่ยวหู สวมใส่บนใบหน้าช่วยการมองเห็น"
    },
    {
        "image_id": "pic_item_011",
        "category": "Everyday Items",
        "answer_name": "ช้อนส้อม (Spoon and Fork)",
        "accept_aliases": "ช้อนส้อม, ช้อน, ส้อม, Spoon and Fork, ช้อนกับส้อม",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4c/Spoon_and_fork.jpg/800px-Spoon_and_fork.jpg",
        "hint": "คู่หูอุปกรณ์รับประทานอาหารบนโต๊ะ ช้อนทรงรีไว้ตักข้าว ส้อมซี่แหลมไว้ช่วยเขี่ยและจิ้มอาหาร"
    },
    {
        "image_id": "pic_item_012",
        "category": "Everyday Items",
        "answer_name": "ตะเกียบ (Chopsticks)",
        "accept_aliases": "ตะเกียบ, Chopsticks, ไม้ตะเกียบ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/Chopsticks.jpg/800px-Chopsticks.jpg",
        "hint": "แท่งไม้หรือพลาสติกเรียวยาวสองก้าน ใช้คีบเส้นก๋วยเตี๋ยว ลูกชิ้น หรืออาหารเอเชีย"
    },
    {
        "image_id": "pic_item_013",
        "category": "Everyday Items",
        "answer_name": "นาฬิกาข้อมือ (Wristwatch)",
        "accept_aliases": "นาฬิกาข้อมือ, นาฬิกา, Watch, Wristwatch",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/29/Wristwatch.jpg/800px-Wristwatch.jpg",
        "hint": "อุปกรณ์บอกเวลาหน้าปัดกลมมีเข็มสั้นเข็มยาว พร้อมสายหนังหรือโลหะรัดรอบข้อมือ"
    },
    {
        "image_id": "pic_item_014",
        "category": "Everyday Items",
        "answer_name": "รองเท้าแตะ (Slippers / Flip-flops)",
        "accept_aliases": "รองเท้าแตะ, รองเท้า, แตะ, ช้างดาว, Flip-flops, Slippers, รองเท้าคีบ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/18/Pair_of_flip-flops.jpg/800px-Pair_of_flip-flops.jpg",
        "hint": "รองเท้ายางหูหนีบหรือแบบสวม ใส่สบาย ระบายอากาศดี ขวัญใจคนไทยในวันสบายๆ"
    },
    {
        "image_id": "pic_item_015",
        "category": "Everyday Items",
        "answer_name": "พัดลม (Electric Fan)",
        "accept_aliases": "พัดลม, พัดลมตั้งโต๊ะ, Fan, Electric Fan, พัดลมตั้งพื้น",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7b/Electric_desk_fan.jpg/800px-Electric_desk_fan.jpg",
        "hint": "เครื่องใช้ไฟฟ้าประจำบ้านที่มีใบพัดหมุนเป่าลมเย็นและปุ่มปรับส่ายหน้าไปมาแก้ร้อน"
    },
    {
        "image_id": "pic_item_016",
        "category": "Everyday Items",
        "answer_name": "หม้อหุงข้าว (Rice Cooker)",
        "accept_aliases": "หม้อหุงข้าว, Rice Cooker, หม้อข้าว",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/05/Electric_rice_cooker.jpg/800px-Electric_rice_cooker.jpg",
        "hint": "เครื่องใช้ไฟฟ้าในครัวเรือน ใส่น้ำกดสวิตช์ปุ่มเดียว ข้าวสุกหอมกรุ่นตัดเข้าโหมดอุ่นอัตโนมัติ"
    },
    {
        "image_id": "pic_item_017",
        "category": "Everyday Items",
        "answer_name": "ตู้เย็น (Refrigerator)",
        "accept_aliases": "ตู้เย็น, Refrigerator, Fridge",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4b/Refrigerator_open.jpg/800px-Refrigerator_open.jpg",
        "hint": "เครื่องใช้ไฟฟ้าขนาดใหญ่สำหรับแช่ผัก ผลไม้ น้ำดื่มให้เย็นฉ่ำ และช่องแช่แข็งทำน้ำแข็งก้อน"
    },
    {
        "image_id": "pic_item_018",
        "category": "Everyday Items",
        "answer_name": "ไดร์เป่าผม (Hair Dryer)",
        "accept_aliases": "ไดร์เป่าผม, ไดร์, Hair Dryer, ที่เป่าผม",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1e/Hair_dryer.jpg/800px-Hair_dryer.jpg",
        "hint": "อุปกรณ์เป่าลมร้อนด้ามจับคล้ายปืน ใช้เป่าผมให้แห้งสนิทและจัดแต่งทรงหลังสระผม"
    },
    {
        "image_id": "pic_item_019",
        "category": "Everyday Items",
        "answer_name": "รีโมท (Remote Control)",
        "accept_aliases": "รีโมท, รีโมททีวี, รีโมทแอร์, Remote, Remote Control, รีโมต",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/90/Air_conditioner_remote_control.jpg/800px-Air_conditioner_remote_control.jpg",
        "hint": "แท่งควบคุมอุปกรณ์ไฟฟ้าไร้สาย มีปุ่มยางกดเปิดปิดสีแดงและปุ่มปรับเพิ่มลดระดับเสียงหรืออุณหภูมิ"
    },
    {
        "image_id": "pic_item_020",
        "category": "Everyday Items",
        "answer_name": "เตารีด (Clothes Iron)",
        "accept_aliases": "เตารีด, เตารีดไอน้ำ, Iron, Clothes Iron",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/69/Electric_steam_iron.jpg/800px-Electric_steam_iron.jpg",
        "hint": "เครื่องใช้ไฟฟ้าแผ่นโลหะรูปสามเหลี่ยมด้านล่าง พ่นความร้อนและไอน้ำรีดรอยยับบนเสื้อผ้าให้เรียบกริบ"
    },
    {
        "image_id": "pic_item_021",
        "category": "Everyday Items",
        "answer_name": "ไม้กวาด (Broom)",
        "accept_aliases": "ไม้กวาด, ไม้กวาดดอกหญ้า, Broom",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/23/Broom_straw.jpg/800px-Broom_straw.jpg",
        "hint": "ด้ามจับยาวปลายมัดดอกหญ้า ใช้ปัดกวาดฝุ่นผงและเศษขยะบนพื้นบ้านคู่กับที่โกยขยะ"
    },
    {
        "image_id": "pic_item_022",
        "category": "Everyday Items",
        "answer_name": "แก้วเก็บความเย็น (Tumbler)",
        "accept_aliases": "แก้วเก็บความเย็น, แก้วเยติ, Tumbler, กระติกน้ำ, แก้วน้ำสแตนเลส, กระติกน้ำสุญญากาศ",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/27/Stainless_steel_tumbler.jpg/800px-Stainless_steel_tumbler.jpg",
        "hint": "แก้วน้ำสุญญากาศสแตนเลสสองชั้น มีฝาปิด เก็บน้ำแข็งและรักษาความเย็นได้ข้ามวันโดยไม่มีไอน้ำเกาะ"
    },
    {
        "image_id": "pic_item_023",
        "category": "Everyday Items",
        "answer_name": "พาวเวอร์แบงค์ (Power Bank)",
        "accept_aliases": "พาวเวอร์แบงค์, Power Bank, แบตสำรอง, เพาเวอร์แบงค์, แบตเตอรี่สำรอง",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e4/Portable_power_bank.jpg/800px-Portable_power_bank.jpg",
        "hint": "อุปกรณ์ก้อนแบตเตอรี่พกพา มีพอร์ต USB และไฟบอกสถานะแบตเตอรี่ ใช้ชาร์จโทรศัพท์มือถือนอกบ้าน"
    },
    {
        "image_id": "pic_item_024",
        "category": "Everyday Items",
        "answer_name": "เทปลบคำผิด (Correction Tape)",
        "accept_aliases": "เทปลบคำผิด, ลิควิดเทป, Correction Tape, เทปลบ, ลิควิดเปเปอร์, ลิควิด",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/05/Correction_tape_dispenser.jpg/800px-Correction_tape_dispenser.jpg",
        "hint": "ตลับพลาสติกกลิ้งฟิล์มสีขาวทับรอยหมึกปากกาแห้งสนิททันที ไม่ต้องรอแห้งเหมือนน้ำยา"
    },
    {
        "image_id": "pic_item_025",
        "category": "Everyday Items",
        "answer_name": "กระดาษทิชชู่ (Tissue Paper)",
        "accept_aliases": "ทิชชู่, กระดาษทิชชู่, กระดาษชำระ, Tissue, ทิชชู",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9f/Toilet_paper_roll.jpg/800px-Toilet_paper_roll.jpg",
        "hint": "ม้วนหรือแผ่นกระดาษสีขาวเนื้อนุ่ม ใช้ซับน้ำและเช็ดทำความสะอาดสิ่งสกปรกทั่วไป"
    },
    {
        "image_id": "pic_item_026",
        "category": "Everyday Items",
        "answer_name": "มีดคัตเตอร์ (Utility Knife)",
        "accept_aliases": "คัตเตอร์, มีดคัตเตอร์, Utility Knife, ใบมีดคัตเตอร์, Box Cutter",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/05/Utility_knife_snap_blade.jpg/800px-Utility_knife_snap_blade.jpg",
        "hint": "มีดด้ามพลาสติกมีปุ่มสไลด์เลื่อนใบมีดเหล็กกล้าเป็นบั้งๆ ที่สามารถหักปลายใบมีดทิ้งเมื่อเริ่มทื่อได้"
    },
    {
        "image_id": "pic_item_027",
        "category": "Everyday Items",
        "answer_name": "ไฟแช็ก (Lighter)",
        "accept_aliases": "ไฟแช็ก, ไฟแช็ค, Lighter",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/77/Disposable_lighter.jpg/800px-Disposable_lighter.jpg",
        "hint": "อุปกรณ์จุดไฟขนาดพกพา กลิ้งลูกล้อประกายไฟหรือกดปุ่มเพื่อปล่อยเปลวไฟสำหรับจุดเทียนหรือเตาแก๊ส"
    },
    {
        "image_id": "pic_item_028",
        "category": "Everyday Items",
        "answer_name": "หวี (Hair Comb)",
        "accept_aliases": "หวี, หวีแปรง, Comb, Hair Comb",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/23/Plastic_comb.jpg/800px-Plastic_comb.jpg",
        "hint": "อุปกรณ์พลาสติกมีซี่ฟันเรียงเป็นแถว ใช้สางผมแก้ผมพันกันและจัดทรงผมให้เรียบร้อย"
    },
    {
        "image_id": "pic_item_029",
        "category": "Everyday Items",
        "answer_name": "กระจกเงา (Mirror)",
        "accept_aliases": "กระจก, กระจกเงา, กระจกส่องหน้า, Mirror",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/10/Hand_mirror.jpg/800px-Hand_mirror.jpg",
        "hint": "แผ่นแก้วฉาบปรอทด้านหลังสะท้อนภาพตัวเอง ไว้ส่องแต่งหน้า หวีผม และตรวจความเรียบร้อยของเครื่องแต่งกาย"
    },
    {
        "image_id": "pic_item_030",
        "category": "Everyday Items",
        "answer_name": "กระบอกฉีดน้ำ (Spray Bottle)",
        "accept_aliases": "กระบอกฉีดน้ำ, ฟ็อกกี้, Foggy, Spray Bottle, ขวดสเปรย์",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/36/Plastic_spray_bottle.jpg/800px-Plastic_spray_bottle.jpg",
        "hint": "ขวดพลาสติกพร้อมหัวฉีดแบบไกปืนบีบพ่นละอองน้ำ ใช้ฉีดพรมผ้ารีดผ้าหรือรดน้ำต้นไม้กระถาง"
    }
]

CATEGORY_METADATA = [
    {
        "category": "Anime & Manga",
        "count": 30,
        "id_range": "pic_anime_001 - pic_anime_030",
        "description": "อนิเมะและมังงะเรื่องดังระดับปรากฏการณ์ที่คนไทยคุ้นเคยสูงสุด",
        "sample": "โดราเอมอน, วันพีซ, โคนัน, โปเกมอน, ชินจัง, สแลมดังก์"
    },
    {
        "category": "K-Pop & T-Pop Idols",
        "count": 30,
        "id_range": "pic_kpop_001 - pic_kpop_030",
        "description": "วงไอดอลระดับแม่เหล็กแห่งยุค ทั้งบอยกรุ๊ปและเกิร์ลกรุ๊ปที่แมสเป็นวงกว้าง",
        "sample": "BLACKPINK, BTS, TWICE, NewJeans, 4EVE, PROXIE, BUS"
    },
    {
        "category": "Thai Celebs & Artists",
        "count": 30,
        "id_range": "pic_celeb_001 - pic_celeb_030",
        "description": "ซูเปอร์สตาร์ ดารา และศิลปินคนดังระดับตำนานของไทยที่คนทุกวัยรู้จัก",
        "sample": "ลิซ่า, ณเดชน์, ญาญ่า, พี่เบิร์ด, หม่ำ จ๊กมก, พี่ตูน, หนุ่ม กรรชัย"
    },
    {
        "category": "Movies & Series",
        "count": 30,
        "id_range": "pic_movie_001 - pic_movie_030",
        "description": "ภาพยนตร์และซีรีส์บล็อกบัสเตอร์ระดับโลกและหนังไทยร้อยล้านตลอดกาล",
        "sample": "แฮร์รี่ พอตเตอร์, ไททานิค, สตาร์ วอร์ส, บุพเพสันนิวาส, โฟรเซ่น"
    },
    {
        "category": "Food & Snacks",
        "count": 30,
        "id_range": "pic_food_001 - pic_food_030",
        "description": "อาหารไทยยอดนิยมและขนมขบเคี้ยวซิกเนเจอร์ที่พบเห็นได้ทุกวัน",
        "sample": "ส้มตำ, ต้มยำกุ้ง, ผัดกะเพรา, ชาไทย, ทุเรียน, เลย์, มาม่า"
    },
    {
        "category": "Animals & Viral Creatures",
        "count": 30,
        "id_range": "pic_animal_001 - pic_animal_030",
        "description": "สัตว์สากลที่เป็นเอกลักษณ์ชัดเจน และสัตว์ไวรัลน่ารักระดับโลก (ไม่ใช้สายพันธุ์ย่อยที่คลุมเครือ)",
        "sample": "ช้าง, ยีราฟ, ม้าลาย, หมูเด้ง, คาปิบารา, แพนด้า, สิงโต"
    },
    {
        "category": "Everyday Items",
        "count": 30,
        "id_range": "pic_item_001 - pic_item_030",
        "description": "ของใช้ใกล้ตัวและเครื่องใช้ไฟฟ้าในชีวิตประจำวัน (ทายง่าย ตรงไปตรงมา)",
        "sample": "ยาดม, ปลั๊กพ่วง, แปรงสีฟัน, ร่ม, แว่นตา, ตู้เย็น, พัดลม"
    }
]

def main():
    print(f"=== Validating {len(MASTER_PICTURE_DATA)} Picture Reveal Trivia Questions ===")
    
    # 1. Assertions
    assert len(MASTER_PICTURE_DATA) == 210, f"Expected exactly 210 items, got {len(MASTER_PICTURE_DATA)}"
    
    seen_ids = set()
    category_counts = {}
    for item in MASTER_PICTURE_DATA:
        iid = item["image_id"]
        cat = item["category"]
        assert iid not in seen_ids, f"Duplicate image_id found: {iid}"
        seen_ids.add(iid)
        
        category_counts[cat] = category_counts.get(cat, 0) + 1
        assert len(item["answer_name"]) > 0, f"Missing answer_name in {iid}"
        assert len(item["accept_aliases"]) > 0, f"Missing accept_aliases in {iid}"
        assert item["image_url"].startswith("http"), f"Invalid image_url in {iid}"
        assert len(item["hint"]) > 0, f"Missing hint in {iid}"

    print(f"Categories Breakdown (Total {len(category_counts)} categories):")
    for cat, cnt in category_counts.items():
        print(f"  - {cat}: {cnt} items")
        assert cnt == 30, f"Category '{cat}' does not have exactly 30 items (has {cnt})"

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    # 2. Export JSON
    json_path = os.path.join(data_dir, "Picture_MasterData.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(MASTER_PICTURE_DATA, f, ensure_ascii=False, indent=2)
    print(f"SUCCESS Saved JSON: {json_path} ({len(MASTER_PICTURE_DATA)} items)")

    # 3. Export Excel (Picture_MasterData.xlsx)
    wb = Workbook()

    # --- Sheet 1: Picture_Reveal (Main Table) ---
    ws_main = wb.active
    ws_main.title = "Picture_Reveal"
    ws_main.views.sheetView[0].showGridLines = True

    headers = ["image_id", "category", "answer_name", "accept_aliases", "image_url", "hint"]

    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    center_align = Alignment(horizontal="center", vertical="center")
    left_align = Alignment(horizontal="left", vertical="center")
    thin_border = Border(
        left=Side(style="thin", color="D9D9D9"),
        right=Side(style="thin", color="D9D9D9"),
        top=Side(style="thin", color="D9D9D9"),
        bottom=Side(style="thin", color="D9D9D9"),
    )

    ws_main.append(headers)
    ws_main.row_dimensions[1].height = 28

    for col_idx in range(1, len(headers) + 1):
        cell = ws_main.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center_align
        cell.border = thin_border

    zebra_fill = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")
    white_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    regular_font = Font(name="Segoe UI", size=10, color="1F2937")
    id_font = Font(name="Segoe UI", size=10, bold=True, color="1F4E79")
    answer_font = Font(name="Segoe UI", size=10, bold=True, color="111827")
    url_font = Font(name="Segoe UI", size=9, color="2563EB", underline="single")

    for row_idx, item in enumerate(MASTER_PICTURE_DATA, 2):
        row_data = [
            item["image_id"],
            item["category"],
            item["answer_name"],
            item["accept_aliases"],
            item["image_url"],
            item["hint"]
        ]
        ws_main.append(row_data)
        ws_main.row_dimensions[row_idx].height = 24
        fill = zebra_fill if row_idx % 2 == 0 else white_fill

        for col_idx in range(1, len(headers) + 1):
            cell = ws_main.cell(row=row_idx, column=col_idx)
            cell.fill = fill
            cell.border = thin_border

            if col_idx == 1:
                cell.font = id_font
                cell.alignment = center_align
            elif col_idx == 2:
                cell.font = regular_font
                cell.alignment = center_align
            elif col_idx == 3:
                cell.font = answer_font
                cell.alignment = left_align
            elif col_idx == 4:
                cell.font = regular_font
                cell.alignment = left_align
            elif col_idx == 5:
                cell.font = url_font
                cell.alignment = left_align
            elif col_idx == 6:
                cell.font = regular_font
                cell.alignment = left_align

    ws_main.column_dimensions["A"].width = 16
    ws_main.column_dimensions["B"].width = 24
    ws_main.column_dimensions["C"].width = 32
    ws_main.column_dimensions["D"].width = 46
    ws_main.column_dimensions["E"].width = 65
    ws_main.column_dimensions["F"].width = 54

    # --- Sheet 2: Category_Summary ---
    ws_sum = wb.create_sheet(title="Category_Summary")
    ws_sum.views.sheetView[0].showGridLines = True

    sum_headers = ["category", "count", "id_range", "description", "sample_answers"]
    ws_sum.append(sum_headers)
    ws_sum.row_dimensions[1].height = 28

    sum_header_fill = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid")
    for col_idx in range(1, len(sum_headers) + 1):
        c = ws_sum.cell(row=1, column=col_idx)
        c.fill = sum_header_fill
        c.font = header_font
        c.alignment = center_align
        c.border = thin_border

    for row_idx, meta in enumerate(CATEGORY_METADATA, 2):
        row_data = [
            meta["category"],
            meta["count"],
            meta["id_range"],
            meta["description"],
            meta["sample"]
        ]
        ws_sum.append(row_data)
        ws_sum.row_dimensions[row_idx].height = 24
        fill = zebra_fill if row_idx % 2 == 0 else white_fill

        for col_idx in range(1, len(sum_headers) + 1):
            cell = ws_sum.cell(row=row_idx, column=col_idx)
            cell.fill = fill
            cell.border = thin_border
            if col_idx in [1, 3]:
                cell.font = regular_font
                cell.alignment = center_align
            elif col_idx == 2:
                cell.font = id_font
                cell.alignment = center_align
            else:
                cell.font = regular_font
                cell.alignment = left_align

    ws_sum.column_dimensions["A"].width = 26
    ws_sum.column_dimensions["B"].width = 12
    ws_sum.column_dimensions["C"].width = 28
    ws_sum.column_dimensions["D"].width = 45
    ws_sum.column_dimensions["E"].width = 40

    excel_path = os.path.join(data_dir, "Picture_MasterData.xlsx")
    wb.save(excel_path)
    print(f"SUCCESS Saved Excel: {excel_path}")
    print(f"SUCCESS: All 210 Picture Reveal questions generated and verified perfectly!")

if __name__ == "__main__":
    main()
