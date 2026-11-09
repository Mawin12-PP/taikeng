# รายงานตรวจข้อมูลเพลง (Music_MasterData, 593 เพลง)

ตรวจเทียบกับ iTunes Search API (ชื่อเพลง ศิลปิน ปี แนว ปก ไฟล์เสียง) และตรวจความสอดคล้องภายใน **ยังไม่ได้แก้ข้อมูลใดๆ** รอคุณตัดสินข้อที่ไม่แน่ใจ

## ผลรวม
- ไฟล์เสียงตรงกับเพลงใน iTunes เป๊ะ: 568 / 593 เพลง (ชื่อเพลงตรง ยกเว้น 12 เพลงที่ iTunes ใช้ชื่ออังกฤษ/ต่างรูปแบบ ซึ่งเป็นแค่การสะกดต่างกัน)
- ปกตรงกับปกใน iTunes: 464 เพลง (ที่เหลือเป็นปกเวอร์ชันอื่นหรือมาจาก Deezer ตรวจอัตโนมัติไม่ได้)
- ไฟล์เสียงยืนยันไม่ได้: 25 เพลง (ด้านล่าง)
- ปีที่ปล่อยต่างจาก iTunes ตั้งแต่ 3 ปีขึ้นไป: 75 เพลง

## A. ปีที่ปล่อยผิด (มั่นใจ) 
มี 164 เพลงที่ปี = 2022 ซึ่งเป็นค่าเริ่มต้นของเพลงที่คัดมือ (135 เพลงเป็น `track_curated_*`) เพลงเก่าหลายเพลงจึงได้ปีและยุคผิด (เช่น Silly Fools, Pause, หิน เหล็ก ไฟ, Moderndog, ใหม่ เจริญปุระ) ใน 75 เพลงด้านล่าง 61 เพลงเป็นกรณีนี้ `iTunes` = ปีใน iTunes (บางเพลงเป็นปีของอัลบั้มรวมเพลงฮิต จึงอาจไม่ใช่ปีเพลงต้นฉบับ)

| id | ศิลปิน — เพลง | ปีเรา | ปี iTunes | อัลบั้มที่ iTunes |
|---|---|---|---|---|
| itunes_1793377411 | Loso — อมพระมาพูด | 1998 | 2004 | Bird-Sek |
| itunes_250984509 | คาราบาว — มหาลัย | 1984 | 1994 | รวมฮิตคาราบาวควายทอง 2 |
| itunes_250984291 | คาราบาว — เมด อิน ไทยแลนด์ | 1984 | 1994 | รวมฮิตคาราบาวควายทอง |
| itunes_250984573 | คาราบาว — บ้า | 1984 | 1994 | รวมฮิตคาราบาวควายทอง |
| itunes_419519502 | พงษ์สิทธิ์ คำภีร์ — ตลอดเวลา | 1992 | 2003 | รวมฮิต พงษ์สิทธิ์ คำภีร์ บันทึกคนเดินทาง |
| itunes_823108635 | พงษ์สิทธิ์ คำภีร์ — ใจบงการ | 1993 | 2014 | คำภีร์เพลงรัก Vol.1 |
| itunes_1016906402 | พงษ์สิทธิ์ คำภีร์ — อยู่ตรงนี้ | 1993 | 2014 | คำภีร์โคตรฮิต Vol. 1 |
| track_curated_074 | Lomosonic — ขอ | 2014 | 2023 | LOST FREQUENCIES |
| track_curated_075 | Lomosonic — ความรู้สึกของวันนี้ | 2016 | 2023 | LOST FREQUENCIES |
| track_curated_076 | Lomosonic — ถึงเวลา | 2013 | 2023 | LOST FREQUENCIES |
| track_curated_079 | Ammy The Bottom Blues — กำแพง | 2022 | 2016 | กำแพง - Single |
| track_curated_091 | 25hours — คนข้างๆ | 2022 | 2012 | Colour In White |
| track_curated_107 | Bodyslam — คราม | 2022 | 2010 | คราม |
| track_curated_109 | Bodyslam — เปราะบาง | 2022 | 2010 | คราม |
| track_curated_117 | Clash — โรคประจำตัว | 2022 | 2004 | CLASH ALL HITS |
| track_curated_121 | Clash — หนาว | 2022 | 2003 | SoundShake |
| track_curated_125 | Big Ass — ฝุ่น | 2022 | 2008 | LOVE |
| track_curated_126 | Big Ass — พรหมลิขิต | 2022 | 2006 | begins |
| track_curated_127 | Big Ass — ก่อนตาย | 2022 | 2005 | Big Ass: Since 1996 (10 Years Anniversary) |
| track_curated_129 | Silly Fools — ไหนว่าจะไม่หลอกกัน | 2022 | 1999 | BEST OF Silly Fools |
| track_curated_140 | Kala — เธอเป็นแฟนฉันแล้ว | 2022 | 2003 | My Name Is KALA |
| track_curated_159 | Stamp — แอบดี | 2022 | 2019 | แอบดี - Single |
| track_curated_163 | หิน เหล็ก ไฟ — หลงกล | 2022 | 1991 | คนยุคเหล็ก |
| track_curated_164 | หิน เหล็ก ไฟ — ศรัทธา | 2022 | 1993 | Never Say Die |
| track_curated_165 | หิน เหล็ก ไฟ — นางแมว | 2022 | 1993 | หิน เหล็ก ไฟ |
| track_curated_187 | Moderndog — บุษบา | 2022 | 2001 | Moderndog (Re-Master 2021) |
| track_curated_188 | Flure — ฤดูที่ฉันเหงา | 2022 | 2005 | Vanilla |
| track_curated_190 | Pause — ดาว | 2022 | 1999 | Mild |
| track_curated_191 | Pause — ความลับ | 2022 | 1999 | Mild |
| track_curated_192 | Pause — ที่ว่าง | 2022 | 1996 | Bakery Best Selection Pause |
| track_curated_194 | Paradox — ซักซี๊ดนึง (SuckSeed) | 2022 | 2011 | เพลงประกอบภาพยนตร์ SuckSeed ห่วยขั้นเทพ |
| track_curated_196 | Pause — ข้อความ | 2022 | 1999 | Bakery Best Selection Pause |
| track_curated_207 | 3.2.1 — แค่ที่รัก | 2022 | 2010 | 3.2.1 โคตะระ มันDay |
| track_curated_215 | Four-Mod — รักได้รักไปแล้ว | 2022 | 2009 | WE WILL LOVE U |
| track_curated_218 | D2B — ต่อหน้าฉัน (เธอทำอย่างนั้นได้อย่างไร) | 2022 | 2001 | D2B |
| track_curated_219 | D2B — ซ่าส์...(สั่นๆ) | 2022 | 2001 | D2B |
| track_curated_224 | เจมส์ เรืองศักดิ์ — ไม่อาจเปลี่ยนใจ | 1997 | 1990 | Siren Love |
| track_curated_230 | Endorphine — ภาพลวงตา | 2022 | 2007 | ภาพลวงตา |
| track_curated_237 | ใหม่ เจริญปุระ — แพ้ใจ | 2022 | 1998 | Mai แผลงฤทธิ์ |
| track_curated_238 | ใหม่ เจริญปุระ — เสียใจได้ยินไหม | 2022 | 1992 | Mai ความลับสุดขอบฟ้า |
| track_curated_250 | บี้ สุกฤษฎิ์ — จังหวะหัวใจ | 2022 | 2008 | BIE I Love U 2 |
| track_curated_254 | แอม เสาวลักษณ์ — ครึ่งหนึ่งของชีวิต | 2022 | 2005 | May Love Remain |
| track_curated_256 | บอย โกสิยพงษ์ — เจ้าหญิง | 1995 | 2018 | Rhythm & Boyd (24 Yrs. After) |
| track_curated_260 | บอย โกสิยพงษ์ — เหมือนเคย | 2022 | 2003 | Million Ways to Love - Part I |
| track_curated_265 | สุชาติ ชวางกูร — ใจรัก | 1983 | 2001 | Love Songs Compilation |
| track_curated_270 | Endorphine — สิ่งสำคัญ | 2022 | 2004 | พริก |
| track_curated_271 | Endorphine — น้ำเต็มแก้ว | 2022 | 2005 | DA Endorphine Feeling Love |
| track_curated_274 | Triumphs Kingdom — ผ้าเช็ดหน้า | 1999 | 2008 | Back To the Dojo City |
| track_curated_290 | เบิ้ล ปทุมราช — อ้ายมีเหตุผล | 2022 | 2015 | อ้ายมีเหตุผล - Single |
| track_curated_291 | เบิ้ล ปทุมราช — เฟสก็หายไลน์ก็เงียบ | 2022 | 2016 | เฟสก็หายไลน์ก็เงียบ - Single |
| track_curated_296 | เต้ย อภิวัฒน์ — อยู่บ่ได้ | 2022 | 2019 | อยู่บ่ได้ - Single |
| track_curated_298 | ต่าย อรทัย — สิเทน้อง ให้บอกแน | 2022 | 2017 | ชุดที่ 11 ฝากพรุ่งนี้ไว้กับอ้าย |
| track_curated_299 | ต่าย อรทัย — ดอกหญ้าในป่าปูน | 2022 | 2002 | ชุดที่ 1 ดอกหญ้าในป่าปูน |
| track_curated_301 | มนต์แคน แก่นคูน — คำว่าฮักกัน มันเหี่ยถิ่มไส | 2022 | 2016 | มนต์แคน แก่นคูน ชุดที่ 7 ให้เขารักเธอ เหมือนเธอรักเขา |
| track_curated_304 | ไมค์ ภิรมย์พร — กลับคำสาหล่า | 2022 | 2017 | กลับคำสาหล่า - Single |
| track_curated_307 | ไผ่ พงศธร — รักแท้บ่ได้แปลว่าโง่ | 2022 | 2017 | ไผ่ พงศธร ชุดที่ 10 รักแท้บ่ได้แปลว่าโง่ |
| track_curated_308 | ไผ่ พงศธร — คนบ้านเดียวกัน | 2022 | 1997 | ชุดที่ 3 อยากบอกว่าอ้ายเหงา |
| track_curated_309 | ไผ่ พงศธร — ไม่มีข้อแม้ตั้งแต่เริ่มต้น | 2022 | 2014 | ชุดที่ 9 อยากเป็นใครคนนั้นที่เธอฝันถึง |
| track_curated_311 | ตั๊กแตน ชลดา — ไม่ใช่แฟนทำแทนไม่ได้ | 2022 | 2007 | ชุดที่ 2 ถนนค้นฝัน |
| track_curated_312 | ตั๊กแตน ชลดา — จิรักหรือจิหลอก | 2022 | 2007 | ชุดที่ 2 ถนนค้นฝัน |
| track_curated_313 | ตั๊กแตน ชลดา — แฟนเก็บ | 2022 | 2008 | ชุดที่ 3 ดอกนีออนบานค่ำ |
| track_curated_314 | แช่ม แช่มรัมย์ — กรุณาฟังให้จบ | 2022 | 2011 | ชุดที่ 8 กรุณาฟังให้จบ |
| track_curated_315 | หญิงลี ศรีจุมพล — หญิงลั้ลลา | 2022 | 2013 | มัน แซบ เว่อร์ ชุดที่ 2 |
| track_curated_318 | บอย พนมไพร — ทดเวลาบาดเจ็บ | 2022 | 2017 | ทดเวลาบาดเจ็บ - Single |
| track_curated_323 | เนย ภัสวรรณ — ฝากใบลา | 2022 | 2018 | Fak Baila - Single |
| track_curated_324 | ปรีชา ปัดภัย — แรกตั้งใจฮัก | 2022 | 2019 | แรกตั้งใจฮัก (From ไทบ้าน เดอะซีรีส์ 2 Part II) - Single |
| track_curated_325 | พี สะเดิด — สาวกระโปรงเหี่ยน | 2022 | 2005 | 20 ปี แกรมมี่ โกลด์ รักเธอ..เพราะเจอเพลงนี้ 1 |
| track_curated_326 | พี สะเดิด — รักคนโทรมาจังเลย | 2022 | 2008 | รวมเพลง สะเดิดฮิต จาก พี สะเดิด 2 |
| track_curated_333 | ต่าย อรทัย — ซังได้ซังแล้ว | 2022 | 2018 | ซังได้ซังแล้ว - Single |
| track_curated_360 | Harry Styles — Watermelon Sugar | 2022 | 2019 | Fine Line |
| track_curated_395 | Taylor Swift — Cruel Summer | 2022 | 2019 | Lover |
| track_curated_398 | Taylor Swift — Blank Space | 2022 | 2014 | 1989 (Deluxe Edition) |
| track_curated_403 | The Weeknd — Blinding Lights | 2022 | 2019 | After Hours (Deluxe) |
| track_curated_404 | The Weeknd — Starboy | 2022 | 2016 | Starboy |
| track_curated_405 | Ed Sheeran — Shape of You | 2022 | 2017 | ÷ (Deluxe) |

อีก 9 เพลงที่ปี 2022 ตรวจกับ iTunes ไม่ได้ และมี 50 เพลงที่ปีต่างกัน 1-2 ปี (ไม่ได้แก้ เพราะน่าจะเป็นปีออกซ้ำ)

## B. เพลงซ้ำ (มั่นใจ) 4 คู่ ใช้ไฟล์เสียงเดียวกัน
- itunes_1792849808 Paradox 'ซักซี้ดนึง' = track_curated_194
- itunes_1648086499 Anatomy Rabbit 'Extraordinary' = track_curated_067 'ธรรมดาแสนพิเศษ'
- track_expanded_fbecd82db8 ดา เอ็นโดรฟิน 'น้ำเต็มแก้ว' = track_curated_271 Endorphine
- track_expanded_e9528bb9f0 ดา เอ็นโดรฟิน 'สิ่งสำคัญ' = track_curated_270 Endorphine

## C. ไฟล์เสียงที่ยืนยันไม่ได้ (25 เพลง)
### C1. เจอชื่อเพลงใน iTunes แต่ไฟล์เสียงของเราคนละไฟล์ (15 เพลง)
- track_curated_322 กวาง จิรพรรณ — มักอ้ายหลายเด้อ: iTunes มีต้นฉบับเดียว (Kwang Jirapan) ใช้ไฟล์ของ iTunes แทนได้ [ผู้เล่นแจ้งว่าเสียงเป็นคนละเพลง]
- track_curated_335 จินตหรา พูนลาภ — เต่างอย: iTunes มีต้นฉบับ (Jintalar Poonlab) และเวอร์ชัน 'ลำเต้ยซิ่ง' ใช้ต้นฉบับแทนได้ [ผู้เล่นแจ้งว่าเป็นเพลงรีมิกซ์]
- itunes_1573272574 Lipta — แฟนผมน่ารัก: ใน iTunes ตัวที่พบเป็น (Cover)
- track_curated_021 F.HERO — กุหลาบ: พบเฉพาะ [Remix]
- track_curated_026 PiXXiE — ไม่ได้ก็ไม่เอา: พบเฉพาะ [Live]
- track_curated_115 Potato — ขอบคุณที่รักกัน: พบ Acoustic / Medium Version
- track_curated_249 ไอซ์ ศรัณยู — บุพเพสันนิวาส: พบเวอร์ชันเพลงประกอบละคร
- track_curated_258 บอย โกสิยพงษ์ — Live & Learn: พบเวอร์ชัน Live (feat. พงษ์สิทธิ์) และ Piano (feat. กมลา)
- track_curated_339 aespa — Dirty Work (ไฟล์เสียงอยู่ในเครื่อง /audio/...mp3), 341 Whiplash, 372 Armageddon, 394 ITZY Not Shy, 407 BTS Dynamite, 408 BTS Butter, 344 (G)I-DLE Super Lady: เจอหลายเวอร์ชัน (Remix/English/Live) ยืนยันต้นฉบับไม่ได้
### C2. ไม่เจอใน iTunes เลย (10 เพลง)
- track_expanded_f80d730928 บอย Peacemaker (feat. Boy Lomosonic) — พื้นที่ทับซ้อน
- track_curated_002 YOUNGOHM — นครดารา (iTunes สะกด 'Nakorn Dara' ชื่อภาษาไทยไม่ตรง)
- track_curated_020 Z9 — บทสรุปสุดท้าย
- track_curated_035 NONT TANONT — มีผลต่อหัวใจ (iTunes: MI PHON TOR HUA JAI)
- track_curated_070 TaitosmitH — แดงกับเขียว
- track_curated_078 Ammy The Bottom Blues — สหายสุรา
- track_curated_185 Moderndog — ก่อน (iTunes ไม่มีเพลงนี้ มีแต่ 'บางสิ่ง') [เคยมีบันทึกว่า ปกเพลงผิด แก้แล้ว]
- track_curated_209 FFK — MSN (^_^ )
- track_curated_252 พีท พล — ออเจ้าเอย
- track_curated_297 เต้ย อภิวัฒน์ — อีหล่าเอ๋ย (iTunes ได้ 'โอ้ยน้อ' คนละเพลง)

## D. ศิลปินที่ iTunes ระบุเป็นคนละคนกับของเรา (ไฟล์เสียงตรงแต่ชื่อศิลปินต่าง) ต้องดูว่าเป็นเพลง feat. หรือใส่ผิด
- itunes_1757700564 Mirrr — อยู่ได้แล้ว: iTunes = Lipta
- itunes_1645552567 Lipta — แฟนผมน่ารัก: iTunes = Bow Maylada (ตัว Lipta เวอร์ชันนี้เป็น Cover)
- itunes_1829958971 Tilly Birds — จำเก่ง: iTunes = F.HERO
- itunes_1871676594 Palmy — กลัวเครื่องบิน: iTunes = ILLSLICK
- itunes_6806213918 Earth Patravee — เศษ (Remain): iTunes = tinn
- itunes_1868878945 ก้อง ห้วยไร่ — โลกหลังความเศร้า (เพลงประกอบ สัปเหร่อ2): iTunes = Joey Phuwasit
- itunes_1541822168 / 1871420190 มาลีฮวนน่า: iTunes ระบุเป็นศิลปินรับเชิญ (ชิโอะ สกุลชัย / อาจารย์ไก่ มาลีฮวนน่า)
- อีก ~95 รายการต่างกันแค่ภาษา (ไทย/อังกฤษ) เช่น คาราบาว/Carabao ไม่ใช่ปัญหา

## E. ประเภทศิลปิน / เสียงร้อง (ข้อมูลของเรา เทียบกับความรู้ทั่วไป ไม่มีฐานข้อมูลภายนอกยืนยัน)
### E1. มั่นใจว่าผิด
- กลุ่มเค-ป็อป ติดป้าย `solo` ทั้งที่เป็นวง: aespa (10), IVE (6), (G)I-DLE (5), NewJeans (5), LE SSERAFIM (4), ITZY (2), ILLIT, BABYMONSTER, BTS (2)  ควรเป็น `group`
- Doja Cat, Silk Sonic ติดป้ายแนว `k-pop` ภาษา `kr` (ควรเป็น `western`, `en`) [ตรงกับ feedback เรื่อง Leave the Door Open]
- Silk Sonic เป็นดูโอ (ชาย) ไม่ใช่ solo
- Palmy เสียงร้องหญิง (เราใส่ male-vocal)
- BOWKYLION เป็นแร็ปเปอร์ชาย (เราใส่ female-vocal)
- Sarah Salola เสียงร้องหญิง (เราใส่ male), Bell Warisara เสียงร้องหญิง (เราใส่ male)
- Triumphs Kingdom เป็นวงเสียงชาย (เราใส่ solo + female)
- นิว จิ๋ว เป็นดูโอชาย-หญิง (เราใส่ male-vocal ควรเป็น mixed)
- วงที่ติด `solo`: 3.2.1, D2B, Four-Mod, Endorphine
- ศิลปินเดียวกัน ประเภทไม่ตรงกัน: 25hours, Three Man Down, Tilly Birds (วงหรือเดี่ยว), Stamp (เดี่ยวหรือวง), TAITOSMITH (วง) กับ TaitosmitH (เดี่ยว)
### E2. ไม่แน่ใจ ขอให้คุณตัดสิน
- LANDOKMAI (ดูโอ เสียงหญิง?) น่าจะเป็นชาย-หญิง = mixed หรือไม่
- Mirrr, Fellow Fellow, Lipta, Scrubb, SERIOUS BACON: ใช่ดูโอหรือเปล่า
- FFK, Colorpitch, เสือโคร่ง, pcm, หวาย: ประเภท/เสียงร้องถูกหรือไม่
- ROSÉ & Bruno Mars (ดูโอ mixed) ปัจจุบันเป็น solo, male

## F. แนวเพลง
### F1. มั่นใจ
- `rock` กับ `thai-rock` ใช้ปนกันกับวงเดียวกัน (Bodyslam, Potato, Silly Fools, Big Ass, Cocktail, Clash, Paradox) ควรรวมเป็น `thai-rock` สำหรับวงไทย
- `luk-thung` (2 เพลง) กับ `lukthung` (32 เพลง) สะกดต่างกัน ต้องรวม
- ดา เอ็นโดรฟิน: thai-rock บางเพลง t-pop บางเพลง
- 25hours, Three Man Down, Tilly Birds, NONT TANONT, Stamp มีบางเพลงเป็น hip-hop ทั้งที่ศิลปินเป็นอินดี้/ป๊อป
### F2. ไม่แน่ใจ
- ศิลปินใน `hip-hop` 60+ เพลง มีหลายคนที่เป็นป็อป/อาร์แอนด์บี เช่น Jeff Satur, Atom ชนกันต์, Musketeers, Only Monday, โอ๊ต ปราโมทย์ จะเก็บ hip-hop ไว้เฉพาะแร็ปจริงหรือไม่
- `phua-cheewit` (คาราบาว, พงษ์สิทธิ์, มาลีฮวนน่า) iTunes จัดเป็น Country ใช้ตามเดิมได้ใช่ไหม
- ฝั่งอีสาน `isan` (ก้อง ห้วยไร่, แซ็ค ชุมแพ) กับ `lukthung` ซ้อนกัน ต้องการแยกหรือรวม
- 'สบาย สบาย' ของเบิร์ด ธงไชย (ลูกกรุง/ป็อปยุค 80) ตอนนี้เป็น t-pop ผู้เล่นว่าแปลก จะเพิ่มแนว 'ลูกกรุง/เพลงเก่า' หรือไม่

## G. อื่นๆ
- ชื่อศิลปินแยกเป็นคนละรายการเพราะมี '(feat. ...)' และสะกดต่างกัน (194 รายการ แต่ศิลปินจริงน่าจะประมาณ 150) เช่น Lipta มี 6 รายการ, ดา เอ็นโดรฟิน/Da Endorphine/Endorphine, ANATOMY RABBIT/Anatomy Rabbit, THE TOYS/The TOYS ควรแยกฟิลด์ 'ศิลปินหลัก' กับ 'ศิลปินรับเชิญ'
- ฟิลด์ `tags` ของเพลงคัดมือ 207 เพลงไม่มีแนว/ประเภทศิลปิน/เสียงร้อง/ปี เกมไม่ได้ใช้ฟิลด์นี้ จึงไม่กระทบการเล่น
