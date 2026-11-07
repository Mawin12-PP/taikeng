# -*- coding: utf-8 -*-
"""Part 3: Modes 5 & 6 (100 Questions: ENG_201 to ENG_300).

- Mode 5: error_hunter (50 items: ENG_201 to ENG_250)
- Mode 6: echo_dictation (50 items: ENG_251 to ENG_300)
"""

PART3_QUESTIONS = []

# --- 5. error_hunter (50 items: ENG_201 to ENG_250) ---
ERROR_SPECS = [
    # 1-10
    ("don't", "Identify the underlined portion that contains a grammatical error:\n'The series [A: of lectures] presented by the visiting professor [B: don't] address the [C: underlying] causes of [D: inflation].'",
     "of lectures | don't | underlying | inflation", "Basic",
     "เฉลย: [B] 'don't' ผิดไวยากรณ์\n• ประธานแท้ของประโยคคือ 'The series' (เอกพจน์) แม้จะมีส่วนขยาย 'of lectures' คั่นอยู่ก็ตาม กริยาช่วยจึงต้องใช้ 'doesn't' ไม่ใช่ 'don't'"),

    ("more faster", "Spot the grammatical error in this sentence:\n'With the upgraded optical fiber network, data packets travel [A: significantly] [B: more faster] than [C: they did] [D: previously].'",
     "significantly | more faster | they did | previously", "Basic",
     "เฉลย: [B] 'more faster' ผิดไวยากรณ์\n• Double Comparative Error: 'fast' เป็นคำพยางค์เดียว ขั้นกว่าคือ 'faster' อยู่แล้ว ห้ามใส่ 'more' ซ้อนอีก"),

    ("informations", "Find the error in this corporate announcement:\n'Before attending the mandatory workshop, all participants [A: must submit] their [B: personal] [C: contact] [D: informations].'",
     "must submit | personal | contact | informations", "Basic",
     "เฉลย: [D] 'informations' ผิดไวยากรณ์\n• 'information' เป็นคำนามนับไม่ได้ (Uncountable Noun) ห้ามเติม -s และห้ามใช้รูปพหูพจน์"),

    ("extreme", "Identify the incorrect underlined word:\n'The executive committee debated the proposal [A: energetic] and [B: reached] an [C: extreme] unanimous [D: consensus].'",
     "energetic | reached | extreme | consensus", "Intermediate",
     "เฉลย: [C] 'extreme' ผิดไวยากรณ์\n• ต้องใช้รูปกริยาวิเศษณ์ 'extremely' เพื่อทำหน้าที่ขยายคำคุณศัพท์ 'unanimous' (Adverb modifies Adjective)"),

    ("equipments", "Spot the error in this construction inventory:\n'The site supervisor reported that the [A: heavy] [B: earthmoving] [C: equipments] [D: arrived] ahead of schedule.'",
     "heavy | earthmoving | equipments | arrived", "Basic",
     "เฉลย: [C] 'equipments' ผิดไวยากรณ์\n• 'equipment' (อุปกรณ์/เครื่องจักร) เป็น Uncountable Noun เสมอ ห้ามเติม -s"),

    ("furnitures", "Find the error in this interior design quote:\n'The antique boutique specializes in [A: selling] [B: handcrafted] [C: wooden] [D: furnitures].'",
     "selling | handcrafted | wooden | furnitures", "Basic",
     "เฉลย: [D] 'furnitures' ผิดไวยากรณ์\n• 'furniture' (เฟอร์นิเจอร์) เป็น Uncountable Noun ห้ามเติม -s หากต้องการบอกจำนวนให้ใช้ 'pieces of furniture'"),

    ("were", "Identify the error:\n'The CEO, accompanied by her senior vice presidents, [A: were] warmly [B: greeted] by [C: enthusiastic] investors at the [D: summit].'",
     "were | greeted | enthusiastic | summit", "Intermediate",
     "เฉลย: [A] 'were' ผิดไวยากรณ์\n• วลี 'accompanied by...' เป็นเพียง Prepositional Phrase เสริม ประธานแท้คือ 'The CEO' (เอกพจน์) กริยาจึงต้องเป็น 'was'"),

    ("hardly had no", "Spot the double negative error:\n'The rescue team [A: hardly had no] equipment left [B: when] the blizzard [C: struck] the mountain [D: outpost].'",
     "hardly had no | when | struck | outpost", "Intermediate",
     "เฉลย: [A] 'hardly had no' ผิดไวยากรณ์\n• Double Negative Error: 'hardly' มีความหมายเชิงปฏิเสธอยู่แล้ว (แทบจะไม่มี) ห้ามใช้คู่กับ 'no' ต้องแก้เป็น 'hardly had any'"),

    ("scarcely nothing", "Find the error:\n'After the flood receded, there was [A: scarcely nothing] [B: salvageable] inside the [C: flooded] basement [D: laboratory].'",
     "scarcely nothing | salvageable | flooded | laboratory", "Intermediate",
     "เฉลย: [A] 'scarcely nothing' ผิดไวยากรณ์\n• 'scarcely' เป็นคำเชิงปฏิเสธ ห้ามใช้ร่วมกับ 'nothing' ต้องแก้เป็น 'scarcely anything'"),

    ("advices", "Identify the grammatical mistake:\n'The financial consultant offered [A: several] practical [B: investment] [C: advices] to the [D: retiring] couple.'",
     "several | investment | advices | retiring", "Basic",
     "เฉลย: [C] 'advices' ผิดไวยากรณ์\n• 'advice' เป็นคำนามนับไม่ได้ ห้ามเติม -s หากต้องการบอกว่าหลายคำแนะนำให้ใช้ 'pieces of advice'"),

    # 11-20
    ("have", "Identify the error:\n'A wide variety of imported teas [A: are displayed], but the price [B: have] remained [C: relatively] [D: high].'",
     "are displayed | have | relatively | high", "Basic",
     "เฉลย: [B] 'have' ผิด\n• ประธานของประโยคหลังคือ 'the price' (เอกพจน์) กริยาจึงต้องใช้ 'has'"),

    ("badly", "Identify the error:\n'The freshly baked chocolate cookies [A: smelled] [B: badly], so [C: nobody] wanted to [D: taste] them.'",
     "smelled | badly | nobody | taste", "Intermediate",
     "เฉลย: [B] 'badly' ผิด\n• 'smell' ในที่นี้เป็น Linking Verb แสดงกลิ่น ต้องตามด้วย Adjective คือ 'bad' ไม่ใช่ Adverb 'badly'"),

    ("quick", "Spot the error:\n'She analyzed the complex spreadsheet data [A: quick] and [B: delivered] the report [C: directly] to the [D: manager].'",
     "quick | delivered | directly | manager", "Basic",
     "เฉลย: [A] 'quick' ผิด\n• กริยา 'analyzed' ต้องการ Adverb ขยาย จึงต้องแก้เป็น 'quickly'"),

    ("I", "Find the error:\n'Between you and [A: I], the board's decision [B: seems] [C: somewhat] [D: premature].'",
     "I | seems | somewhat | premature", "Intermediate",
     "เฉลย: [A] 'I' ผิด\n• หลัง Preposition ('Between') สรรพนามต้องอยู่ในรูปกรรม (Object pronoun) จึงต้องแก้เป็น 'Between you and me'"),

    ("less", "Spot the error:\n'There were [A: less] [B: complaints] from customers [C: after] the new interface was [D: launched].'",
     "less | complaints | after | launched", "Intermediate",
     "เฉลย: [A] 'less' ผิด\n• 'complaints' เป็นนามนับได้พหูพจน์ ต้องใช้ 'fewer' ไม่ใช่ 'less' (less ใช้กับนามนับไม่ได้)"),

    ("amount", "Identify the error:\n'A large [A: amount] of people [B: gathered] outside the stadium [C: to protest] the [D: ticket] prices.'",
     "amount | gathered | to protest | ticket", "Intermediate",
     "เฉลย: [A] 'amount' ผิด\n• 'people' เป็นนามนับได้พหูพจน์ ต้องใช้ 'A large number of people' ไม่ใช่ 'amount'"),

    ("lain", "Spot the irregular verb error:\n'The exhausted mountaineer has [A: lain] his heavy [B: backpack] on the icy ledge [C: to rest] [D: briefly].'",
     "lain | backpack | to rest | briefly", "Advanced",
     "เฉลย: [A] 'lain' ผิด\n• กริยาที่มีกรรม (วางสิ่งของ) คือ lay - laid - laid ส่วน lie - lay - lain แปลว่า นอนพัก (ไม่มีกรรม) ข้อนี้มีกรรม (his heavy backpack) จึงต้องใช้ 'laid'"),

    ("hanged", "Identify the error:\n'The museum curator carefully [A: hanged] the rare oil [B: painting] on the gallery [C: wall] yesterday [D: afternoon].'",
     "hanged | painting | wall | afternoon", "Intermediate",
     "เฉลย: [A] 'hanged' ผิด\n• การแขวนภาพ ช่อง 2 คือ 'hung' (ส่วน 'hanged' แปลว่า แขวนคอตาย)"),

    ("rise", "Spot the error:\n'The landlord decided to [A: rise] the monthly [B: rent] by ten [C: percent] next [D: month].'",
     "rise | rent | percent | month", "Intermediate",
     "เฉลย: [A] 'rise' ผิด\n• 'rise' เป็นกริยาไม่ต้องการกรรม ส่วนการขึ้นราคาแบบมีกรรมต้องใช้ 'raise the rent'"),

    ("their", "Identify the pronoun error:\n'Each of the female athletes [A: gave] [B: their] personal best [C: during] the Olympic [D: trials].'",
     "gave | their | during | trials", "Intermediate",
     "เฉลย: [B] 'their' ผิดในหลักไวยากรณ์ทางการ\n• 'Each' เป็นเอกพจน์ ทางการต้องใช้ 'her' หรือ 'his/her'"),

    # 21-30
    ("whom", "Find the error:\n'The scholarship committee selected the applicant [A: whom] they [B: believed] [C: was] most [D: deserving].'",
     "whom | believed | was | deserving", "Advanced",
     "เฉลย: [A] 'whom' ผิด\n• แม้จะมี 'they believed' คั่น แต่สรรพนามตัวนี้ทำหน้าที่เป็นประธานของกริยา 'was' จึงต้องใช้ 'who'"),

    ("that", "Identify the error:\n'He failed his driver's test three times, [A: that] [B: was] quite [C: embarrassing] for [D: him].'",
     "that | was | embarrassing | him", "Intermediate",
     "เฉลย: [A] 'that' ผิด\n• ใน Non-defining Relative Clause (มีเครื่องหมายจุลภาค , คั่น) ห้ามใช้ 'that' ต้องแก้เป็น 'which'"),

    ("to submit", "Spot the parallel structure error:\n'The job duties include answering phones, filing documents, and [A: to submit] [B: weekly] [C: sales] [D: reports].'",
     "to submit | weekly | sales | reports", "Basic",
     "เฉลย: [A] 'to submit' ผิด\n• Parallelism Error: เมื่อเชื่อมด้วย and รายการข้างหน้าเป็น Gerund (answering, filing) ตัวหลังจึงต้องเป็น 'submitting'"),

    ("effective", "Identify the word form error:\n'The newly appointed director communicated [A: effective] with the board [B: despite] [C: ongoing] [D: pressure].'",
     "effective | despite | ongoing | pressure", "Basic",
     "เฉลย: [A] 'effective' ผิด\n• กริยา 'communicated' ต้องการ Adverb มาขยาย จึงต้องแก้เป็น 'effectively'"),

    ("good", "Spot the error:\n'Although he was nervous during the interview, he answered all questions [A: good] and [B: impressed] the [C: hiring] [D: committee].'",
     "good | impressed | hiring | committee", "Basic",
     "เฉลย: [A] 'good' ผิด\n• 'good' เป็น Adjective การขยายกริยา 'answered' ต้องใช้ Adverb คือ 'well'"),

    ("most unique", "Identify the redundant modifier error:\n'The hand-carved jade statue was the [A: most unique] artifact [B: discovered] in the [C: entire] [D: tomb].'",
     "most unique | discovered | entire | tomb", "Intermediate",
     "เฉลย: [A] 'most unique' ผิด\n• 'unique' (มีเพียงชิ้นเดียวในโลก) เป็น Absolute Adjective ไม่สามารถเปรียบเทียบขั้นสุดได้ ห้ามเติม 'most'"),

    ("perfecter", "Spot the error:\n'She looked for a [A: perfecter] solution [B: to] the budget [C: deficit] facing the [D: organization].'",
     "perfecter | to | deficit | organization", "Intermediate",
     "เฉลย: [A] 'perfecter' ผิด\n• 'perfect' เป็นคำที่ไม่ผันขั้นกว่า หรือหากจำเป็นต้องใช้ 'more perfect'"),

    ("despite of", "Find the preposition error:\n'We decided to proceed with the outdoor concert [A: despite of] the [B: sudden] drop in [C: ambient] [D: temperature].'",
     "despite of | sudden | ambient | temperature", "Basic",
     "เฉลย: [A] 'despite of' ผิด\n• 'despite' ใช้เดี่ยวๆ ห้ามมี of (ถ้ามี of ต้องใช้ 'in spite of')"),

    ("to discuss about", "Spot the redundant preposition:\n'The board members met [A: to discuss about] the [B: proposed] [C: acquisition] of the [D: rival] firm.'",
     "to discuss about | proposed | acquisition | rival", "Basic",
     "เฉลย: [A] 'to discuss about' ผิด\n• 'discuss' เป็น Transitive Verb ตามด้วยกรรมตรงได้ทันที ห้ามใส่ 'about' ซ้ำซ้อน"),

    ("contact to", "Identify the error:\n'For further inquiries regarding ticket refunds, please [A: contact to] our [B: support] team [C: during] normal [D: hours].'",
     "contact to | support | during | hours", "Basic",
     "เฉลย: [A] 'contact to' ผิด\n• 'contact' ตามด้วยบุคคลได้ทันที ห้ามใส่ 'to'"),

    # 31-40
    ("marry with", "Spot the error:\n'She plans to [A: marry with] her college sweetheart [B: next] spring in [C: a private] [D: ceremony].'",
     "marry with | next | a private | ceremony", "Basic",
     "เฉลย: [A] 'marry with' ผิด\n• 'marry someone' ไม่ต้องมี 'with' (ยกเว้น be married to someone)"),

    ("emphasized on", "Identify the error:\n'The keynote presentation [A: emphasized on] the [B: critical] importance of [C: data] [D: privacy].'",
     "emphasized on | critical | data | privacy", "Intermediate",
     "เฉลย: [A] 'emphasized on' ผิด\n• 'emphasize' เป็นกริยา ตามด้วยกรรมตรงได้ทันที ห้ามใส่ 'on' (ถ้าเป็นคำนาม place emphasis on ถึงจะใช้ on)"),

    ("were", "Spot the agreement error with intervening phrase:\n'The captain, along with his entire crew, [A: were] awarded medals [B: for] their [C: heroic] rescue [D: effort].'",
     "were | for | heroic | effort", "Intermediate",
     "เฉลย: [A] 'were' ผิด\n• ประธานแท้คือ 'The captain' (เอกพจน์) ส่วน 'along with his entire crew' เป็นวลีคั่น กริยาจึงต้องเป็น 'was'"),

    ("are", "Identify the error:\n'Neither the manager nor the assistant [A: are] available [B: to speak] with the auditor [C: at this] [D: moment].'",
     "are | to speak | at this | moment", "Intermediate",
     "เฉลย: [A] 'are' ผิด\n• โครงสร้าง Neither A nor B กริยาผันตามประธานตัวหลัง 'the assistant' (เอกพจน์) จึงต้องใช้ 'is'"),

    ("have", "Spot the error:\n'Every computer, printer, and photocopier in the main building [A: have] been inspected [B: by] the technician [C: this] [D: morning].'",
     "have | by | this | morning", "Intermediate",
     "เฉลย: [A] 'have' ผิด\n• คำนามที่นำหน้าด้วย 'Every' ถือเป็นเอกพจน์เสมอ กริยาจึงต้องใช้ 'has'"),

    ("myself", "Identify the pronoun error:\n'The CEO and [A: myself] [B: reviewed] the audit [C: before submitting] it to the [D: board].'",
     "myself | reviewed | before submitting | board", "Intermediate",
     "เฉลย: [A] 'myself' ผิด\n• Reflexive pronoun ไม่สามารถทำหน้าที่เป็นประธานประโยคได้ ต้องแก้เป็น 'The CEO and I reviewed...'"),

    ("more superior", "Spot the double comparative:\n'This newly developed microprocessor is [A: more superior] [B: to] the previous [C: model] in processing [D: speed].'",
     "more superior | to | model | speed", "Intermediate",
     "เฉลย: [A] 'more superior' ผิด\n• 'superior' มีความหมายเปรียบเทียบในตัวอยู่แล้ว ห้ามใส่ 'more' และใช้คู่กับ 'to'"),

    ("than", "Identify the error:\n'Many remote employees prefer working from home [A: than] [B: commuting] to a crowded [C: downtown] office [D: daily].'",
     "than | commuting | downtown | daily", "Intermediate",
     "เฉลย: [A] 'than' ผิด\n• 'prefer A to B' ต้องใช้ 'to' ไม่ใช่ 'than' จึงต้องแก้เป็น 'prefer working from home to commuting...'"),

    ("than", "Spot the correlative conjunction error:\n'Scarcely had the plane taken off [A: than] the right engine [B: experienced] severe [C: mechanical] [D: failure].'",
     "than | experienced | mechanical | failure", "Advanced",
     "เฉลย: [A] 'than' ผิด\n• 'Scarcely had + S + V.3' ต้องใช้คู่กับ 'when' ไม่ใช่ 'than' (No sooner ถึงจะใช้คู่กับ than)"),

    ("than", "Identify the error:\n'Hardly had the meeting started [A: than] an urgent fire [B: alarm] sounded throughout [C: the entire] [D: complex].'",
     "than | alarm | the entire | complex", "Advanced",
     "เฉลย: [A] 'than' ผิด\n• 'Hardly had' ต้องคู่กับ 'when' หรือ 'before' ห้ามใช้ 'than'"),

    # 41-50
    ("the wallet", "Identify the dangling modifier error:\n'Walking down the street, [A: the wallet] [B: was found] [C: by] the curious [D: child].'",
     "the wallet | was found | by | child", "Advanced",
     "เฉลย: [A] 'the wallet' ผิด (Dangling Modifier)\n• ส่วนขยาย 'Walking down the street' ผู้กระทำต้องเป็นคน (the child) ไม่ใช่กระเป๋าสตางค์เดิน ต้องแก้เป็น 'Walking down the street, the child found the wallet.'"),

    ("the movie", "Spot the misplaced modifier:\n'Having eaten a large dinner, [A: the movie] [B: seemed] [C: excessively] [D: boring] to him.'",
     "the movie | seemed | excessively | boring", "Advanced",
     "เฉลย: [A] 'the movie' ผิด (Dangling Participle)\n• ภาพยนตร์ไม่สามารถกินอาหารเย็นได้ ประธานต้องเป็นคน เช่น 'Having eaten a large dinner, he found the movie excessively boring.'"),

    ("I have seen", "Identify the error:\n'Never before [A: I have seen] [B: such] a magnificent [C: display] of northern [D: lights].'",
     "I have seen | such | display | lights", "Advanced",
     "เฉลย: [A] 'I have seen' ผิด\n• เมื่อ 'Never before' ขึ้นต้นประโยค ต้องทำ Inversion เป็น 'have I seen'"),

    ("he speaks", "Spot the error:\n'Seldom [A: he speaks] [B: about] his past [C: military] achievements in [D: public].'",
     "he speaks | about | military | public", "Advanced",
     "เฉลย: [A] 'he speaks' ผิด\n• 'Seldom' ขึ้นต้นประโยค ต้องทำ Inversion เป็น 'does he speak'"),

    ("takes", "Find the error:\n'The doctor recommended that the patient [A: takes] two tablets [B: of] the antibiotic [C: after] [D: meals].'",
     "takes | of | after | meals", "Advanced",
     "เฉลย: [A] 'takes' ผิด\n• Subjunctive Mood หลังกริยา recommended that + S + V.inf ต้องเป็น 'take' ไม่ผันเติม -s"),

    ("went", "Identify the error:\n'The judge insisted that the witness [A: went] to court [B: to testify] under [C: oath] next [D: Wednesday].'",
     "went | to testify | oath | Wednesday", "Advanced",
     "เฉลย: [A] 'went' ผิด\n• Subjunctive Mood หลัง insisted that ต้องใช้ V.infinitive คือ 'go' ไม่ใช่ 'went'"),

    ("would have studied", "Spot the conditional error:\n'If she [A: would have studied] harder, she [B: would have passed] the bar exam [C: on] her first [D: attempt].'",
     "would have studied | would have passed | on | attempt", "Advanced",
     "เฉลย: [A] 'would have studied' ผิด\n• ใน If-clause ของ Third Conditional ต้องใช้ Past Perfect (had studied) ห้ามใส่ would have ใน If-clause"),

    ("would have been", "Find the error:\n'If he had won the scholarship last year, he [A: would have been] studying in [B: London] [C: right] [D: now].'",
     "would have been | London | right | now", "Advanced",
     "เฉลย: [A] 'would have been' ผิด\n• Mixed Conditional: เงื่อนไขในอดีต (had won) ส่งผลถึง 'right now' ผลลัพธ์ในปัจจุบันต้องเป็น 'would be studying' ไม่ใช่ would have been"),

    ("hardly", "Identify the error:\n'She couldn't [A: hardly] believe [B: the news] when her promotion [C: was] [D: announced].'",
     "hardly | the news | was | announced", "Intermediate",
     "เฉลย: [A] 'hardly' ผิด\n• 'couldn't' ปฏิเสธแล้ว ห้ามใช้ 'hardly' ซ้ำซ้อน ต้องแก้เป็น 'could hardly believe'"),

    ("returned back", "Spot the error:\n'After traveling abroad for two months, the exchange students [A: returned back] [B: to] their university [C: campus] yesterday [D: morning].'",
     "returned back | to | campus | morning", "Basic",
     "เฉลย: [A] 'returned back' ผิด\n• 'return' แปลว่า กลับ อยู่แล้ว ห้ามใส่ 'back' ซ้ำซ้อน")
]

for idx, (ans, q_text, choices, diff, expl) in enumerate(ERROR_SPECS, 201):
    PART3_QUESTIONS.append({
        "question_id": f"ENG_{idx:03d}",
        "game_mode": "error_hunter",
        "difficulty_level": diff,
        "question_text": q_text,
        "media_hint": "โจทย์จับผิดไวยากรณ์ (Error Identification) 4 จุดขีดเส้นใต้",
        "correct_answer": ans,
        "choices": choices,
        "explanation_th": expl
    })


# --- 6. echo_dictation (50 items: ENG_251 to ENG_300) ---
ECHO_SPECS = [
    # Basic (15 items: 251-265)
    ("schedule", "Listen to the audio recording and type the correct English spelling of the word meaning 'a plan of activities and events with times':",
     "Basic", "เสียงบันทึกสำเนียงอเมริกัน: /ˈskedʒ.uːl/ พร้อมตัวอย่างประโยค 'Let's check the flight schedule.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ภาษาอังกฤษที่แปลว่า 'ตารางเวลา/กำหนดการ'\n• เฉลย: 'schedule' /ˈskedʒ.uːl/ (US) หรือ /ˈʃedʒ.uːl/ (UK)\n• ข้อควรระวังในการสะกด: ขึ้นต้นด้วย s-c-h ระวังอย่าลืมตัว d ตรงกลาง (-dule)"),

    ("calendar", "Listen to the audio recording and type the correct English spelling of the word meaning 'a system of organizing days for social or commercial purposes':",
     "Basic", "เสียงบันทึกสำเนียงบริติช: /ˈkæl.ɪn.dər/ พร้อมประโยค 'Mark the date on your calendar.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ปฏิทิน'\n• เฉลย: 'calendar' /ˈkæl.ɪn.dər/\n• ข้อควรระวังในการสะกด: คำนี้ผู้สอบมักสะกดผิดเป็น 'calender' (ผิด) จุดสังเกตคือลงท้ายด้วย '-dar' (c-a-l-e-n-d-a-r)"),

    ("colleague", "Listen to the audio recording and type the correct English spelling of the word meaning 'a person with whom one works in a profession or business':",
     "Basic", "เสียงบันทึกสำเนียงอเมริกัน: /ˈkɑː.liːɡ/ พร้อมประโยค 'She introduced me to her new colleague.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'เพื่อนร่วมงาน'\n• เฉลย: 'colleague' /ˈkɑː.liːɡ/\n• ข้อควรระวังในการสะกด: มีตัว l เบิ้ลสองตัว และลงท้ายด้วย '-ague' (c-o-l-l-e-a-g-u-e) มักสับสนกับ college (วิทยาลัย)"),

    ("restaurant", "Listen to the audio recording and type the correct English spelling of the word meaning 'a place where people pay to sit and eat meals':",
     "Basic", "เสียงบันทึกสำเนียงบริติช: /ˈres.trɒnt/ พร้อมประโยค 'We reserved a table at an Italian restaurant.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ร้านอาหาร'\n• เฉลย: 'restaurant' /ˈres.trɒnt/\n• ข้อควรระวังในการสะกด: สะกด r-e-s-t-a-u-r-a-n-t ระวังกลุ่มสระ -au- ตรงกลาง"),

    ("foreign", "Listen to the audio recording and type the correct English spelling of the word meaning 'from or connected with a country that is not your own':",
     "Basic", "เสียงบันทึกสำเนียงอเมริกัน: /ˈfɔːr.ən/ พร้อมประโยค 'Learning a foreign language broadens your horizons.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ต่างประเทศ'\n• เฉลย: 'foreign' /ˈfɔːr.ən/\n• ข้อควรระวังในการสะกด: สะกด f-o-r-e-i-g-n มีตัว g ไม่ออกเสียง (Silent G) และ e มาก่อน i"),

    ("receipt", "Listen to the audio recording and type the correct English spelling of the word meaning 'a written acknowledgment that something has been received':",
     "Basic", "เสียงบันทึกสำเนียงบริติช: /rɪˈsiːt/ พร้อมประโยค 'Keep the receipt as proof of purchase.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ใบเสร็จรับเงิน'\n• เฉลย: 'receipt' /rɪˈsiːt/\n• ข้อควรระวังในการสะกด: สะกด r-e-c-e-i-p-t ตัว p ไม่ออกเสียง (Silent P) และ e มาก่อน i"),

    ("necessary", "Listen to the audio recording and type the correct English spelling of the word meaning 'needed to be done, achieved, or present; essential':",
     "Basic", "เสียงบันทึกสำเนียงอเมริกัน: /ˈnes.ə.ser.i/ พร้อมประโยค 'Take only the necessary precautions.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'จำเป็น'\n• เฉลย: 'necessary' /ˈnes.ə.ser.i/\n• ข้อควรระวังในการสะกด: มี c ตัวเดียว และ s สองตัว (one Collar, two Socks -> n-e-c-e-s-s-a-r-y)"),

    ("definitely", "Listen to the audio recording and type the correct English spelling of the word meaning 'without doubt; clearly':",
     "Basic", "เสียงบันทึกสำเนียงบริติช: /ˈdef.ɪ.nət.li/ พร้อมประโยค 'I will definitely attend the celebration.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'อย่างแน่นอน'\n• เฉลย: 'definitely' /ˈdef.ɪ.nət.li/\n• ข้อควรระวังในการสะกด: สะกด d-e-f-i-n-i-t-e-l-y มักเขียนผิดเป็น definately (ไม่มีสระ a ในคำนี้)"),

    ("separate", "Listen to the audio recording and type the correct English spelling of the word meaning 'forming or viewed as a unit by itself':",
     "Basic", "เสียงบันทึกสำเนียงอเมริกัน: /ˈsep.ər.ət/ พร้อมประโยค 'They work in separate departments.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'แยกออกจากกัน'\n• เฉลย: 'separate' /ˈsep.ər.ət/\n• ข้อควรระวังในการสะกด: สะกด s-e-p-a-r-a-t-e ระวังตัว a สองตัว (sep-a-rate) คนมักสะกดผิดเป็น seperate"),

    ("convenient", "Listen to the audio recording and type the correct English spelling of the word meaning 'fitting in well with a person\\'s needs, activities, and plans':",
     "Basic", "เสียงบันทึกสำเนียงบริติช: /kənˈviː.ni.ənt/ พร้อมประโยค 'Living near the subway is very convenient.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'สะดวกสบาย'\n• เฉลย: 'convenient' /kənˈviː.ni.ənt/\n• ข้อควรระวังในการสะกด: สะกด c-o-n-v-e-n-i-e-n-t มีกลุ่มสระ -ie- ตรงกลาง"),

    ("environment", "Listen to the audio recording and type the correct English spelling of the word meaning 'the natural world, as a whole or in a particular geographical area':",
     "Basic", "เสียงบันทึกสำเนียงอเมริกัน: /ɪnˈvaɪ.rən.mənt/ พร้อมประโยค 'Protecting the environment is our collective duty.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'สิ่งแวดล้อม'\n• เฉลย: 'environment' /ɪnˈvaɪ.rən.mənt/\n• ข้อควรระวังในการสะกด: สะกด e-n-v-i-r-o-n-m-e-n-t อย่าลืมตัว n หน้า m (environ-ment)"),

    ("rhythm", "Listen to the audio recording and type the correct English spelling of the word meaning 'a strong, regular, repeated pattern of movement or sound':",
     "Basic", "เสียงบันทึกสำเนียงบริติช: /ˈrɪð.əm/ พร้อมประโยค 'The drummer kept a steady rhythm.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'จังหวะจะโคน'\n• เฉลย: 'rhythm' /ˈrɪð.əm/\n• ข้อควรระวังในการสะกด: สะกด r-h-y-t-h-m คำนี้ไม่มีสระ a, e, i, o, u เลย ใช้ y เป็นสระ"),

    ("vacuum", "Listen to the audio recording and type the correct English spelling of the word meaning 'a space entirely devoid of matter':",
     "Basic", "เสียงบันทึกสำเนียงอเมริกัน: /ˈvæk.juːm/ พร้อมประโยค 'Sound waves cannot travel through a vacuum.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'สุญญากาศ'\n• เฉลย: 'vacuum' /ˈvæk.juːm/\n• ข้อควรระวังในการสะกด: สะกด v-a-c-u-u-m มี u สองตัว และ c ตัวเดียว มักเขียนผิดเป็น vaccum"),

    ("queue", "Listen to the audio recording and type the correct English spelling of the word meaning 'a line of people or vehicles waiting for something':",
     "Basic", "เสียงบันทึกสำเนียงบริติช: /kjuː/ พร้อมประโยค 'We joined the queue outside the cinema.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'แถวคอย/เข้าคิว'\n• เฉลย: 'queue' /kjuː/\\n• ข้อควรระวังในการสะกด: สะกด q-u-e-u-e มีตัวอักษร 5 ตัวแต่ออกเสียงเหมือนอักษรตัว Q เพียงตัวเดียว"),

    ("pronunciation", "Listen to the audio recording and type the correct English spelling of the word meaning 'the way in which a word is pronounced':",
     "Basic", "เสียงบันทึกสำเนียงอเมริกัน: /prəˌnʌn.siˈeɪ.ʃən/ พร้อมประโยค 'His English pronunciation is remarkably clear.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'การออกเสียง'\n• เฉลย: 'pronunciation' /prəˌnʌn.siˈeɪ.ʃən/\n• ข้อควรระวังในการสะกด: กริยาคือ pronounce แต่คำนามตัด o ออกเป็น pro-nun-ci-a-tion (ห้ามเขียน pronounciation)"),

    # Intermediate (20 items: 266-285)
    ("accommodation", "Listen to the audio recording and type the correct English spelling of the word meaning 'a place to stay, such as a hotel room':",
     "Intermediate", "เสียงบันทึกสำเนียงบริติช: /əˌkɒm.əˈdeɪ.ʃən/ พร้อมประโยค 'Hotel accommodation is included in the tour package.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ที่พักอาศัย/ห้องพัก'\n• เฉลย: 'accommodation' /əˌkɒm.əˈdeɪ.ʃən/\n• ข้อควรระวังในการสะกด: ต้องมี c สองตัว และ m สองตัว (a-c-c-o-m-m-o-d-a-t-i-o-n)"),

    ("maintenance", "Listen to the audio recording and type the correct English spelling of the word meaning 'the process of keeping machinery or property in good condition':",
     "Intermediate", "เสียงบันทึกสำเนียงอเมริกัน: /ˈmeɪn.tən.əns/ พร้อมประโยค 'Routine maintenance prevents costly equipment breakdowns.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'การบำรุงรักษา'\n• เฉลย: 'maintenance' /ˈmeɪn.tən.əns/\n• ข้อควรระวังในการสะกด: คำนามสะกด main-ten-ance (ไม่ใช่ maintainance)"),

    ("entrepreneur", "Listen to the audio recording and type the correct English spelling of the word meaning 'a person who sets up a business taking on financial risks':",
     "Intermediate", "เสียงบันทึกสำเนียงบริติช: /ˌɒn.trə.prəˈnɜːr/ พร้อมประโยค 'The young entrepreneur launched an innovative tech startup.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ผู้ประกอบการ'\n• เฉลย: 'entrepreneur' /ˌɒn.trə.prəˈnɜːr/\n• ข้อควรระวังในการสะกด: สะกด e-n-t-r-e-p-r-e-n-e-u-r ระวังตำแหน่งสระ -eur ในพยางค์ท้าย"),

    ("questionnaire", "Listen to the audio recording and type the correct English spelling of the word meaning 'a set of printed questions used in a survey':",
     "Intermediate", "เสียงบันทึกสำเนียงบริติช: /ˌkwes.tʃəˈneər/ พร้อมประโยค 'Please complete the customer satisfaction questionnaire.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'แบบสอบถาม'\n• เฉลย: 'questionnaire' /ˌkwes.tʃəˈneər/\n• ข้อควรระวังในการสะกด: มี n สองตัว (q-u-e-s-t-i-o-n-n-a-i-r-e)"),

    ("guarantee", "Listen to the audio recording and type the correct English spelling of the word meaning 'a formal promise or assurance that certain conditions will be fulfilled':",
     "Intermediate", "เสียงบันทึกสำเนียงอเมริกัน: /ˌɡær.ənˈtiː/ พร้อมประโยค 'The appliance comes with a two-year manufacturer guarantee.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'การรับประกัน'\n• เฉลย: 'guarantee' /ˌɡær.ənˈtiː/\n• ข้อควรระวังในการสะกด: ขึ้นต้นด้วย g-u-a และลงท้ายด้วย -tee (g-u-a-r-a-n-t-e-e)"),

    ("privilege", "Listen to the audio recording and type the correct English spelling of the word meaning 'a special right, advantage, or immunity granted to a particular person':",
     "Intermediate", "เสียงบันทึกสำเนียงบริติช: /ˈprɪv.əl.ɪdʒ/ พร้อมประโยค 'Education should be a universal right, not a privilege.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'อภิสิทธิ์/เอกสิทธิ์'\n• เฉลย: 'privilege' /ˈprɪv.əl.ɪdʒ/\n• ข้อควรระวังในการสะกด: สะกด p-r-i-v-i-l-e-g-e ระวังตัว i สองตัวและไม่มีตัว d ในคำนี้"),

    ("recommend", "Listen to the audio recording and type the correct English spelling of the word meaning 'to praise someone or something as being suitable for a purpose':",
     "Intermediate", "เสียงบันทึกสำเนียงอเมริกัน: /ˌrek.əˈmend/ พร้อมประโยค 'I highly recommend this boutique hotel.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'แนะนำ'\n• เฉลย: 'recommend' /ˌrek.əˈmend/\n• ข้อควรระวังในการสะกด: c ตัวเดียว และ m สองตัว (r-e-c-o-m-m-e-n-d)"),

    ("liaison", "Listen to the audio recording and type the correct English spelling of the word meaning 'communication or cooperation which facilitates a close working relationship':",
     "Intermediate", "เสียงบันทึกสำเนียงบริติช: /liˈeɪ.zɒn/ พร้อมประโยค 'She acted as a diplomatic liaison between the two agencies.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'การประสานงาน/ผู้ประสานงาน'\n• เฉลย: 'liaison' /liˈeɪ.zɒn/\n• ข้อควรระวังในการสะกด: มี i สองตัว (l-i-a-i-s-o-n)"),

    ("persistent", "Listen to the audio recording and type the correct English spelling of the word meaning 'continuing firmly or obstinately in a course of action':",
     "Intermediate", "เสียงบันทึกสำเนียงอเมริกัน: /pɚˈsɪs.tənt/ พร้อมประโยค 'Success rewards persistent effort.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'มุ่งมั่นพากเพียร/ไม่ย่อท้อ'\n• เฉลย: 'persistent' /pɚˈsɪs.tənt/\n• ข้อควรระวังในการสะกด: ลงท้ายด้วย -ent ไม่ใช่ -ant (p-e-r-s-i-s-t-e-n-t)"),

    ("millennium", "Listen to the audio recording and type the correct English spelling of the word meaning 'a period of a thousand years':",
     "Intermediate", "เสียงบันทึกสำเนียงบริติช: /mɪˈlen.i.əm/ พร้อมประโยค 'Humanity celebrated the dawn of a new millennium.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'สหัสวรรษ (1,000 ปี)'\n• เฉลย: 'millennium' /mɪˈlen.i.əm/\n• ข้อควรระวังในการสะกด: มี l สองตัว และ n สองตัว (m-i-l-l-e-n-n-i-u-m)"),

    ("surveillance", "Listen to the audio recording and type the correct English spelling of the word meaning 'close observation, especially of a suspected spy or criminal':",
     "Intermediate", "เสียงบันทึกสำเนียงอเมริกัน: /sɚˈveɪ.ləns/ พร้อมประโยค 'The security bank installed advanced surveillance cameras.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'การสอดส่องเฝ้าระวัง'\n• เฉลย: 'surveillance' /sɚˈveɪ.ləns/\n• ข้อควรระวังในการสะกด: สะกด s-u-r-v-e-i-l-l-a-n-c-e มี l สองตัวและลงท้ายด้วย -ance"),

    ("auxiliary", "Listen to the audio recording and type the correct English spelling of the word meaning 'providing supplementary or additional help and support':",
     "Intermediate", "เสียงบันทึกสำเนียงบริติช: /ɔːɡˈzɪl.i.ər.i/ พร้อมประโยค 'The hospital switched on its auxiliary power generator.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'เสริม/สำรอง'\n• เฉลย: 'auxiliary' /ɔːɡˈzɪl.i.ər.i/\n• ข้อควรระวังในการสะกด: สะกด a-u-x-i-l-i-a-r-y มีตัว i สามตัว"),

    ("acquaintance", "Listen to the audio recording and type the correct English spelling of the word meaning 'a person one knows slightly, but who is not a close friend':",
     "Intermediate", "เสียงบันทึกสำเนียงอเมริกัน: /əˈkweɪn.təns/ พร้อมประโยค 'He is merely a professional acquaintance.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'คนรู้จักผิวเผิน'\n• เฉลย: 'acquaintance' /əˈkweɪn.təns/\n• ข้อควรระวังในการสะกด: สะกด a-c-q-u-a-i-n-t-a-n-c-e ระวังกลุ่มตัวอักษร -cqu-"),

    ("anonymous", "Listen to the audio recording and type the correct English spelling of the word meaning 'of a person not identified by name; of unknown name':",
     "Intermediate", "เสียงบันทึกสำเนียงบริติช: /əˈnɒn.ɪ.məs/ พร้อมประโยค 'The foundation received a generous anonymous donation.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'นิรนาม/ไม่เปิดเผยชื่อ'\n• เฉลย: 'anonymous' /əˈnɒn.ɪ.məs/\n• ข้อควรระวังในการสะกด: สะกด a-n-o-n-y-m-o-u-s ตัว y อยู่ระหว่าง n กับ m"),

    ("catastrophe", "Listen to the audio recording and type the correct English spelling of the word meaning 'an event causing great and often sudden damage or suffering':",
     "Intermediate", "เสียงบันทึกสำเนียงอเมริกัน: /kəˈtæs.trə.fi/ พร้อมประโยค 'Early evacuation prevented a humanitarian catastrophe.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'มหันตภัย/หายนะ'\n• เฉลย: 'catastrophe' /kəˈtæs.trə.fi/\n• ข้อควรระวังในการสะกด: สะกด c-a-t-a-s-t-r-o-p-h-e ลงท้ายด้วย -phe ออกเสียง /fi/"),

    ("equilibrium", "Listen to the audio recording and type the correct English spelling of the word meaning 'a state in which opposing forces or influences are balanced':",
     "Intermediate", "เสียงบันทึกสำเนียงบริติช: /ˌek.wɪˈlɪb.ri.əm/ พร้อมประโยค 'The ecosystem restored its natural equilibrium.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ภาวะสมดุล'\n• เฉลย: 'equilibrium' /ˌek.wɪˈlɪb.ri.əm/\n• ข้อควรระวังในการสะกด: สะกด e-q-u-i-l-i-b-r-i-u-m"),

    ("forfeit", "Listen to the audio recording and type the correct English spelling of the word meaning 'lose or be deprived of property or a right as a penalty for wrongdoing':",
     "Intermediate", "เสียงบันทึกสำเนียงอเมริกัน: /ˈfɔːr.fɪt/ พร้อมประโยค 'Violating the treaty rules forced them to forfeit the deposit.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ถูกริบ/ยอมเสียสิทธิ์'\n• เฉลย: 'forfeit' /ˈfɔːr.fɪt/\n• ข้อควรระวังในการสะกด: สะกด f-o-r-f-e-i-t ระวัง -eit e มาก่อน i"),

    ("innocuous", "Listen to the audio recording and type the correct English spelling of the word meaning 'not harmful or offensive; harmless':",
     "Intermediate", "เสียงบันทึกสำเนียงบริติช: /ɪˈnɒk.ju.əs/ พร้อมประโยค 'The chemical compound was proven to be entirely innocuous.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ไม่มีพิษภัย/ไม่เป็นอันตราย'\n• เฉลย: 'innocuous' /ɪˈnɒk.ju.əs/\n• ข้อควรระวังในการสะกด: สะกด i-n-n-o-c-u-o-u-s มี n สองตัว และ u สองตัว"),

    ("mischievous", "Listen to the audio recording and type the correct English spelling of the word meaning 'causing or showing a fondness for causing trouble in a playful way':",
     "Intermediate", "เสียงบันทึกสำเนียงอเมริกัน: /ˈmɪs.tʃɪ.vəs/ พร้อมประโยค 'The mischievous kitten unrolled the ball of yarn.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ซุกซน/เจ้าเล่ห์ขี้เล่น'\n• เฉลย: 'mischievous' /ˈmɪs.tʃɪ.vəs/\n• ข้อควรระวังในการสะกด: สะกด m-i-s-c-h-i-e-v-o-u-s มี 3 พยางค์เท่านั้น (ห้ามสะกดเป็น mischievious)"),

    ("rendezvous", "Listen to the audio recording and type the correct English spelling of the word meaning 'a meeting at an agreed time and place':",
     "Intermediate", "เสียงบันทึกสำเนียงบริติช: /ˈrɒn.deɪ.vuː/ พร้อมประโยค 'The spies arranged a clandestine rendezvous at the harbor.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'การนัดพบ/จุดนัดพบ'\n• เฉลย: 'rendezvous' /ˈrɒn.deɪ.vuː/\n• ข้อควรระวังในการสะกด: คำยืมจากภาษาฝรั่งเศส สะกด r-e-n-d-e-z-v-o-u-s ตัว z และ s ไม่ออกเสียง"),

    # Advanced (15 items: 286-300)
    ("bureaucracy", "Listen to the audio recording and type the correct English spelling of the word meaning 'a complicated official system that is annoying or confusing':",
     "Advanced", "เสียงบันทึกสำเนียงบริติช: /bjʊəˈrɒk.rə.si/ พร้อมประโยค 'Unnecessary government bureaucracy delays infrastructure projects.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ระบบราชการ/ระเบียบราชการที่ยุ่งยากล่าช้า'\n• เฉลย: 'bureaucracy' /bjʊəˈrɒk.rə.si/\n• ข้อควรระวังในการสะกด: รากศัพท์มาจากภาษาฝรั่งเศส bureau (โต๊ะทำงาน/สำนักงาน) + cracy สะกด b-u-r-e-a-u-c-r-a-c-y ระวังกลุ่มสระ e-a-u"),

    ("idiosyncrasy", "Listen to the audio recording and type the correct English spelling of the word meaning 'an unusual habit or personality trait that is peculiar to an individual':",
     "Advanced", "เสียงบันทึกสำเนียงอเมริกัน: /ˌɪd.i.əˈsɪŋ.krə.si/ พร้อมประโยค 'Wearing mismatched socks was one of his eccentric idiosyncrasies.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ลักษณะนิสัยเฉพาะตัว/เอกลักษณ์เฉพาะบุคคลที่แปลกไม่เหมือนใคร'\n• เฉลย: 'idiosyncrasy' /ˌɪd.i.əˈsɪŋ.krə.si/\n• ข้อควรระวังในการสะกด: จุดตายคือพยางค์ท้ายลงท้ายด้วย -sy ไม่ใช่ -cy! (i-d-i-o-s-y-n-c-r-a-s-y)"),

    ("conscientious", "Listen to the audio recording and type the correct English spelling of the word meaning 'wishing to do what is right, especially to do one\\'s work thoroughly':",
     "Advanced", "เสียงบันทึกสำเนียงบริติช: /ˌkɒn.ʃiˈen.ʃəs/ พร้อมประโยค 'She is a diligent and conscientious researcher.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ละเอียดรอบคอบ/มีสติรู้สึกผิดชอบในหน้าที่การงาน'\n• เฉลย: 'conscientious' /ˌkɒn.ʃiˈen.ʃəs/\n• ข้อควรระวังในการสะกด: สะกด c-o-n-s-c-i-e-n-t-i-o-u-s ระวังตัว 'sc' ในพยางค์แรกและ 'ti' ในพยางค์ท้าย"),

    ("hierarchy", "Listen to the audio recording and type the correct English spelling of the word meaning 'a system in which members of an organization are ranked according to status':",
     "Advanced", "เสียงบันทึกสำเนียงบริติช: /ˈhaɪə.rɑː.ki/ พร้อมประโยค 'The corporate hierarchy places the managing director at the apex.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ระบบการจัดลำดับชั้นการบังคับบัญชา'\n• เฉลย: 'hierarchy' /ˈhaɪə.rɑː.ki/\n• ข้อควรระวังในการสะกด: สะกด h-i-e-r-a-r-c-h-y ระวัง i มาก่อน e"),

    ("maneuver", "Listen to the audio recording and type the correct English spelling of the word meaning 'a movement or series of moves requiring skill and care':",
     "Advanced", "เสียงบันทึกสำเนียงอเมริกัน: /məˈnuː.vɚ/ พร้อมประโยค 'The pilot executed a flawless tactical maneuver.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'การซ้อมรบ/การเคลื่อนพล/การวางกลวิธีอย่างชำนาญ'\n• เฉลย: 'maneuver' (US) หรือ 'manoeuvre' (UK) สะกด m-a-n-e-u-v-e-r"),

    ("reminiscent", "Listen to the audio recording and type the correct English spelling of the word meaning 'tending to remind one of something':",
     "Advanced", "เสียงบันทึกสำเนียงบริติช: /ˌrem.ɪˈnɪs.ənt/ พร้อมประโยค 'The novel\\'s atmospheric style is reminiscent of classic gothic fiction.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ชวนให้นึกถึง/เตือนความจำถึง'\n• เฉลย: 'reminiscent' /ˌrem.ɪˈnɪs.ənt/\n• ข้อควรระวังในการสะกด: สะกด r-e-m-i-n-i-s-c-e-n-t มีตัว sc หน้า ent"),

    ("silhouette", "Listen to the audio recording and type the correct English spelling of the word meaning 'the dark outline of someone or something visible against a lighter background':",
     "Advanced", "เสียงบันทึกสำเนียงอเมริกัน: /ˌsɪl.uˈet/ พร้อมประโยค 'The castle\\'s silhouette stood dramatically against the sunset.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ภาพเงาร่าง/ภาพเงาดำ'\n• เฉลย: 'silhouette' /ˌsɪl.uˈet/\n• ข้อควรระวังในการสะกด: สะกด s-i-l-h-o-u-e-t-t-e มี h หลัง l และลงท้ายด้วย -tte"),

    ("hemorrhage", "Listen to the audio recording and type the correct English spelling of the word meaning 'an escape of blood from a ruptured blood vessel':",
     "Advanced", "เสียงบันทึกสำเนียงบริติช: /ˈhem.ər.ɪdʒ/ พร้อมประโยค 'Surgeons worked swiftly to arrest the internal hemorrhage.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'การตกเลือด/การสูญเสียเลือดปริมาณมาก'\n• เฉลย: 'hemorrhage' /ˈhem.ər.ɪdʒ/\n• ข้อควรระวังในการสะกด: สะกด h-e-m-o-r-r-h-a-g-e มี r สองตัวตามด้วย h"),

    ("acquiesce", "Listen to the audio recording and type the correct English spelling of the word meaning 'accept something reluctantly but without protest':",
     "Advanced", "เสียงบันทึกสำเนียงอเมริกัน: /ˌæk.wiˈes/ พร้อมประโยค 'The board had no alternative but to acquiesce in the hostile takeover.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ยอมจำนน/ยอมปฏิบัติตามโดยดุษณี'\n• เฉลย: 'acquiesce' /ˌæk.wiˈes/\n• ข้อควรระวังในการสะกด: สะกด a-c-q-u-i-e-s-c-e ลงท้ายด้วย -sce"),

    ("deteriorated", "Listen to the audio recording and type the correct English spelling of the word meaning 'became progressively worse':",
     "Advanced", "เสียงบันทึกสำเนียงบริติช: /dɪˈtɪə.ri.ə.reɪ.tɪd/ พร้อมประโยค 'Relations between the neighboring nations deteriorated rapidly.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ทรุดโทรมลง/เสื่อมถอยลงอย่างต่อเนื่อง'\n• เฉลย: 'deteriorated' /dɪˈtɪə.ri.ə.reɪ.tɪd/\n• ข้อควรระวังในการสะกด: สะกด d-e-t-e-r-i-o-r-a-t-e-d"),

    ("nonpareil", "Listen to the audio recording and type the correct English spelling of the word meaning 'having no match or equal; unrivaled':",
     "Advanced", "เสียงบันทึกสำเนียงบริติช: /ˌnɒn.pəˈreɪl/ พร้อมประโยค 'The soprano\\'s vocal purity is acknowledged as nonpareil.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ยอดเยี่ยมไร้ผู้เทียมทาน/หาที่เปรียบมิได้'\n• เฉลย: 'nonpareil' /ˌnɒn.pəˈreɪl/\n• ข้อควรระวังในการสะกด: คำยืมภาษาฝรั่งเศส สะกด n-o-n-p-a-r-e-i-l"),

    ("sovereignty", "Listen to the audio recording and type the correct English spelling of the word meaning 'the authority of a state to govern itself or another state':",
     "Advanced", "เสียงบันทึกสำเนียงอเมริกัน: /ˈsɑːv.rən.ti/ พร้อมประโยค 'The declaration affirmed complete national sovereignty.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'อธิปไตย/อำนาจอธิปไตย'\n• เฉลย: 'sovereignty' /ˈsɑːv.rən.ti/\n• ข้อควรระวังในการสะกด: สะกด s-o-v-e-r-e-i-g-n-t-y มีตัว g ไม่ออกเสียง"),

    ("magnanimous", "Listen to the audio recording and type the correct English spelling of the word meaning 'generous or forgiving, especially toward a rival or less powerful person':",
     "Advanced", "เสียงบันทึกสำเนียงบริติช: /mæɡˈnæn.ɪ.məs/ พร้อมประโยค 'The victor proved magnanimous in victory.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'มีใจกว้างใหญ่/มีจิตใจโอบอ้อมอารีต่อผู้แพ้'\n• เฉลย: 'magnanimous' /mæɡˈnæn.ɪ.məs/\n• ข้อควรระวังในการสะกด: สะกด m-a-g-n-a-n-i-m-o-u-s"),

    ("surreptitious", "Listen to the audio recording and type the correct English spelling of the word meaning 'kept secret, especially because it would not be approved of':",
     "Advanced", "เสียงบันทึกสำเนียงอเมริกัน: /ˌsɝː.əpˈtɪʃ.əs/ พร้อมประโยค 'He cast a surreptitious glance at the confidential ledger.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ที่เป็นความลับ/ที่กระทำอย่างหลบๆ ซ่อนๆ'\n• เฉลย: 'surreptitious' /ˌsɝː.əpˈtɪʃ.əs/\n• ข้อควรระวังในการสะกด: สะกด s-u-r-r-e-p-t-i-t-i-o-u-s มี r สองตัว และ t สองตัว"),

    ("obsequious", "Listen to the audio recording and type the correct English spelling of the word meaning 'obedient or attentive to an excessive or servile degree':",
     "Advanced", "เสียงบันทึกสำเนียงบริติช: /əbˈsiː.kwi.əs/ พร้อมประโยค 'The courtier\\'s obsequious flattery disgusted the emperor.'",
     "แปลโจทย์: ฟังเสียงบันทึกและพิมพ์สะกดคำศัพท์ที่แปลว่า 'ประจบสอพลอ/ยอมตามอย่างยอมศิโรราบเกินเหตุ'\n• เฉลย: 'obsequious' /əbˈsiː.kwi.əs/\n• ข้อควรระวังในการสะกด: สะกด o-b-s-e-q-u-i-o-u-s มีกลุ่มตัวอักษร -equi-")
]

for idx, (ans, q_text, diff, media, expl) in enumerate(ECHO_SPECS, 251):
    PART3_QUESTIONS.append({
        "question_id": f"ENG_{idx:03d}",
        "game_mode": "echo_dictation",
        "difficulty_level": diff,
        "question_text": q_text,
        "media_hint": media,
        "correct_answer": ans,
        "choices": "NULL",
        "explanation_th": expl
    })

assert len(PART3_QUESTIONS) == 100, f"Expected 100 items in Part 3, got {len(PART3_QUESTIONS)}"
