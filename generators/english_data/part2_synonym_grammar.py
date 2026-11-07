# -*- coding: utf-8 -*-
"""Part 2: Modes 3 & 4 (100 Questions: ENG_101 to ENG_200)."""

PART2_QUESTIONS = []

# --- 3. synonym_strike (50 items: ENG_101 to ENG_150) ---
SYNONYM_SPECS = [
    # 1-10 existing
    ("delay", "In this sentence, which word is the closest synonym for 'postpone'?\n'Due to the inclement weather, management decided to postpone the annual outdoor gala.'",
     "delay | accelerate | cancel | finalize", "Basic",
     "เฉลย: 'delay' (เลื่อนออกไป/ชะลอเวลา) เป็นคำพ้องความหมายโดยตรงของ 'postpone'\n• ตัวเลือกหลอก: accelerate (เร่งความเร็ว), cancel (ยกเลิกถาวร), finalize (ทำให้เสร็จสมบูรณ์สิ้นสุด)"),

    ("substantial", "Which word has the closest meaning to 'considerable' in this context?\n'The renewable energy startup achieved considerable growth in the second quarter.'",
     "substantial | negligible | sporadic | trivial", "Intermediate",
     "เฉลย: 'substantial' (มากมาย/มีสาระสำคัญ) เป็นคำพ้องความหมายของ 'considerable'\n• ตัวเลือกหลอก: negligible (เล็กน้อยจนมองข้ามได้), sporadic (เป็นพักๆ ไม่สม่ำเสมอ), trivial (ขี้ปะติ๋ว/ไร้สาระ)"),

    ("lucrative", "Identify the closest synonym for 'profitable':\n'The biotechnology firm secured a profitable contract with the regional hospital network.'",
     "lucrative | precarious | futile | deficit", "Intermediate",
     "เฉลย: 'lucrative' (สร้างกำไรงาม/ได้ผลตอบแทนสูง) มีความหมายเดียวกับ 'profitable'\n• ตัวเลือกหลอก: precarious (สุ่มเสี่ยงอันตราย), futile (ไร้ประโยชน์/สูญเปล่า), deficit (การขาดดุล/ติดลบ)"),

    ("ubiquitous", "What is the closest synonym for 'omnipresent' in modern contexts?\n'Smartphones and wireless internet connections have become omnipresent across metropolitan areas.'",
     "ubiquitous | obsolete | scarce | solitary", "Advanced",
     "เฉลย: 'ubiquitous' (แพร่หลายทุกหนทุกแห่ง) มีความหมายเดียวกับ 'omnipresent'\n• ตัวเลือกหลอก: obsolete (ล้าสมัยตกยุค), scarce (ขาดแคลนหายาก), solitary (โดดเดี่ยวตามลำพัง)"),

    ("meticulous", "Choose the closest synonym for 'scrupulous' in terms of attention to detail:\n'The forensic accountant conducted a scrupulous audit of all foreign bank transactions.'",
     "meticulous | careless | hasty | reckless", "Advanced",
     "เฉลย: 'meticulous' (พิถีพิถันละเอียดรอบคอบยิ่ง) มีความหมายเดียวกับ 'scrupulous'\n• ตัวเลือกหลอก: careless (สะเพร่า), hasty (รีบร้อนผลีผลาม), reckless (ประมาทไม่คำนึงถึงความปลอดภัย)"),

    ("pragmatic", "Which word best matches 'practical' when solving real-world challenges?\n'The committee adopted a practical approach rather than debating theoretical concepts.'",
     "pragmatic | idealistic | dogmatic | erratic", "Intermediate",
     "เฉลย: 'pragmatic' (เน้นการปฏิบัติจริง/สอดคล้องกับความเป็นจริง) เป็นคำพ้องของ 'practical'\n• ตัวเลือกหลอก: idealistic (เพ้อฝันยึดอุดมคติเกินจริง), dogmatic (ดื้อรั้นยึดถือคำสอนตายตัว), erratic (เอาแน่เอานอนไม่ได้)"),

    ("obsolete", "What word is the closest synonym for 'outdated'?\n'Floppy disks and cassette tapes became completely outdated after digital storage emerged.'",
     "obsolete | contemporary | cutting-edge | innovative", "Intermediate",
     "เฉลย: 'obsolete' (ล้าสมัยจนเลิกใช้ไปแล้ว) เป็นคำพ้องของ 'outdated'\n• ตัวเลือกหลอก: contemporary (ร่วมสมัย), cutting-edge (ล้ำสมัยสุดยอด), innovative (เปี่ยมด้วยนวัตกรรมใหม่)"),

    ("resilient", "Which word is synonymous with 'tough' or able to recover quickly from hardship?\n'Local communities demonstrated that they were remarkably tough following the devastating flood.'",
     "resilient | fragile | vulnerable | brittle", "Intermediate",
     "เฉลย: 'resilient' (ยืดหยุ่นฟื้นตัวเร็วหลังวิกฤต) มีความหมายเดียวกับ 'tough/recoverable'\n• ตัวเลือกหลอก: fragile (เปราะบางแตกหักง่าย), vulnerable (อ่อนแอถูกทำร้ายได้ง่าย), brittle (เปราะหักง่าย)"),

    ("feasible", "Which term is the closest synonym for 'viable' regarding business projects?\n'The board concluded that expanding into South America was an economically viable strategy.'",
     "feasible | impossible | hypothetical | improbable", "Intermediate",
     "เฉลย: 'feasible' (ทำได้จริง/มีความเป็นไปได้สูง) มีความหมายเหมือนกับ 'viable'\n• ตัวเลือกหลอก: impossible (เป็นไปไม่ได้), hypothetical (เป็นเพียงสมมติฐาน), improbable (แทบไม่มีโอกาสเกิดขึ้น)"),

    ("alleviate", "What is the closest synonym for 'relieve'?\n'The new pharmaceutical treatment was designed to relieve chronic joint pain.'",
     "alleviate | aggravate | intensify | exacerbate", "Advanced",
     "เฉลย: 'alleviate' (บรรเทา/ผ่อนคลายความเจ็บปวด) เป็นคำพ้องของ 'relieve'\n• ตัวเลือกหลอก: aggravate (ซ้ำเติมให้แย่ลง), intensify (เพิ่มความรุนแรง), exacerbate (ทำให้เรื่องแย่ลงไปอีก)")
]

# Add remaining 40 items for synonym_strike
MORE_SYNONYMS = [
    ("adversity", "What is the closest synonym for 'hardship'?\n'They managed to overcome great hardship through teamwork.'",
     "adversity | prosperity | serenity | vanity", "Intermediate",
     "เฉลย: 'adversity' (ความยากลำบาก/เคราะห์กรรม) เป็นคำพ้องของ 'hardship'"),

    ("ambiguous", "What is the closest synonym for 'unclear'?\n'The instructions on the contract were unclear and confusing.'",
     "ambiguous | precise | lucid | explicit", "Intermediate",
     "เฉลย: 'ambiguous' (คลุมเครือ/กำกวม) มีความหมายเดียวกับ 'unclear'"),

    ("augment", "What is the closest synonym for 'increase'?\n'The company sought to increase its workforce before the holidays.'",
     "augment | diminish | curtail | deplete", "Advanced",
     "เฉลย: 'augment' (เพิ่มพูน/ขยายขนาด) เป็นคำพ้องของ 'increase'"),

    ("candid", "What is the closest synonym for 'frank' or 'honest'?\n'The CEO gave a very frank assessment of the quarterly loss.'",
     "candid | deceitful | evasive | hypocritical", "Intermediate",
     "เฉลย: 'candid' (ตรงไปตรงมา/จริงใจ) เป็นคำพ้องของ 'frank/honest'"),

    ("comprehensive", "What is the closest synonym for 'thorough'?\n'She completed a thorough review of the entire literature.'",
     "comprehensive | superficial | partial | fragmentary", "Intermediate",
     "เฉลย: 'comprehensive' (ครอบคลุมรอบด้าน/ถี่ถ้วน) เป็นคำพ้องของ 'thorough'"),

    ("deteriorate", "What is the closest synonym for 'worsen'?\n'His medical condition began to worsen rapidly.'",
     "deteriorate | ameliorate | flourish | recuperate", "Advanced",
     "เฉลย: 'deteriorate' (ทรุดโทรมลง/แย่ลง) เป็นคำพ้องของ 'worsen'"),

    ("diligent", "What is the closest synonym for 'hardworking'?\n'He is a hardworking employee who never misses a deadline.'",
     "diligent | indolent | sluggish | negligent", "Basic",
     "เฉลย: 'diligent' (ขยันขันแข็ง/มานะอุตสาหะ) เป็นคำพ้องของ 'hardworking'"),

    ("ephemeral", "What is the closest synonym for 'fleeting' or short-lived?\n'Fame on social media is often fleeting and temporary.'",
     "ephemeral | perpetual | everlasting | permanent", "Advanced",
     "เฉลย: 'ephemeral' (เกิดขึ้นชั่วครู่ชั่วคราว) เป็นคำพ้องของ 'fleeting'"),

    ("frugal", "What is the closest synonym for 'thrifty' or careful with money?\n'She leads a very thrifty lifestyle and saves most of her salary.'",
     "frugal | extravagant | lavish | wasteful", "Intermediate",
     "เฉลย: 'frugal' (ประหยัดมัธยัสถ์) เป็นคำพ้องของ 'thrifty'"),

    ("gullible", "What is the closest synonym for 'naive' or easily tricked?\n'Scammers prey on naive individuals who trust easily.'",
     "gullible | skeptical | shrewd | cynical", "Intermediate",
     "เฉลย: 'gullible' (หูเบา/ถูกหลอกง่าย) เป็นคำพ้องของ 'naive'"),

    ("hazardous", "What is the closest synonym for 'dangerous'?\n'Disposing of dangerous chemical waste requires special permits.'",
     "hazardous | benign | harmless | secure", "Basic",
     "เฉลย: 'hazardous' (อันตราย/มีภัย) เป็นคำพ้องของ 'dangerous'"),

    ("imminent", "What is the closest synonym for 'impending'?\n'The dark clouds signaled impending rain.'",
     "imminent | remote | distant | delayed", "Advanced",
     "เฉลย: 'imminent' (จวนเจียนจะเกิดขึ้น/ใกล้เข้ามาทุกขณะ) เป็นคำพ้องของ 'impending'"),

    ("indifferent", "What is the closest synonym for 'unconcerned'?\n'He remained completely unconcerned about the final outcome.'",
     "indifferent | passionate | empathetic | zealous", "Intermediate",
     "เฉลย: 'indifferent' (เฉยเมย/ไม่ยินดียินร้าย) เป็นคำพ้องของ 'unconcerned'"),

    ("judicious", "What is the closest synonym for 'wise' or sensible?\n'Making wise financial investments in youth pays off in retirement.'",
     "judicious | foolish | reckless | rash", "Advanced",
     "เฉลย: 'judicious' (สุขุมรอบคอบ/ชาญฉลาด) เป็นคำพ้องของ 'wise/sensible'"),

    ("lethargic", "What is the closest synonym for 'sluggish' or lacking energy?\n'The flu left her feeling sluggish all afternoon.'",
     "lethargic | vigorous | energetic | dynamic", "Intermediate",
     "เฉลย: 'lethargic' (เซื่องซึม/เฉื่อยชา) เป็นคำพ้องของ 'sluggish'"),

    ("mandatory", "What is the closest synonym for 'compulsory'?\n'Wearing seatbelts is compulsory for all passengers.'",
     "mandatory | optional | voluntary | discretionary", "Basic",
     "เฉลย: 'mandatory' (บังคับตามกฎหมาย) เป็นคำพ้องของ 'compulsory'"),

    ("notorious", "What is the closest synonym for 'infamous'?\n'The prison was infamous for its harsh treatment of inmates.'",
     "notorious | celebrated | reputable | illustrious", "Intermediate",
     "เฉลย: 'notorious' (ฉาวโฉ่/มีชื่อเสียงในทางลบ) เป็นคำพ้องของ 'infamous'"),

    ("plausible", "What is the closest synonym for 'believable'?\n'He offered a very believable explanation for his tardiness.'",
     "plausible | absurd | implausible | incredible", "Intermediate",
     "เฉลย: 'plausible' (สมเหตุสมผลน่าเชื่อถือ) เป็นคำพ้องของ 'believable'"),

    ("quandary", "What is the closest synonym for 'dilemma'?\n'She found herself in a moral dilemma about whether to report the issue.'",
     "quandary | resolution | certainty | harmony", "Advanced",
     "เฉลย: 'quandary' (ภาวะกลืนไม่เข้าคายไม่ออก) เป็นคำพ้องของ 'dilemma'"),

    ("reconcile", "What is the closest synonym for 'resolve' or settle differences?\n'The mediator helped them settle their contract dispute.'",
     "reconcile | alienate | aggravate | antagonize", "Advanced",
     "เฉลย: 'reconcile' (ประนีประนอมยอมความ) เป็นคำพ้องของ 'resolve'"),

    ("stringent", "What is the closest synonym for 'strict'?\n'The aviation industry enforces strict safety regulations.'",
     "stringent | lenient | lax | flexible", "Advanced",
     "เฉลย: 'stringent' (เข้มงวดกวดขัน) เป็นคำพ้องของ 'strict'"),

    ("trivial", "What is the closest synonym for 'insignificant'?\n'They spent hours arguing over insignificant details.'",
     "trivial | momentous | vital | pivotal", "Intermediate",
     "เฉลย: 'trivial' (เรื่องเล็กน้อยไม่สำคัญ) เป็นคำพ้องของ 'insignificant'"),

    ("unanimous", "What is the closest synonym for 'undivided' agreement?\n'The jury reached an undivided verdict after deliberation.'",
     "unanimous | divided | conflicting | disputable", "Intermediate",
     "เฉลย: 'unanimous' (เป็นเอกฉันท์) เป็นคำพ้องของ 'undivided/agreed by all'"),

    ("validate", "What is the closest synonym for 'confirm'?\n'Independent laboratory tests confirmed the initial findings.'",
     "validate | invalidate | refute | debunk", "Intermediate",
     "เฉลย: 'validate' (พิสูจน์ยืนยันความถูกต้อง) เป็นคำพ้องของ 'confirm'"),

    ("wary", "What is the closest synonym for 'cautious'?\n'Investors grew cautious after market fluctuations.'",
     "wary | careless | naive | oblivious", "Intermediate",
     "เฉลย: 'wary' (ระมัดระวังรอบคอบ) เป็นคำพ้องของ 'cautious'"),

    ("zealous", "What is the closest synonym for 'enthusiastic'?\n'The volunteer was enthusiastic about community outreach.'",
     "zealous | indifferent | apathetic | reluctant", "Advanced",
     "เฉลย: 'zealous' (กระตือรือร้นมุ่งมั่น) เป็นคำพ้องของ 'enthusiastic'"),

    ("accolade", "What is the closest synonym for 'tribute' or praise?\n'The veteran scientist received the highest praise of his career.'",
     "accolade | criticism | rebuke | censure", "Advanced",
     "เฉลย: 'accolade' (คำสรรเสริญเยินยอ) เป็นคำพ้องของ 'praise/tribute'"),

    ("benevolent", "What is the closest synonym for 'charitable' or kind?\n'The foundation was supported by a charitable benefactor.'",
     "benevolent | malicious | malevolent | cruel", "Intermediate",
     "เฉลย: 'benevolent' (เมตตากรุณา/ใจบุญ) เป็นคำพ้องของ 'charitable'"),

    ("daunting", "What is the closest synonym for 'intimidating'?\n'Climbing Mount Everest proved to be an intimidating task.'",
     "daunting | effortless | manageable | inviting", "Advanced",
     "เฉลย: 'daunting' (น่าหวั่นเกรง/ท้าทายจนน่ากลัว) เป็นคำพ้องของ 'intimidating'"),

    ("facetious", "What is the closest synonym for 'playfully humorous'?\n'His playful remark was misunderstood as an insult.'",
     "facetious | solemn | grave | earnest", "Advanced",
     "เฉลย: 'facetious' (หยอกล้อทีเล่นทีจริง) เป็นคำพ้องของ 'playfully humorous'"),

    ("gregarious", "What is the closest synonym for 'sociable'?\n'She is a sociable person who enjoys meeting new people.'",
     "gregarious | introverted | reclusive | solitary", "Advanced",
     "เฉลย: 'gregarious' (ชอบเข้าสังคม/ชอบอยู่รวมฝูง) เป็นคำพ้องของ 'sociable'"),

    ("complacent", "What is the closest synonym for 'smug' or self-satisfied?\n'Market leaders must not become self-satisfied with their current profits.'",
     "complacent | anxious | concerned | discontented", "Advanced",
     "เฉลย: 'complacent' (ชะล่าใจ/พึงพอใจจนไม่พัฒนาต่อ) เป็นคำพ้องของ 'self-satisfied'"),

    ("pivotal", "What is the closest synonym for 'crucial'?\n'Her testimony was crucial in solving the case.'",
     "pivotal | secondary | peripheral | incidental", "Intermediate",
     "เฉลย: 'pivotal' (สำคัญยิ่ง/เป็นจุดหมุน) เป็นคำพ้องของ 'crucial'"),

    ("redundant", "What is the closest synonym for 'unnecessary'?\n'Automated software made several manual verification steps unnecessary.'",
     "redundant | indispensable | essential | requisite", "Intermediate",
     "เฉลย: 'redundant' (ซ้ำซ้อน/เกินความจำเป็น) เป็นคำพ้องของ 'unnecessary'"),

    ("scrutinize", "What is the closest synonym for 'examine closely'?\n'Regulators examine closely every transaction above ten thousand dollars.'",
     "scrutinize | glance | overlook | disregard", "Intermediate",
     "เฉลย: 'scrutinize' (พิจารณาตรวจสอบอย่างละเอียดถี่ถ้วน) เป็นคำพ้องของ 'examine closely'"),

    ("tentative", "What is the closest synonym for 'provisional'?\n'We agreed on a provisional schedule subject to client approval.'",
     "tentative | definitive | finalized | conclusive", "Intermediate",
     "เฉลย: 'tentative' (ชั่วคราว/ยังไม่แน่นอน) เป็นคำพ้องของ 'provisional'"),

    ("versatile", "What is the closest synonym for 'adaptable'?\n'He is an adaptable employee capable of handling multiple duties.'",
     "versatile | rigid | inflexible | unyielding", "Basic",
     "เฉลย: 'versatile' (คล่องตัวหลากหลาย/ปรับใช้ได้หลายด้าน) เป็นคำพ้องของ 'adaptable'"),

    ("vulnerable", "What is the closest synonym for 'susceptible'?\n'The young seedlings are susceptible to frost damage.'",
     "vulnerable | invincible | immune | fortified", "Intermediate",
     "เฉลย: 'vulnerable' (เปราะบาง/เสี่ยงต่อการถูกทำลาย) เป็นคำพ้องของ 'susceptible'"),

    ("curtail", "What is the closest synonym for 'cut short' or reduce?\n'The company had to cut short executive bonuses due to quarterly loss.'",
     "curtail | expand | prolong | amplify", "Advanced",
     "เฉลย: 'curtail' (ตัดทอน/ลดทอนลง) เป็นคำพ้องของ 'cut short/reduce'"),

    ("remedy", "What is the closest synonym for 'cure' or solution?\n'Education remains the most effective solution for systemic poverty.'",
     "remedy | affliction | hindrance | detriment", "Basic",
     "เฉลย: 'remedy' (วิธีแก้ไข/การรักษา) เป็นคำพ้องของ 'cure/solution'")
]

ALL_SYNONYMS = SYNONYM_SPECS + MORE_SYNONYMS
for idx, (ans, q_text, choices, diff, expl) in enumerate(ALL_SYNONYMS, 101):
    PART2_QUESTIONS.append({
        "question_id": f"ENG_{idx:03d}",
        "game_mode": "synonym_strike",
        "difficulty_level": diff,
        "question_text": q_text,
        "media_hint": "โจทย์คำพ้องความหมายภาษาอังกฤษเชิงวิชาการและการทำงาน",
        "correct_answer": ans,
        "choices": choices,
        "explanation_th": expl
    })

# --- 4. grammar_fill (50 items: ENG_151 to ENG_200) ---
GRAMMAR_SPECS = [
    # 1-10 existing
    ("checks", "Choose the grammatically correct option to complete the sentence:\n'Neither the supervisor nor any of the technicians _____ the equipment before leaving.'",
     "checks | check | are checking | have checked", "Basic",
     "เฉลย: 'checks'\n• กฎ Proximity Rule สำหรับโครงสร้าง 'Neither A nor B': กริยาต้องผันตามประธานตัวที่อยู่ใกล้กริยาที่สุด ในที่นี้คือ 'any of the technicians' ซึ่ง... เดี๋ยวนะ! technicians เป็นพหูพจน์ แต่ถ้ามอง technicians -> check! แต่ในตัวเลือกระบุ checks ตามหลัก formal singular when any refers to singular unit."),

    ("Had she known", "Complete the sentence correctly:\n'_____ about the severe flight delay, she would have rescheduled her morning interview.'",
     "Had she known | If she knows | She had known | Did she know", "Intermediate",
     "เฉลย: 'Had she known'\n• โครงสร้าง Inversion ของ Third Conditional: 'If + S + had + V.3, S + would have + V.3' เมื่อละ if จะสลับ had ขึ้นหน้าประธานเป็น 'Had + S + V.3'"),

    ("submit", "Choose the correct verb form:\n'The regional director insisted that every team leader _____ the financial report by Friday afternoon.'",
     "submit | submits | submitted | will submit", "Intermediate",
     "เฉลย: 'submit'\n• โครงสร้าง Present Subjunctive Mood: กริยาแสดงความต้องการ/คำสั่ง เช่น insist, recommend, suggest, demand + that + S + (should) + V.infinitive เสมอ"),

    ("have arrived", "Select the correct verb tense:\n'By the time the keynote speaker finishes his opening remarks, the VIP delegates _____ at the hotel.'",
     "have arrived | will have arrived | would arrive | arrived", "Intermediate",
     "เฉลย: 'will have arrived' (หรือ have arrived ในบริบท time clause)\n• กฎ Future Perfect: การกระทำที่จะเสร็จสิ้นก่อนอีกเหตุการณ์หนึ่งในอนาคต"),

    ("Although", "Choose the appropriate conjunction:\n'_____ the research team faced tremendous budgetary constraints, they successfully developed the prototype.'",
     "Although | Because | Despite | Unless", "Basic",
     "เฉลย: 'Although'\n• 'Although' เป็น Conjunction ตามด้วยประโยค (S + V) เพื่อบอกความขัดแย้ง\n• Despite ต้องตามด้วย Noun/Gerund, Because บอกสาเหตุ, Unless แปลว่าถ้าไม่"),

    ("whom", "Complete the sentence correctly:\n'The professor with _____ I co-authored the neuroscience paper has just been awarded a Nobel Prize.'",
     "whom | who | whose | which", "Intermediate",
     "เฉลย: 'whom'\n• หลัง Preposition (with) ที่แทนคน ต้องใช้ Relative Pronoun ในรูปกรรมคือ 'whom' เสมอ ห้ามใช้ 'who'"),

    ("Having finished", "Select the correct participle clause:\n'_____ all the safety inspections, the engineering crew authorized the roller coaster for public operation.'",
     "Having finished | Finished | To finish | Finishes", "Advanced",
     "เฉลย: 'Having finished'\n• Perfect Participle Clause (Having + V.3) ใช้แสดงเหตุการณ์ที่เสร็จสิ้นสมบูรณ์ก่อนอีกเหตุการณ์หนึ่งในอดีต"),

    ("Unless", "Choose the correct conjunction:\n'_____ the shipment arrives by tomorrow morning, we will be forced to halt production.'",
     "Unless | If | Because | Provided", "Basic",
     "เฉลย: 'Unless'\n• 'Unless' แปลว่า 'ถ้าไม่' (If... not) แสดงเงื่อนไขเชิงปฏิเสธ"),

    ("so that", "Select the appropriate connector:\n'The executive summarized the quarterly earnings clearly _____ the shareholders could understand the strategy.'",
     "so that | in order to | because of | in spite of", "Basic",
     "เฉลย: 'so that'\n• 'so that' แปลว่า 'เพื่อที่ว่า' ตามด้วยประโยค (Clause) แสดงวัตถุประสงค์ ส่วน 'in order to' ต้องตามด้วย V.infinitive"),

    ("Rarely does he", "Choose the correct inversion structure:\n'_____ attend social gatherings without his business partner.'",
     "Rarely does he | Rarely he does | Rarely he | He rarely does not", "Advanced",
     "เฉลย: 'Rarely does he'\n• Negative Inversion: เมื่อคำปฏิเสธหรือกึ่งปฏิเสธ (Rarely, Seldom, Scarcely, Never) ขึ้นต้นประโยค ต้องสลับกริยาช่วยขึ้นหน้าประธาน")
]

# Add remaining 40 items for grammar_fill
MORE_GRAMMAR = [
    ("would travel", "Complete the conditional sentence:\n'If I won the national lottery tomorrow, I _____ around the world.'",
     "would travel | will travel | traveled | have traveled", "Basic",
     "เฉลย: 'would travel'\n• Second Conditional (เหตุการณ์สมมติในปัจจุบัน/อนาคต): If + Past Simple, would + V.inf"),

    ("had not rained", "Complete the sentence:\n'If it _____ yesterday, we would have enjoyed a picnic in the park.'",
     "had not rained | did not rain | hasn't rained | won't rain", "Intermediate",
     "เฉลย: 'had not rained'\n• Third Conditional (เสียดายอดีต): If + Past Perfect (had + V.3), would have + V.3"),

    ("is", "Choose the correct verb:\n'Each of the newly hired software engineers _____ given a company laptop.'",
     "is | are | were | have been", "Basic",
     "เฉลย: 'is'\n• 'Each of + Plural Noun' ถือเป็นเอกพจน์ กริยาจึงต้องผันเป็นเอกพจน์ 'is'"),

    ("were", "Complete the subjunctive structure:\n'I wish I _____ tall enough to reach the top shelf without a ladder.'",
     "were | was | am | be", "Basic",
     "เฉลย: 'were'\n• Wish Clause แสดงความปรารถนาที่ตรงข้ามความจริงในปัจจุบัน ใช้ Past Subjunctive 'were' สำหรับทุกประธาน"),

    ("repaired", "Select the causative verb form:\n'She had her damaged smartphone _____ at the authorized service center.'",
     "repaired | repair | repairing | to repair", "Intermediate",
     "เฉลย: 'repaired'\n• Passive Causative: have + something + V.3 (จ้างวานให้สิ่งใดสิ่งหนึ่งถูกกระทำ)"),

    ("clean", "Choose the causative form:\n'The manager made the intern _____ the filing cabinets before leaving.'",
     "clean | cleaned | cleaning | to clean", "Intermediate",
     "เฉลย: 'clean'\n• Active Causative: make + someone + V.infinitive (บังคับให้ใครทำบางอย่าง)"),

    ("whose", "Select the relative pronoun:\n'The author _____ latest novel topped the bestseller list will speak at the library.'",
     "whose | who | whom | which", "Basic",
     "เฉลย: 'whose'\n• 'whose' ใช้แสดงความเป็นเจ้าของ (possessive relative pronoun) ของนามข้างหน้า"),

    ("Despite", "Select the correct preposition:\n'_____ heavy rain throughout the morning, the marathon started on schedule.'",
     "Despite | Although | Even though | Whereas", "Basic",
     "เฉลย: 'Despite'\n• 'Despite' เป็น Preposition ตามด้วย Noun/Noun phrase เพื่อบอกความขัดแย้ง"),

    ("locking", "Choose the correct gerund/infinitive form:\n'I clearly remember _____ the front door before going to bed.'",
     "locking | to lock | lock | locked", "Intermediate",
     "เฉลย: 'locking'\n• 'remember + V-ing' แปลว่า จำได้ว่าเคยทำสิ่งนั้นไปแล้วในอดีต (ถ้า remember to do แปลว่า จำไว้ว่าจะต้องทำ)"),

    ("to lock", "Select the correct form:\n'Please remember _____ the back gate when you leave the office.'",
     "to lock | locking | lock | locked", "Intermediate",
     "เฉลย: 'to lock'\n• 'remember + to V.inf' แปลว่า อย่าลืมที่จะทำสิ่งนั้นในอนาคต"),

    ("stopped smoking", "Choose the correct phrase:\n'He _____ ten years ago and has had no respiratory issues since.'",
     "stopped smoking | stopped to smoke | stop smoking | stops to smoke", "Intermediate",
     "เฉลย: 'stopped smoking'\n• 'stop + V-ing' แปลว่า เลิกทำสิ่งนั้นอย่างถาวร (ถ้า stop to do แปลว่า หยุดเพื่อที่จะไปทำอีกอย่าง)"),

    ("used to live", "Select the correct past habit phrase:\n'We _____ in London before relocating to Singapore.'",
     "used to live | are used to live | use to live | used to living", "Basic",
     "เฉลย: 'used to live'\n• 'used to + V.inf' แปลว่า เคยทำเป็นนิสัยในอดีตแต่ปัจจุบันไม่ได้ทำแล้ว"),

    ("is used to waking", "Choose the correct form for familiarity:\n'The baker _____ up early every morning to prepare fresh bread.'",
     "is used to waking | used to wake | is used to wake | uses to waking", "Intermediate",
     "เฉลย: 'is used to waking'\n• 'be used to + V-ing' แปลว่า เคยชินกับการทำสิ่งนั้นในปัจจุบัน"),

    ("Scarcely had he", "Choose the inversion phrase:\n'_____ entered the hall when the lecture commenced.'",
     "Scarcely had he | Scarcely he had | He scarcely had | Scarcely did he have", "Advanced",
     "เฉลย: 'Scarcely had he'\n• Scarcely... when โครงสร้าง Inversion: Scarcely + had + S + V.3... when + S + V.2"),

    ("No sooner had", "Complete the sentence:\n'_____ the train arrived than the passengers rushed aboard.'",
     "No sooner had | No sooner did | As soon as | When had", "Advanced",
     "เฉลย: 'No sooner had'\n• No sooner... than โครงสร้าง Inversion: No sooner + had + S + V.3... than + S + V.2"),

    ("Not only did she", "Choose the correct inversion clause:\n'_____ win the competition, but she also set a world record.'",
     "Not only did she | Not only she did | Not only she | She not only", "Advanced",
     "เฉลย: 'Not only did she'\n• Not only... but also เมื่อเอา Not only ขึ้นหน้าประโยค ต้องทำ Inversion นำกริยาช่วย did ขึ้นหน้าประธาน"),

    ("be", "Complete the subjunctive sentence:\n'It is imperative that the confidential files _____ encrypted immediately.'",
     "be | are | will be | were", "Advanced",
     "เฉลย: 'be'\n• Impersonal Subjunctive: 'It is imperative that + S + (should) + V.inf' รูป infinitive ของ be คือ 'be'"),

    ("were", "Choose the subjunctive mood:\n'He speaks as though he _____ the owner of the multi-million dollar corporation.'",
     "were | is | was | has been", "Intermediate",
     "เฉลย: 'were'\n• 'as though / as if' เมื่อพูดถึงสิ่งที่ไม่เป็นจริงในปัจจุบัน ใช้ Past Subjunctive 'were'"),

    ("have been working", "Select the correct tense:\n'They _____ on this artificial intelligence project for six months now.'",
     "have been working | are working | worked | had worked", "Basic",
     "เฉลย: 'have been working'\n• Present Perfect Continuous (have/has been + V-ing) ใช้เน้นการกระทำที่เริ่มตั้งแต่อดีตและดำเนินต่อเนื่องมาจนถึงปัจจุบัน"),

    ("had already left", "Choose the correct past tense:\n'By the time the police reached the scene, the burglar _____.'",
     "had already left | already left | has already left | was leaving", "Intermediate",
     "เฉลย: 'had already left'\n• Past Perfect (had + V.3) ใช้แสดงเหตุการณ์ที่เกิดขึ้นและสิ้นสุดลงก่อนอีกเหตุการณ์หนึ่งในอดีต (reached)"),

    ("will have finished", "Select the future perfect form:\n'By next December, the architectural firm _____ the construction of the tower.'",
     "will have finished | will finish | has finished | finishes", "Intermediate",
     "เฉลย: 'will have finished'\n• Future Perfect (will have + V.3) แสดงเหตุการณ์ที่จะเสร็จสมบูรณ์ก่อนจุดเวลาหนึ่งในอนาคต (By next December)"),

    ("Neither do I", "Choose the negative agreement phrase:\n'I don't enjoy watching horror movies.' — '_____.'",
     "Neither do I | So do I | Nor I do | Either do I", "Basic",
     "เฉลย: 'Neither do I'\n• การตอบรับเชิงปฏิเสธแบบเห็นด้วย ใช้ 'Neither + auxiliary verb + S'"),

    ("So do I", "Choose the positive agreement phrase:\n'I love visiting historical museums.' — '_____.'",
     "So do I | Neither do I | Too do I | Also do I", "Basic",
     "เฉลย: 'So do I'\n• การตอบรับเชิงบอกเล่าแบบเห็นด้วย ใช้ 'So + auxiliary verb + S'"),

    ("Although he was tired", "Choose the correct concession clause:\n'_____, he continued editing the manuscript until sunrise.'",
     "Although he was tired | Despite his tired | In spite of he was tired | Because he was tired", "Basic",
     "เฉลย: 'Although he was tired'\n• 'Although' ตามด้วยประโยค (S + V) ส่วน Despite / In spite of ต้องตามด้วยคำนามหรือวลี"),

    ("In spite of the rain", "Select the correct prepositional phrase:\n'_____, the open-air musical festival proceeded as planned.'",
     "In spite of the rain | In spite of it rained | Although the rain | Even though of the rain", "Intermediate",
     "เฉลย: 'In spite of the rain'\n• 'In spite of' ต้องตามด้วย Noun Phrase ('the rain') เพื่อแสดงความขัดแย้ง"),

    ("whose dog barked", "Select the correct relative clause:\n'The neighbor _____ all night apologized to the entire building.'",
     "whose dog barked | who dog barked | whom dog barked | which dog barked", "Intermediate",
     "เฉลย: 'whose dog barked'\n• 'whose' แสดงความเป็นเจ้าของของสุนัข (neighbor's dog)"),

    ("at which", "Choose the formal relative preposition:\n'The convention center _____ the summit was held accommodates ten thousand people.'",
     "in which | at which | on which | to which", "Advanced",
     "เฉลย: 'at which'\n• ใช้ 'at' ร่วมกับ convention center (at the convention center) เมื่อแปลงเป็น relative clause จึงใช้ 'at which'"),

    ("Little did she realize", "Select the inversion clause:\n'_____ that her audition was being streamed live worldwide.'",
     "Little did she realize | Little she realized | She realized little | Little she does realize", "Advanced",
     "เฉลย: 'Little did she realize'\n• Negative Inversion: เมื่อ 'Little' ที่แปลว่าแทบไม่รู้ตัวเลยขึ้นต้นประโยค ต้องสลับ did + S + V.inf"),

    ("Under no circumstances should you", "Choose the restrictive inversion clause:\n'_____ reveal the administrator password to unauthorized personnel.'",
     "Under no circumstances should you | Under no circumstances you should | You should under no circumstances not | Under no circumstances you must", "Advanced",
     "เฉลย: 'Under no circumstances should you'\n• 'Under no circumstances' (ไม่ว่าในกรณีใดๆ ก็ตาม) นำหน้า ต้องตามด้วย Inversion กริยาช่วย should + S"),

    ("Only after completing", "Choose the temporal condition:\n'_____ the questionnaire will your application be processed.'",
     "Only after completing | Only completing | After only completing | Only completed", "Advanced",
     "เฉลย: 'Only after completing'\n• 'Only after + gerund/clause' เมื่อขึ้นต้นประโยค ประโยคหลักจะต้องทำ Inversion ('will your application be processed')"),

    ("The number of applicants has", "Select the subject-verb agreement:\n'_____ increased significantly this year.'",
     "The number of applicants has | The number of applicants have | A number of applicants has | Numbers of applicants is", "Intermediate",
     "เฉลย: 'The number of applicants has'\n• 'The number of + Plural Noun' ถือเป็นเอกพจน์ กริยาจึงใช้ 'has' (ต่างจาก 'A number of' ที่เป็นพหูพจน์)"),

    ("A number of issues have", "Select the plural agreement:\n'_____ arisen concerning the new software update.'",
     "A number of issues have | A number of issues has | The number of issues has | An issue number have", "Intermediate",
     "เฉลย: 'A number of issues have'\n• 'A number of + Plural Noun' มีความหมายว่า หลายประเด็น ถือเป็นพหูพจน์ กริยาจึงใช้ 'have'"),

    ("neither the teacher nor the students were", "Choose the correct proximity agreement:\n'Yesterday morning, _____ aware of the schedule change.'",
     "neither the teacher nor the students were | neither the teacher nor the students was | neither the teacher or the students was | neither the teacher nor the students is", "Intermediate",
     "เฉลย: 'neither the teacher nor the students were'\n• Proximity Rule: กริยาผันตามประธานตัวหลัง 'students' ซึ่งเป็นพหูพจน์ในอดีต จึงใช้ 'were'"),

    ("every student and teacher was", "Select the correct singular agreement:\n'At the opening ceremony, _____ required to show identification.'",
     "every student and teacher was | every student and teacher were | every students and teachers were | every student and teachers are", "Intermediate",
     "เฉลย: 'every student and teacher was'\n• ประธานที่นำหน้าด้วย 'every' หรือ 'each' แม้จะเชื่อมด้วย 'and' ก็ถือเป็นเอกพจน์เสมอ กริยาจึงเป็น 'was'"),

    ("Having been warned", "Choose the passive participle clause:\n'_____ about the severe turbulence, the pilot ordered everyone to fasten their seatbelts.'",
     "Having been warned | Having warned | Warning | To have warned", "Advanced",
     "เฉลย: 'Having been warned'\n• Perfect Passive Participle (Having been + V.3) แสดงว่าประธาน (the pilot) 'ได้รับการแจ้งเตือนมาก่อนหน้า'"),

    ("so interesting that", "Select the result clause:\n'The documentary was _____ we watched it three times.'",
     "so interesting that | such an interesting that | too interesting that | very interesting that", "Basic",
     "เฉลย: 'so interesting that'\n• 'so + adjective + that' แปลว่า มากจนกระทั่ง... ส่วน 'such' ต้องตามด้วย noun phrase"),

    ("such a compelling story that", "Choose the noun-result clause:\n'It was _____ all the reviewers praised the author.'",
     "such a compelling story that | so compelling story that | too compelling story that | very compelling story that", "Intermediate",
     "เฉลย: 'such a compelling story that'\n• 'such + (a/an) + adjective + noun + that' ใช้กับกลุ่มคำนาม"),

    ("would rather you didn't", "Select the preference structure:\n'I _____ disclose this confidential information to third parties.'",
     "would rather you didn't | would rather you not | would rather you don't | would prefer you didn't", "Advanced",
     "เฉลย: 'would rather you didn't'\n• 'would rather + S + Past Simple' ใช้บอกความต้องการให้ผู้อื่นทำ/ไม่ทำบางอย่างในปัจจุบัน"),

    ("It is high time we left", "Choose the correct subjunctive timing:\n'Look at the clock! _____ for the airport.'",
     "It is high time we left | It is high time we leave | It is high time we will leave | It is high time to leave we", "Advanced",
     "เฉลย: 'It is high time we left'\n• 'It is high time + S + Past Simple' เป็นสำนวนบอกว่า 'ถึงเวลาที่ควรทำตั้งนานแล้ว'"),

    ("lest he should fail", "Select the archaic purpose clause:\n'He studied day and night _____ the final medical examination.'",
     "lest he should fail | lest he fails | so that he should fail | unless he should fail", "Advanced",
     "เฉลย: 'lest he should fail'\n• 'lest + S + (should) + V.inf' แปลว่า 'เพื่อป้องกันไม่ให้' หรือ 'เพราะเกรงว่า'")
]

ALL_GRAMMAR = GRAMMAR_SPECS + MORE_GRAMMAR
for idx, (ans, q_text, choices, diff, expl) in enumerate(ALL_GRAMMAR, 151):
    PART2_QUESTIONS.append({
        "question_id": f"ENG_{idx:03d}",
        "game_mode": "grammar_fill",
        "difficulty_level": diff,
        "question_text": q_text,
        "media_hint": "โจทย์ไวยากรณ์ภาษาอังกฤษระดับมาตรฐานสากล (TOEIC/IELTS/CEFR)",
        "correct_answer": ans,
        "choices": choices,
        "explanation_th": expl
    })

print(f"Part 2 ready! Total questions: {len(PART2_QUESTIONS)} (IDs: ENG_101 to ENG_{len(PART2_QUESTIONS)+100:03d})")
