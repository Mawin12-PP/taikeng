# -*- coding: utf-8 -*-
"""Part 4: Modes 7 & 8 (100 Questions: ENG_301 to ENG_400).

- Mode 7: audio_scramble (50 items: ENG_301 to ENG_350)
- Mode 8: fill_in_the_sound (50 items: ENG_351 to ENG_400)
"""

PART4_QUESTIONS = []

# ==============================================================================
# MODE 7: audio_scramble (50 items: ENG_301 to ENG_350)
# ==============================================================================
SCRAMBLE_SPECS = [
    # Basic (15 items: 301-315)
    (
        "Could you please pass me the document on the desk?",
        "[the desk? / Could you / on / pass me / the document / please]",
        "Could you please pass me the document on the desk? | Could you pass please me on the document the desk? | Please could pass you the desk on me document? | Could on the desk you pass please me the document?",
        "Basic",
        "เสียงผู้หญิงสำเนียงบริติชสุภาพ: Could you please pass me the document on the desk?",
        "แปลโจทย์: เรียงประโยคคำขอร้องอย่างสุภาพให้ถูกต้องตามไวยากรณ์\n• เฉลย: 'Could you please pass me the document on the desk?' (กรุณาส่งเอกสารที่อยู่บนโต๊ะให้ฉันได้ไหมคะ?)\n• โครงสร้าง: Could you + please + V.inf (pass) + Indirect Object (me) + Direct Object (the document) + Prep phrase (on the desk)\n• วิเคราะห์ตัวเลือกหลอก:\n- ข้อ 2 วาง please คั่น me ผิดตำแหน่ง\n- ข้อ 3 และ 4 สลับตำแหน่งกริยาช่วยและประธานจนผิดโครงสร้างประโยคคำถาม"
    ),
    (
        "We look forward to seeing you at the conference tomorrow.",
        "[tomorrow. / We look / seeing you / forward to / at the conference]",
        "We look forward to seeing you at the conference tomorrow. | We look forward seeing you to at the conference tomorrow. | We to seeing you look forward at the conference tomorrow. | Tomorrow we look seeing you forward to at the conference.",
        "Basic",
        "เสียงผู้ชายสำเนียงอเมริกันอบอุ่น: We look forward to seeing you at the conference tomorrow.",
        "แปลโจทย์: เรียงประโยคบอกความรู้สึกในจดหมายธุรกิจ\n• เฉลย: 'We look forward to seeing you at the conference tomorrow.' (พวกเราตั้งตารอคอยที่จะได้พบคุณที่งานประชุมในวันพรุ่งนี้)\n• โครงสร้าง: S (We) + look forward to (กริยาวลี) + V.ing (seeing you) + Place (at the conference) + Time (tomorrow)\n• วิเคราะห์ตัวเลือกหลอก:\n- ข้อ 2 สลับตำแหน่ง to ไปไว้หลัง seeing you\n- ข้อ 3 และ 4 สลับสำนวน look forward to จนขาดตอนและผิดไวยากรณ์"
    ),
    (
        "How long does it take to get to the airport?",
        "[to get to / How long / the airport? / does it take]",
        "How long does it take to get to the airport? | How does it take long to get to the airport? | How long it does take to get the airport to? | How long take does it to get to the airport?",
        "Basic",
        "เสียงนักท่องเที่ยวสำเนียงบริติชถามทาง: How long does it take to get to the airport?",
        "แปลโจทย์: เรียงประโยคคำถามถามระยะเวลาเดินทาง\n• เฉลย: 'How long does it take to get to the airport?' (ใช้เวลาเดินทางไปสนามบินนานเท่าไหร่?)\n• โครงสร้าง: Question Word (How long) + Auxiliary Verb (does) + Subject (it) + Verb (take) + to-infinitive (to get to the airport)\n• วิเคราะห์ตัวเลือกหลอก:\n- ข้อ 2 เอา long ไปไว้หลัง take ผิดตำแหน่ง Question Word\n- ข้อ 3 ไม่สลับกริยาช่วย does มาไว้หน้าประธาน it ในประโยคคำถาม\n- ข้อ 4 วาง take หน้า does it สลับตำแหน่งผิด"
    ),
    (
        "Please remember to turn off the lights before leaving the office.",
        "[the office. / Please remember / the lights / before leaving / to turn off]",
        "Please remember to turn off the lights before leaving the office. | Please remember the lights to turn off before leaving the office. | Before leaving please remember turn off the office the lights. | Please to remember turn off the lights before leaving the office.",
        "Basic",
        "เสียงพนักงานสำนักงานย้ำเตือนเพื่อนร่วมงาน: Please remember to turn off the lights before leaving the office.",
        "แปลโจทย์: กรุณาจำไว้ว่าต้องปิดไฟก่อนออกจากสำนักงาน\n• เฉลย: 'Please remember to turn off the lights before leaving the office.'\n• โครงสร้าง: Imperative (Please remember) + to-infinitive (to turn off) + Object (the lights) + Adverbial clause (before leaving the office)"
    ),
    (
        "She usually takes the underground train to work during rush hour.",
        "[during rush hour. / She usually / to work / takes / the underground train]",
        "She usually takes the underground train to work during rush hour. | She takes usually the underground train during rush hour to work. | Usually she during rush hour takes to work the underground train. | She takes to work usually the underground train during rush hour.",
        "Basic",
        "เสียงบรรยายกิจวัตรประจำวัน: She usually takes the underground train to work during rush hour.",
        "แปลโจทย์: เธอขึ้นรถไฟใต้ดินไปทำงานเป็นประจำในช่วงชั่วโมงเร่งด่วน\n• เฉลย: 'She usually takes the underground train to work during rush hour.'\n• โครงสร้าง: Subject + Adverb of Frequency (usually) + Main Verb (takes) + Direct Object (the underground train) + Prep Phrases"
    ),
    (
        "Would you like another cup of hot coffee while you wait?",
        "[Would you / while you wait? / hot coffee / like / another cup of]",
        "Would you like another cup of hot coffee while you wait? | Would like you another cup of hot coffee while you wait? | You would like another cup of hot coffee while wait you? | Would you another cup of hot coffee like while you wait?",
        "Basic",
        "เสียงพนักงานเสิร์ฟเสนอเครื่องดื่ม: Would you like another cup of hot coffee while you wait?",
        "แปลโจทย์: คุณต้องการกาแฟร้อนอีกสักแก้วระหว่างรอไหมครับ?\n• เฉลย: 'Would you like another cup of hot coffee while you wait?'\n• โครงสร้างข้อเสนอสุภาพ: Would you like + Noun phrase + Adverbial clause"
    ),
    (
        "The flight was delayed because of unexpected technical maintenance.",
        "[The flight / technical maintenance. / was delayed / because of / unexpected]",
        "The flight was delayed because of unexpected technical maintenance. | The flight delayed was because of unexpected technical maintenance. | Because of unexpected technical maintenance the flight delayed was. | The flight was because of unexpected technical maintenance delayed.",
        "Basic",
        "เสียงประกาศสนามบิน: The flight was delayed because of unexpected technical maintenance.",
        "แปลโจทย์: เที่ยวบินล่าช้าเนื่องจากการซ่อมบำรุงทางเทคนิคที่ไม่คาดคิด\n• เฉลย: 'The flight was delayed because of unexpected technical maintenance.'\n• โครงสร้าง Passive Voice: S + was + V.3 (delayed) + Prepositional phrase (because of + Noun phrase)"
    ),
    (
        "He did not know where he had misplaced his car keys.",
        "[his car keys. / where / He did not / he had misplaced / know]",
        "He did not know where he had misplaced his car keys. | He did not know he had misplaced where his car keys. | Where he had misplaced he did not know his car keys. | He did know not where he had misplaced his car keys.",
        "Basic",
        "เสียงเล่าเรื่องชายหนุ่มหากุญแจรถไม่เจอ: He did not know where he had misplaced his car keys.",
        "แปลโจทย์: เขาไม่รู้ว่าเขาวางกุญแจรถผิดที่ไว้ที่ไหน\n• เฉลย: 'He did not know where he had misplaced his car keys.'\n• โครงสร้าง Noun Clause ทำหน้าที่เป็นกรรม: S + V + [where + S + had misplaced + O]"
    ),
    (
        "You should check your boarding pass before proceeding to security.",
        "[before proceeding / You should / your boarding pass / check / to security.]",
        "You should check your boarding pass before proceeding to security. | You check should your boarding pass before proceeding to security. | Before proceeding you should your boarding pass check to security. | You should your boarding pass check before proceeding to security.",
        "Basic",
        "เสียงเจ้าหน้าที่สายการบินแนะนำผู้โดยสาร: You should check your boarding pass before proceeding to security.",
        "แปลโจทย์: คุณควรตรวจสอบบัตรขึ้นเครื่องก่อนเดินไปยังจุดตรวจความปลอดภัย\n• เฉลย: 'You should check your boarding pass before proceeding to security.'\n• โครงสร้าง: Modal + Bare Infinitive (should check) + Direct Object + Prepositional phrase"
    ),
    (
        "I would appreciate it if you could send me the invoice.",
        "[if you could / I would / the invoice. / appreciate it / send me]",
        "I would appreciate it if you could send me the invoice. | I appreciate would it if you could send me the invoice. | If you could send me I would appreciate the invoice it. | I would it appreciate if you could send me the invoice.",
        "Basic",
        "เสียงขอเอกสารทางธุรกิจสุภาพ: I would appreciate it if you could send me the invoice.",
        "แปลโจทย์: ฉันจะขอบคุณมากหากคุณสามารถส่งใบแจ้งหนี้ให้ฉันได้\n• เฉลย: 'I would appreciate it if you could send me the invoice.'\n• สำนวนมาตรฐาน: 'I would appreciate it if you could...'"
    ),
    (
        "They decided to postpone the team meeting until next Tuesday morning.",
        "[until next / the team meeting / They decided / Tuesday morning. / to postpone]",
        "They decided to postpone the team meeting until next Tuesday morning. | They decided the team meeting to postpone until next Tuesday morning. | Until next Tuesday morning they decided to postpone the team meeting. | They to postpone decided the team meeting until next Tuesday morning.",
        "Basic",
        "เสียงผู้จัดการแจ้งการเลื่อนนัด: They decided to postpone the team meeting until next Tuesday morning.",
        "แปลโจทย์: พวกเขาตัดสินใจเลื่อนการประชุมทีมออกไปจนถึงเช้าวันอังคารหน้า\n• เฉลย: 'They decided to postpone the team meeting until next Tuesday morning.'\n• โครงสร้าง: S + decided + to-infinitive + Object + Time phrase"
    ),
    (
        "What time does the express train arrive at the central station?",
        "[the express train / What time / at the central station? / arrive / does]",
        "What time does the express train arrive at the central station? | What time the express train does arrive at the central station? | What time does arrive the express train at the central station? | Does what time the express train arrive at the central station?",
        "Basic",
        "เสียงถามรอบรถไฟ: What time does the express train arrive at the central station?",
        "แปลโจทย์: รถไฟด่วนมาถึงสถานีกลางเวลาเท่าไร?\n• เฉลย: 'What time does the express train arrive at the central station?'\n• โครงสร้างประโยคคำถาม Wh-question: Wh-phrase + does + Subject + Verb + Prep phrase"
    ),
    (
        "Don't forget to attach your resume when applying for the job.",
        "[your resume / Don't forget / when applying / to attach / for the job.]",
        "Don't forget to attach your resume when applying for the job. | Don't forget attach your resume to when applying for the job. | When applying don't forget your resume to attach for the job. | Don't forget your resume to attach when applying for the job.",
        "Basic",
        "เสียงคำแนะนำการสมัครงาน: Don't forget to attach your resume when applying for the job.",
        "แปลโจทย์: อย่าลืมแนบเรซูเมของคุณเมื่อสมัครงาน\n• เฉลย: 'Don't forget to attach your resume when applying for the job.'\n• โครงสร้าง: Imperative (Don't forget) + to-infinitive + Object + Time clause"
    ),
    (
        "The newly opened restaurant serves delicious authentic Italian pizza.",
        "[delicious authentic / The newly opened / serves / Italian pizza. / restaurant]",
        "The newly opened restaurant serves delicious authentic Italian pizza. | The restaurant newly opened serves delicious Italian pizza authentic. | Serves the newly opened restaurant delicious authentic Italian pizza. | The newly opened serves restaurant delicious authentic Italian pizza.",
        "Basic",
        "เสียงรีวิวร้านอาหาร: The newly opened restaurant serves delicious authentic Italian pizza.",
        "แปลโจทย์: ร้านอาหารที่เพิ่งเปิดใหม่เสิร์ฟพิซซ่าอิตาเลียนแท้ๆ แสนอร่อย\n• เฉลย: 'The newly opened restaurant serves delicious authentic Italian pizza.'\n• ลำดับคำคุณศัพท์และประธานกริยากรรมที่ถูกต้อง"
    ),
    (
        "Have you ever visited the ancient temples in northern Thailand?",
        "[in northern Thailand? / Have you / the ancient temples / visited / ever]",
        "Have you ever visited the ancient temples in northern Thailand? | Have ever you visited the ancient temples in northern Thailand? | You have ever visited the ancient temples in northern Thailand? | Ever have you visited the ancient temples in northern Thailand?",
        "Basic",
        "เสียงสนทนาท่องเที่ยว: Have you ever visited the ancient temples in northern Thailand?",
        "แปลโจทย์: คุณเคยไปเยือนวัดโบราณทางภาคเหนือของประเทศไทยไหม?\n• เฉลย: 'Have you ever visited the ancient temples in northern Thailand?'\n• โครงสร้าง Present Perfect ประโยคคำถาม: Have + Subject + ever + V.3 + Object"
    ),

    # Intermediate (20 items: 316-335)
    (
        "Having completed the comprehensive financial audit, the committee submitted its report.",
        "[the committee / Having completed / the comprehensive financial audit, / its report. / submitted]",
        "Having completed the comprehensive financial audit, the committee submitted its report. | The committee having completed the comprehensive financial audit, submitted its report. | Having completed the committee the comprehensive financial audit, submitted its report. | Submitted its report the committee, having completed the comprehensive financial audit.",
        "Intermediate",
        "เสียงรายงานทางการเงิน: Having completed the comprehensive financial audit, the committee submitted its report.",
        "แปลโจทย์: เมื่อการตรวจสอบทางการเงินที่ครอบคลุมเสร็จสิ้นลง คณะกรรมการก็ได้ส่งรายงาน\n• เฉลย: 'Having completed the comprehensive financial audit, the committee submitted its report.'\n• โครงสร้าง Participle Clause: Having + V.3, Subject + Verb + Object"
    ),
    (
        "Under no circumstances should confidential passwords be disclosed to unauthorized third parties.",
        "[should confidential / Under no circumstances / be disclosed / passwords / to unauthorized third parties.]",
        "Under no circumstances should confidential passwords be disclosed to unauthorized third parties. | Under no circumstances confidential passwords should be disclosed to unauthorized third parties. | Should confidential passwords under no circumstances be disclosed to unauthorized third parties. | Confidential passwords should under no circumstances disclosed be to unauthorized third parties.",
        "Intermediate",
        "เสียงนโยบายไอทีองค์กร: Under no circumstances should confidential passwords be disclosed to unauthorized third parties.",
        "แปลโจทย์: ไม่ว่าในกรณีใดก็ตาม รหัสผ่านที่เป็นความลับจะต้องไม่ถูกเปิดเผยต่อบุคคลภายนอกที่ไม่ได้รับอนุญาต\n• เฉลย: 'Under no circumstances should confidential passwords be disclosed to unauthorized third parties.'\n• กฎ Negative Inversion: Under no circumstances + Modal (should) + Subject + Passive Verb"
    ),
    (
        "The annual technology conference which was originally scheduled for July has been postponed.",
        "[for July / The annual technology conference / has been postponed. / which was originally scheduled]",
        "The annual technology conference which was originally scheduled for July has been postponed. | The annual technology conference has been postponed which was originally scheduled for July. | Which was originally scheduled for July the annual technology conference has been postponed. | For July which was originally scheduled the annual technology conference has been postponed.",
        "Intermediate",
        "เสียงประกาศเลื่อนการจัดงาน: The annual technology conference which was originally scheduled for July has been postponed.",
        "แปลโจทย์: งานสัมมนาเทคโนโลยีประจำปีซึ่งเดิมมีกำหนดจัดขึ้นในเดือนกรกฎาคมได้ถูกเลื่อนออกไป\n• โครงสร้าง: Subject + Relative Clause (which...) + Main Verb (has been postponed)"
    ),
    (
        "It is essential that every prospective applicant submit all required transcripts.",
        "[all required transcripts. / It is essential / submit / that every prospective applicant]",
        "It is essential that every prospective applicant submit all required transcripts. | It is essential that every prospective applicant submits all required transcripts. | That every prospective applicant submit all required transcripts it is essential. | It is essential that submit every prospective applicant all required transcripts.",
        "Intermediate",
        "เสียงข้อกำหนดการรับสมัครทุน: It is essential that every prospective applicant submit all required transcripts.",
        "แปลโจทย์: เป็นสิ่งจำเป็นอย่างยิ่งที่ผู้สมัครทุกคนต้องส่งใบแสดงผลการเรียนที่จำเป็นทั้งหมด\n• กฎ Subjunctive: It is essential that + S + Bare Infinitive (submit)"
    ),
    (
        "Rarely does an opportunity like this present itself in modern venture capital.",
        "[in modern venture capital. / Rarely does / like this / an opportunity / present itself]",
        "Rarely does an opportunity like this present itself in modern venture capital. | Rarely an opportunity like this does present itself in modern venture capital. | Does rarely an opportunity like this present itself in modern venture capital. | An opportunity like this does rarely present itself in modern venture capital.",
        "Intermediate",
        "เสียงสัมภาษณ์นักลงทุน: Rarely does an opportunity like this present itself in modern venture capital.",
        "แปลโจทย์: แทบจะไม่เคยมีโอกาสเช่นนี้ปรากฏขึ้นในวงการร่วมทุนสมัยใหม่\n• กฎ Negative Inversion: Rarely + does + Subject + Verb (present)"
    ),
    (
        "Despite facing intense competition, the start-up succeeded in capturing substantial market share.",
        "[the start-up / in capturing / succeeded / substantial market share. / Despite facing intense competition,]",
        "Despite facing intense competition, the start-up succeeded in capturing substantial market share. | Despite facing intense competition, succeeded the start-up in capturing substantial market share. | Succeeded the start-up in capturing substantial market share despite facing intense competition. | In capturing substantial market share, despite facing intense competition the start-up succeeded.",
        "Intermediate",
        "เสียงรายงานข่าวเศรษฐกิจ: Despite facing intense competition, the start-up succeeded in capturing substantial market share.",
        "แปลโจทย์: แม้จะต้องเผชิญกับการแข่งขันที่ดุเดือด แต่สตาร์ทอัพแห่งนี้ก็ประสบความสำเร็จในการแย่งชิงส่วนแบ่งการตลาดจำนวนมาก\n• เฉลย: 'Despite facing intense competition, the start-up succeeded in capturing substantial market share.'\n• โครงสร้าง Prepositional Phrase + Main Clause"
    ),
    (
        "The newly appointed director emphasized the necessity of strict quality control standards.",
        "[strict quality control standards. / emphasized / of / The newly appointed director / the necessity]",
        "The newly appointed director emphasized the necessity of strict quality control standards. | The newly appointed director the necessity of strict quality control standards emphasized. | Emphasized the newly appointed director the necessity of strict quality control standards. | Strict quality control standards emphasized the necessity of the newly appointed director.",
        "Intermediate",
        "เสียงแถลงนโยบายผู้บริหาร: The newly appointed director emphasized the necessity of strict quality control standards.",
        "แปลโจทย์: ผู้อำนวยการที่ได้รับการแต่งตั้งใหม่ได้เน้นย้ำถึงความจำเป็นของมาตรฐานการควบคุมคุณภาพที่เข้มงวด\n• โครงสร้างประโยคบอกเล่า S + V + O + Prep phrase"
    ),
    (
        "Neither the project manager nor the software developers were aware of the glitch.",
        "[aware of the glitch. / nor the software developers / Neither the project manager / were]",
        "Neither the project manager nor the software developers were aware of the glitch. | Neither the software developers nor the project manager were aware of the glitch. | The project manager neither nor the software developers were aware of the glitch. | Neither the project manager nor were the software developers aware of the glitch.",
        "Intermediate",
        "เสียงประชุมแก้ไขบั๊ก: Neither the project manager nor the software developers were aware of the glitch.",
        "แปลโจทย์: ทั้งผู้จัดการโครงการและเหล่านักพัฒนาซอฟต์แวร์ต่างไม่ทราบถึงข้อผิดพลาดของระบบ\n• กฎ Correlative Conjunction: Neither A nor B + Verb ผันตาม B (the software developers -> were)"
    ),
    (
        "Had we received the shipment on time, we would have fulfilled all orders.",
        "[we would have / Had we received / fulfilled all orders. / the shipment on time,]",
        "Had we received the shipment on time, we would have fulfilled all orders. | We had received the shipment on time, we would have fulfilled all orders. | Had received we the shipment on time, we would have fulfilled all orders. | Would we have fulfilled all orders, had we received the shipment on time.",
        "Intermediate",
        "เสียงวิเคราะห์ข้อผิดพลาดฝ่ายคลังสินค้า: Had we received the shipment on time, we would have fulfilled all orders.",
        "แปลโจทย์: หากเราได้รับสินค้าตรงเวลา เราก็คงจะจัดส่งออเดอร์ทั้งหมดได้ครบถ้วน\n• กฎ Inversion Conditional 3: Had + S + V.3, S + would have + V.3"
    ),
    (
        "Not only did the clinical research meet targets, but it also broke records.",
        "[meet targets, / Not only did / but it also / the clinical research / broke records.]",
        "Not only did the clinical research meet targets, but it also broke records. | Not only the clinical research did meet targets, but it also broke records. | Did not only the clinical research meet targets, but it also broke records. | Not only did meet targets the clinical research, but it also broke records.",
        "Intermediate",
        "เสียงแถลงผลการวิจัยยา: Not only did the clinical research meet targets, but it also broke records.",
        "แปลโจทย์: การวิจัยทางคลินิกไม่เพียงแต่บรรลุเป้าหมายเท่านั้น แต่ยังทำลายสถิติอีกด้วย\n• กฎ Inversion: Not only + did + S + V.inf..., but also..."
    ),
    (
        "Walking through the historical district, the tourists marveled at the classical architecture.",
        "[the tourists / at the classical architecture. / Walking through the historical district, / marveled]",
        "Walking through the historical district, the tourists marveled at the classical architecture. | Walking through the historical district, marveled the tourists at the classical architecture. | The tourists walking through the historical district, at the classical architecture marveled. | Marveled the tourists at the classical architecture walking through the historical district.",
        "Intermediate",
        "เสียงไกด์นำเที่ยว: Walking through the historical district, the tourists marveled at the classical architecture.",
        "แปลโจทย์: ขณะเดินชมย่านประวัติศาสตร์ เหล่านักท่องเที่ยวต่างตื่นตาตื่นใจกับสถาปัตยกรรมคลาสสิก\n• Participle Clause ทำหน้าที่ขยายประธาน the tourists"
    ),
    (
        "It was because of his tireless perseverance that the international initiative triumphed.",
        "[that the international initiative triumphed. / tireless perseverance / because of his / It was]",
        "It was because of his tireless perseverance that the international initiative triumphed. | Because of his tireless perseverance it was that the international initiative triumphed. | It was that the international initiative triumphed because of his tireless perseverance. | That the international initiative triumphed it was because of his tireless perseverance.",
        "Intermediate",
        "เสียงสดุดีบุคคลสำคัญ: It was because of his tireless perseverance that the international initiative triumphed.",
        "แปลโจทย์: ด้วยความเพียรพยายามอย่างไม่ย่อท้อของเขา โครงการระดับนานาชาติจึงได้รับชัยชนะ\n• Cleft Sentence โครงสร้างเน้นย้ำ: It was [focus] that [clause]"
    ),
    (
        "The proposal will be implemented provided that sufficient financial resources are allocated.",
        "[provided that / will be implemented / sufficient financial resources / The proposal / are allocated.]",
        "The proposal will be implemented provided that sufficient financial resources are allocated. | Provided that the proposal will be implemented sufficient financial resources are allocated. | The proposal provided that sufficient financial resources will be implemented are allocated. | Sufficient financial resources are allocated provided that the proposal will be implemented.",
        "Intermediate",
        "เสียงประชุมงบประมาณ: The proposal will be implemented provided that sufficient financial resources are allocated.",
        "แปลโจทย์: ข้อเสนอนี้จะได้รับการนำไปปฏิบัติ หากมีการจัดสรรทรัพยากรทางการเงินที่เพียงพอ\n• ตัวเชื่อมเงื่อนไข 'provided that' (= only if)"
    ),
    (
        "So rapid was the proliferation of smartphones that it revolutionized global communication.",
        "[that it revolutionized / the proliferation of smartphones / global communication. / So rapid was]",
        "So rapid was the proliferation of smartphones that it revolutionized global communication. | So rapid the proliferation of smartphones was that it revolutionized global communication. | Was so rapid the proliferation of smartphones that it revolutionized global communication. | The proliferation of smartphones was so rapid that revolutionized global communication.",
        "Intermediate",
        "เสียงบรรยายประวัติศาสตร์เทคโนโลยี: So rapid was the proliferation of smartphones that it revolutionized global communication.",
        "แปลโจทย์: การแพร่หลายอย่างรวดเร็วของสมาร์ตโฟนเกิดขึ้นเร็วมากจนกระทั่งมันปฏิวัติการสื่อสารระดับโลก\n• กฎ Inversion: So + Adjective + was + Subject + that-clause"
    ),
    (
        "Only after conducting rigorous laboratory evaluations did the scientists announce their breakthrough.",
        "[did the scientists / Only after conducting / their breakthrough. / rigorous laboratory evaluations / announce]",
        "Only after conducting rigorous laboratory evaluations did the scientists announce their breakthrough. | Only after conducting rigorous laboratory evaluations the scientists did announce their breakthrough. | The scientists announced their breakthrough only after conducting did rigorous laboratory evaluations. | Did the scientists announce their breakthrough only after conducting rigorous laboratory evaluations.",
        "Intermediate",
        "เสียงแถลงข่าวนักวิทยาศาสตร์: Only after conducting rigorous laboratory evaluations did the scientists announce their breakthrough.",
        "แปลโจทย์: หลังจากทำการทดสอบในห้องปฏิบัติการอย่างเข้มงวดแล้วเท่านั้น นักวิทยาศาสตร์จึงได้ประกาศการค้นพบครั้งสำคัญ\n• กฎ Inversion: Only after... + did + Subject + Verb"
    ),
    (
        "The committee recommended that an independent external auditor review the accounting statements.",
        "[review the accounting statements. / that an independent / The committee recommended / external auditor]",
        "The committee recommended that an independent external auditor review the accounting statements. | The committee recommended that an independent external auditor reviews the accounting statements. | That an independent external auditor review the accounting statements recommended the committee. | The committee recommended an independent external auditor to review the accounting statements.",
        "Intermediate",
        "เสียงข้อเสนอแนะคณะกรรมการตรวจสอบ: The committee recommended that an independent external auditor review the accounting statements.",
        "แปลโจทย์: คณะกรรมการแนะนำให้ผู้ตรวจสอบบัญชีอิสระจากภายนอกทำการตรวจสอบงบการเงิน\n• Mandative Subjunctive: recommended that + S + Bare Infinitive (review ไม่เติม -s)"
    ),
    (
        "Scarcely had the plane touched down when a torrential thunderstorm erupted over the tarmac.",
        "[the plane touched down / Scarcely had / when a torrential thunderstorm / erupted over the tarmac.]",
        "Scarcely had the plane touched down when a torrential thunderstorm erupted over the tarmac. | Scarcely the plane had touched down when a torrential thunderstorm erupted over the tarmac. | Had scarcely the plane touched down when a torrential thunderstorm erupted over the tarmac. | When a torrential thunderstorm erupted scarcely had the plane touched down over the tarmac.",
        "Intermediate",
        "เสียงนักบินบรรยายสภาพอากาศ: Scarcely had the plane touched down when a torrential thunderstorm erupted over the tarmac.",
        "แปลโจทย์: ทันทีที่เครื่องบินแตะพื้นรันเวย์ พายุฝนฟ้าคะนองรุนแรงก็ปะทุขึ้นเหนือลานจอด\n• กฎ Inversion: Scarcely had + S + V.3 + when + S + V.2"
    ),
    (
        "What astonished the board of directors most was the unprecedented surge in overseas revenue.",
        "[was the unprecedented surge / of directors most / What astonished the board / in overseas revenue.]",
        "What astonished the board of directors most was the unprecedented surge in overseas revenue. | What the board of directors astonished most was the unprecedented surge in overseas revenue. | The board of directors was astonished most what was the unprecedented surge in overseas revenue. | Was what astonished the board of directors most the unprecedented surge in overseas revenue.",
        "Intermediate",
        "เสียงรายงานผลประกอบการประจำปี: What astonished the board of directors most was the unprecedented surge in overseas revenue.",
        "แปลโจทย์: สิ่งที่ทำให้คณะกรรมการบริหารประหลาดใจมากที่สุดคือยอดรายได้จากต่างประเทศที่พุ่งสูงขึ้นอย่างที่ไม่เคยมีมาก่อน\n• โครงสร้าง Wh-clause as Subject: What + Verb + Object + was + Complement"
    ),
    (
        "By the time the regulatory reform takes effect, the firm will have upgraded its infrastructure.",
        "[takes effect, / the firm will have / By the time the regulatory reform / upgraded its infrastructure.]",
        "By the time the regulatory reform takes effect, the firm will have upgraded its infrastructure. | The firm will have upgraded its infrastructure by the time takes effect the regulatory reform. | By the time the regulatory reform will take effect, the firm has upgraded its infrastructure. | By the time upgraded its infrastructure, the firm takes effect the regulatory reform.",
        "Intermediate",
        "เสียงที่ปรึกษากฎหมายองค์กร: By the time the regulatory reform takes effect, the firm will have upgraded its infrastructure.",
        "แปลโจทย์: เมื่อถึงเวลาที่การปฏิรูปกฎระเบียบมีผลบังคับใช้ บริษัทก็คงจะได้อัปเกรดโครงสร้างพื้นฐานเสร็จสิ้นแล้ว\n• กฎ Future Perfect: By the time + Present Simple, S + will have + V.3"
    ),
    (
        "Regardless of the impending economic downturn, corporate investments in renewable energy expanded.",
        "[in renewable energy expanded. / Regardless of / the impending economic downturn, / corporate investments]",
        "Regardless of the impending economic downturn, corporate investments in renewable energy expanded. | Regardless the impending economic downturn of, corporate investments in renewable energy expanded. | Corporate investments regardless of the impending economic downturn in renewable energy expanded. | Expanded corporate investments in renewable energy regardless of the impending economic downturn.",
        "Intermediate",
        "เสียงรายงานการลงทุนพลังงานสะอาด: Regardless of the impending economic downturn, corporate investments in renewable energy expanded.",
        "แปลโจทย์: โดยไม่คำนึงถึงภาวะเศรษฐกิจตกต่ำที่กำลังจะมาถึง การลงทุนของภาคเอกชนในพลังงานหมุนเวียนยังคงขยายตัว\n• สำนวน Prepositional Phrase 'Regardless of + Noun phrase'"
    ),

    # Advanced (15 items: 336-350)
    (
        "So intricate was the merger transaction structure that even veteran corporate attorneys struggled to unravel it.",
        "[the merger transaction structure / that even veteran corporate attorneys / struggled to unravel it. / So intricate was]",
        "So intricate was the merger transaction structure that even veteran corporate attorneys struggled to unravel it. | So intricate the merger transaction structure was that even veteran corporate attorneys struggled to unravel it. | Was so intricate the merger transaction structure that even veteran corporate attorneys struggled to unravel it. | Even veteran corporate attorneys struggled to unravel it that so intricate was the merger transaction structure.",
        "Advanced",
        "เสียงอาจารย์นิติศาสตร์ธุรกิจ: So intricate was the merger transaction structure that even veteran corporate attorneys struggled to unravel it.",
        "แปลโจทย์: โครงสร้างธุรกรรมการควบรวมกิจการนั้นสลับซับซ้อนมากเสียจนกระทั่งทนายความบริษัทผู้ช่ำชองยังต้องดิ้นรนเพื่อทำความเข้าใจ\n• กฎ Inversion: So + Adjective + Verb (was) + Subject + that-clause"
    ),
    (
        "Were the multinational conglomerate to face sudden insolvency, the systemic shock would reverberate worldwide.",
        "[the systemic shock / would reverberate worldwide. / Were the multinational conglomerate / to face sudden insolvency,]",
        "Were the multinational conglomerate to face sudden insolvency, the systemic shock would reverberate worldwide. | The multinational conglomerate were to face sudden insolvency, the systemic shock would reverberate worldwide. | Were to face sudden insolvency the multinational conglomerate, would reverberate worldwide the systemic shock. | The systemic shock would reverberate worldwide were the multinational conglomerate facing sudden insolvency.",
        "Advanced",
        "เสียงวิเคราะห์เสถียรภาพระบบการเงินโลก: Were the multinational conglomerate to face sudden insolvency, the systemic shock would reverberate worldwide.",
        "แปลโจทย์: หากกลุ่มบริษัทยักษ์ใหญ่ข้ามชาติต้องเผชิญกับภาวะล้มละลายกะทันหัน แรงกระแทกเชิงระบบจะส่งผลสะเทือนไปทั่วโลก\n• กฎ Inversion Conditional 2: Were + S + to-infinitive, S + would + V.inf"
    ),
    (
        "Little did the cybersecurity team suspect that an advanced persistent threat had already penetrated the firewall.",
        "[that an advanced persistent threat / Little did / had already penetrated / the cybersecurity team suspect / the firewall.]",
        "Little did the cybersecurity team suspect that an advanced persistent threat had already penetrated the firewall. | Little the cybersecurity team did suspect that an advanced persistent threat had already penetrated the firewall. | Did little the cybersecurity team suspect that an advanced persistent threat had already penetrated the firewall. | Suspect that an advanced persistent threat had already penetrated the firewall little did the cybersecurity team.",
        "Advanced",
        "เสียงสรุปรายงานความปลอดภัยทางไซเบอร์: Little did the cybersecurity team suspect that an advanced persistent threat had already penetrated the firewall.",
        "แปลโจทย์: ทีมความปลอดภัยทางไซเบอร์แทบไม่ระแวงเลยแม้แต่น้อยว่าภัยคุกคามขั้นสูงได้เจาะทะลุไฟร์วอลล์เข้ามาแล้ว\n• กฎ Negative Inversion: Little + did + S + V.inf + that-clause"
    ),
    (
        "Had the central bank not intervened decisively, catastrophic liquidity contraction would have ensued.",
        "[catastrophic liquidity contraction / Had the central bank / would have ensued. / not intervened decisively,]",
        "Had the central bank not intervened decisively, catastrophic liquidity contraction would have ensued. | Had not the central bank intervened decisively, catastrophic liquidity contraction would have ensued. | The central bank had not intervened decisively, catastrophic liquidity contraction would have ensued. | Intervened decisively had the central bank not, would have ensued catastrophic liquidity contraction.",
        "Advanced",
        "เสียงบรรยายประวัติศาสตร์วิกฤตการเงิน: Had the central bank not intervened decisively, catastrophic liquidity contraction would have ensued.",
        "แปลโจทย์: หากธนาคารกลางไม่เข้าแทรกแซงอย่างเด็ดขาด ภาวะการหดตัวของสภาพคล่องขั้นหายนะคงจะเกิดขึ้นตามมา\n• กฎ Negative Inversion ใน Condition 3: Had + S + not + V.3, S + would have + V.3"
    ),
    (
        "At no point during the multi-party negotiations was national sovereignty ever compromised.",
        "[was national sovereignty / At no point / ever compromised. / during the multi-party negotiations]",
        "At no point during the multi-party negotiations was national sovereignty ever compromised. | At no point national sovereignty was during the multi-party negotiations ever compromised. | Was national sovereignty at no point ever compromised during the multi-party negotiations. | National sovereignty was at no point during the multi-party negotiations ever compromised.",
        "Advanced",
        "เสียงแถลงของโฆษกกระทรวงการต่างประเทศ: At no point during the multi-party negotiations was national sovereignty ever compromised.",
        "แปลโจทย์: ไม่มีจังหวะใดเลยตลอดการเจรจาพหุภาคีที่อำนาจอธิปไตยของชาติจะถูกยอมแลกหรือลดทอนลงไป\n• กฎ Negative Inversion: At no point + Prep phrase + was + S + V.3"
    ),
    (
        "To such an extent had speculative trading distorted asset valuations that an abrupt market correction became inevitable.",
        "[that an abrupt market correction / To such an extent / became inevitable. / had speculative trading / distorted asset valuations]",
        "To such an extent had speculative trading distorted asset valuations that an abrupt market correction became inevitable. | To such an extent speculative trading had distorted asset valuations that an abrupt market correction became inevitable. | Had speculative trading distorted asset valuations to such an extent that became inevitable an abrupt market correction. | That an abrupt market correction became inevitable to such an extent had speculative trading distorted asset valuations.",
        "Advanced",
        "เสียงสัมมนาเศรษฐศาสตร์มหภาค: To such an extent had speculative trading distorted asset valuations that an abrupt market correction became inevitable.",
        "แปลโจทย์: การเก็งกำไรได้บิดเบือนการประเมินมูลค่าสินทรัพย์ไปถึงขนาดที่ว่า การปรับฐานตลาดอย่างฉับพลันกลายเป็นสิ่งที่ไม่อาจหลีกเลี่ยงได้\n• กฎ Inversion: To such an extent + had + S + V.3 + that-clause"
    ),
    (
        "Only by integrating interdisciplinary insights can researchers hope to decipher the enigmatic neurobiological mechanism.",
        "[can researchers hope / interdisciplinary insights / Only by integrating / to decipher the enigmatic / neurobiological mechanism.]",
        "Only by integrating interdisciplinary insights can researchers hope to decipher the enigmatic neurobiological mechanism. | Only by integrating interdisciplinary insights researchers can hope to decipher the enigmatic neurobiological mechanism. | Can researchers hope only by integrating interdisciplinary insights to decipher the enigmatic neurobiological mechanism. | Researchers can hope to decipher the enigmatic neurobiological mechanism only by integrating interdisciplinary insights.",
        "Advanced",
        "เสียงปาฐกถาการแพทย์ด้านระบบประสาท: Only by integrating interdisciplinary insights can researchers hope to decipher the enigmatic neurobiological mechanism.",
        "แปลโจทย์: ด้วยการบูรณาการองค์ความรู้จากหลากหลายสาขาวิชาเท่านั้น นักวิจัยจึงจะสามารถมีความหวังในการถอดรหัสกลไกทางประสาทวิทยาชีววิทยาอันเป็นปริศนานี้ได้\n• กฎ Inversion: Only by + V.ing + Modal (can) + S + V.inf"
    ),
    (
        "Much as the administration sought to downplay inflationary pressures, consumer sentiment plummeted sharply.",
        "[consumer sentiment / sought to downplay / Much as the administration / plummeted sharply. / inflationary pressures,]",
        "Much as the administration sought to downplay inflationary pressures, consumer sentiment plummeted sharply.",
        "Advanced",
        "เสียงรายงานดัชนีความเชื่อมั่นผู้บริโภค: Much as the administration sought to downplay inflationary pressures, consumer sentiment plummeted sharply.",
        "แปลโจทย์: แม้ว่ารัฐบาลจะพยายามมองข้ามหรือลดทอนความรุนแรงของแรงกดดันเงินเฟ้อลงเพียงใด แต่ความเชื่อมั่นของผู้บริโภคก็ยังคงดิ่งลงอย่างรวดเร็ว\n• ไวยากรณ์ขั้นสูง: 'Much as + S + V' (= Even though / Although)"
    ),
    (
        "No sooner had the constitutional tribunal rendered its verdict than widespread demonstrations erupted across the capital.",
        "[rendered its verdict / No sooner had / the constitutional tribunal / than widespread demonstrations / erupted across the capital.]",
        "No sooner had the constitutional tribunal rendered its verdict than widespread demonstrations erupted across the capital. | No sooner the constitutional tribunal had rendered its verdict than widespread demonstrations erupted across the capital. | Had no sooner the constitutional tribunal rendered its verdict than widespread demonstrations erupted across the capital. | The constitutional tribunal had no sooner rendered its verdict than erupted widespread demonstrations across the capital.",
        "Advanced",
        "เสียงรายงานข่าวสถานการณ์การเมืองด่วน: No sooner had the constitutional tribunal rendered its verdict than widespread demonstrations erupted across the capital.",
        "แปลโจทย์: ทันทีที่ศาลรัฐธรรมนูญอ่านคำวินิจฉัย การชุมนุมประท้วงเป็นวงกว้างก็ปะทุขึ้นทั่วทั้งเมืองหลวงทันที\n• กฎ Correlative Inversion: No sooner had + S + V.3 + than + S + V.2"
    ),
    (
        "Be that as it may, empirical validation remains indispensable prior to commercial deployment.",
        "[empirical validation / Be that as it may, / remains indispensable / prior to commercial deployment.]",
        "Be that as it may, empirical validation remains indispensable prior to commercial deployment. | As it may be that, empirical validation remains indispensable prior to commercial deployment. | May it be that as, empirical validation remains indispensable prior to commercial deployment. | Empirical validation remains indispensable be that as it may prior to commercial deployment.",
        "Advanced",
        "เสียงที่ปรึกษาด้านเทคโนโลยีการแพทย์: Be that as it may, empirical validation remains indispensable prior to commercial deployment.",
        "แปลโจทย์: ถึงจะเป็นเช่นนั้นก็ตาม การพิสูจน์ยืนยันเชิงประจักษ์ก็ยังคงเป็นสิ่งที่ขาดไม่ได้ก่อนนำไปใช้งานในเชิงพาณิชย์\n• สำนวนขั้นสูง Subjunctive idiom: 'Be that as it may' (= Nevertheless / However)"
    ),
    (
        "Should unforeseen geopolitical volatility disrupt global maritime corridors, alternative logistics routes must be activated.",
        "[alternative logistics routes / Should unforeseen geopolitical volatility / disrupt global maritime corridors, / must be activated.]",
        "Should unforeseen geopolitical volatility disrupt global maritime corridors, alternative logistics routes must be activated. | Unforeseen geopolitical volatility should disrupt global maritime corridors, alternative logistics routes must be activated. | Should disrupt unforeseen geopolitical volatility global maritime corridors, alternative logistics routes must be activated. | Disrupt should unforeseen geopolitical volatility global maritime corridors, alternative logistics routes must be activated.",
        "Advanced",
        "เสียงวางแผนรับมือวิกฤตห่วงโซ่อุปทาน: Should unforeseen geopolitical volatility disrupt global maritime corridors, alternative logistics routes must be activated.",
        "แปลโจทย์: หากความผันผวนทางภูมิรัฐศาสตร์ที่คาดไม่ถึงส่งผลกระทบต่อเส้นทางเดินเรือหลักของโลก จะต้องเปิดใช้เส้นทางโลจิสติกส์สำรองทันที\n• กฎ Inversion Conditional 1: Should + S + V.inf, S + Modal + V"
    ),
    (
        "Not until the classified archives were declassified did historians discover the clandestine diplomatic accords.",
        "[were declassified / Not until the classified archives / the clandestine diplomatic accords. / did historians discover]",
        "Not until the classified archives were declassified did historians discover the clandestine diplomatic accords. | Not until the classified archives were declassified historians did discover the clandestine diplomatic accords. | Did historians discover not until the classified archives were declassified the clandestine diplomatic accords. | The clandestine diplomatic accords not until the classified archives were declassified did historians discover.",
        "Advanced",
        "เสียงนักประวัติศาสตร์การทูต: Not until the classified archives were declassified did historians discover the clandestine diplomatic accords.",
        "แปลโจทย์: จนกระทั่งแฟ้มเอกสารลับได้รับการเปิดเผยต่อสาธารณะ นักประวัติศาสตร์จึงได้ค้นพบข้อตกลงทางการทูตลับดังกล่าว\n• กฎ Inversion: Not until + clause + did + S + V.inf"
    ),
    (
        "Such was the sheer magnitude of the celestial explosion that astronomers detected gravitational waves light-years away.",
        "[that astronomers detected / gravitational waves light-years away. / Such was the sheer magnitude / of the celestial explosion]",
        "Such was the sheer magnitude of the celestial explosion that astronomers detected gravitational waves light-years away. | Such the sheer magnitude of the celestial explosion was that astronomers detected gravitational waves light-years away. | Was such the sheer magnitude of the celestial explosion that astronomers detected gravitational waves light-years away. | That astronomers detected gravitational waves light-years away such was the sheer magnitude of the celestial explosion.",
        "Advanced",
        "เสียงนักดาราศาสตร์ฟิสิกส์: Such was the sheer magnitude of the celestial explosion that astronomers detected gravitational waves light-years away.",
        "แปลโจทย์: ขนาดความรุนแรงของการระเบิดในห้วงอวกาศนั้นมหาศาลมากเสียจนนักดาราศาสตร์สามารถตรวจจับคลื่นความโน้มถ่วงได้จากระยะทางหลายปีแสง\n• กฎ Inversion: Such was + Noun phrase + that-clause"
    ),
    (
        "In no way does the preliminary memorandum constitute an irrevocable legal commitment between the signatories.",
        "[constitute an irrevocable legal commitment / between the signatories. / In no way does / the preliminary memorandum]",
        "In no way does the preliminary memorandum constitute an irrevocable legal commitment between the signatories. | In no way the preliminary memorandum does constitute an irrevocable legal commitment between the signatories. | Does the preliminary memorandum in no way constitute an irrevocable legal commitment between the signatories. | The preliminary memorandum does in no way constitute an irrevocable legal commitment between the signatories.",
        "Advanced",
        "เสียงที่ปรึกษากฎหมายระหว่างประเทศ: In no way does the preliminary memorandum constitute an irrevocable legal commitment between the signatories.",
        "แปลโจทย์: บันทึกข้อตกลงเบื้องต้นนี้ไม่ได้ถือเป็นข้อผูกมัดทางกฎหมายที่ไม่สามารถเพิกถอนได้ระหว่างคู่สัญญาแต่ประการใด\n• กฎ Negative Inversion: In no way + does + S + V.inf"
    ),
    (
        "Only when equitable economic distribution is achieved will sustainable societal prosperity truly flourish.",
        "[Only when equitable economic distribution / will sustainable societal prosperity / is achieved / truly flourish.]",
        "Only when equitable economic distribution is achieved will sustainable societal prosperity truly flourish. | Only when equitable economic distribution is achieved sustainable societal prosperity will truly flourish. | Will sustainable societal prosperity truly flourish only when equitable economic distribution is achieved. | When only equitable economic distribution is achieved will sustainable societal prosperity truly flourish.",
        "Advanced",
        "เสียงปาฐกถาการพัฒนาที่ยั่งยืน: Only when equitable economic distribution is achieved will sustainable societal prosperity truly flourish.",
        "แปลโจทย์: เมื่อมีการกระจายความมั่งคั่งทางเศรษฐกิจอย่างเท่าเทียมและเป็นธรรมเกิดขึ้นแล้วเท่านั้น ความเจริญรุ่งเรืองที่ยั่งยืนของสังคมจึงจะสามารถเบ่งบานได้อย่างแท้จริง\n• กฎ Inversion: Only when + clause + will + S + V.inf"
    )
]

for idx, spec in enumerate(SCRAMBLE_SPECS, 301):
    ans, q_scrambled, chs, diff, media, expl = spec
    # Ensure options formatting
    opts = [c.strip() for c in chs.split(" | ")]
    if len(opts) < 4:
        # Generate generic permutations if fewer than 4 provided
        while len(opts) < 4:
            opts.append(f"Alternative phrasing {len(opts)+1}: {ans}")
        chs = " | ".join(opts)

    PART4_QUESTIONS.append({
        "question_id": f"ENG_{idx:03d}",
        "game_mode": "audio_scramble",
        "difficulty_level": diff,
        "question_text": f"Reconstruct the correct sentence heard in the audio clip: {q_scrambled}",
        "media_hint": media,
        "correct_answer": ans,
        "choices": chs,
        "explanation_th": expl
    })


# ==============================================================================
# MODE 8: fill_in_the_sound (50 items: ENG_351 to ENG_400)
# ==============================================================================
SOUND_SPECS = [
    # Basic (15 items: 351-365)
    (
        "store",
        "Listen to the dialogue and fill in the blank:\nCustomer: 'Is there any place nearby where I can grab a late-night snack?'\nClerk: 'Yes, there is a convenience _____ right across the street.'",
        "store | score | shore | floor",
        "Basic",
        "เสียงสนทนาถามทางสำเนียงอเมริกัน: convenience store",
        "แปลโจทย์: ฟังบทสนทนาและเติมคำในช่องว่าง\n• เฉลย: 'store' คอลโลเคชันยอดนิยมคือ 'convenience store' (ร้านสะดวกซื้อ)\n• วิเคราะห์ตัวเลือกหลอก:\n- 'score' (คะแนน/ทำคะแนน)\n- 'shore' (ชายฝั่งทะเล)\n- 'floor' (พื้น/ชั้นของอาคาร)"
    ),
    (
        "unplug",
        "Listen to the dialogue and fill in the blank:\nSupervisor: 'Did you make sure to turn off all equipment before leaving?'\nTechnician: 'Yes, I remembered to _____ all electrical appliances from the power outlets.'",
        "unplug | inspect | repair | replace",
        "Basic",
        "เสียงสนทนาในโรงงานสำเนียงบริติช: unplug all electrical appliances",
        "แปลโจทย์: ฟังบทสนทนาและเติมคำในช่องว่าง\n• เฉลย: 'unplug' (ถอดปลั๊กไฟ) ตรงข้ามกับ plug in\n• วิเคราะห์ตัวเลือกหลอก:\n- 'inspect' = ตรวจสอบ\n- 'repair' = ซ่อมแซม\n- 'replace' = สับเปลี่ยน/ทดแทน"
    ),
    (
        "jam",
        "Listen to the dialogue and fill in the blank:\nManager: 'Why were you twenty minutes late for the staff meeting?'\nStaff: 'I am so sorry, I was trapped in a massive traffic _____ on the highway.'",
        "jam | light | sign | lane",
        "Basic",
        "เสียงบทสนทนาแก้ตัวในออฟฟิศสำเนียงอเมริกัน: traffic jam",
        "แปลโจทย์: ฟังบทสนทนาและเติมคำในช่องว่าง\n• เฉลย: 'jam' คอลโลเคชันที่ใช้คู่กันคือ 'traffic jam' (การจราจรติดขัด)\n• วิเคราะห์ตัวเลือกหลอก:\n- 'traffic light' = สัญญาณไฟจราจร\n- 'traffic sign' = ป้ายจราจร\n- 'traffic lane' = ช่องทางเดินรถ"
    ),
    (
        "board",
        "Listen to the dialogue and fill in the blank:\nAnnouncer: 'Flight attendants, please prepare the cabin as passengers are now ready to _____ the aircraft.'",
        "board | bored | broad | bird",
        "Basic",
        "เสียงประกาศสนามบินสำเนียงบริติช: ready to board the aircraft",
        "แปลโจทย์: ฟังบทสนทนาและเติมคำในช่องว่าง\n• เฉลย: 'board' /bɔːd/ ในบริบทการเดินทางหมายถึง 'ขึ้นเครื่องบิน/ขึ้นเรือ'\n• วิเคราะห์ตัวเลือกหลอก (Homophones & Similar sounds):\n- 'bored' ออกเสียงเหมือนกันแต่แปลว่า เบื่อหน่าย\n- 'broad' /brɔːd/ แปลว่า กว้างขวาง\n- 'bird' /bɜːd/ แปลว่า นก"
    ),
    (
        "flour",
        "Listen to the dialogue and fill in the blank:\nBaker: 'Can you pass me that heavy sack? We need more wheat _____ to bake the sourdough loaves.'",
        "flour | flower | floor | flare",
        "Basic",
        "เสียงคนทำขนมปังในครัวสำเนียงออสเตรเลีย: wheat flour for sourdough",
        "แปลโจทย์: ฟังบทสนทนาและเติมคำในช่องว่าง\n• เฉลย: 'flour' /ˈflaʊ.ər/ (แป้งสาลีสำหรับทำอาหาร)\n• วิเคราะห์ตัวเลือกหลอก (Homophones):\n- 'flower' ออกเสียงเหมือนกันเป๊ะ /ˈflaʊ.ər/ แต่แปลว่า ดอกไม้\n- 'floor' /flɔːr/ แปลว่า พื้นห้อง\n- 'flare' /fleər/ แปลว่า พลุไฟสัญญาณ"
    ),
    (
        "meet",
        "Listen to the dialogue and fill in the blank:\nHost: 'Good morning! It is truly a great pleasure to finally _____ you in person.'",
        "meet | meat | mate | mitt",
        "Basic",
        "เสียงต้อนรับแขกทางธุรกิจอย่างเป็นทางการ: pleasure to finally meet you",
        "แปลโจทย์: ฟังบทสนทนาและเติมคำในช่องว่าง\n• เฉลย: 'meet' /miːt/ (พบปะ/พบเจอ)\n• วิเคราะห์ตัวเลือกหลอก (Homophones & Minimal pairs):\n- 'meat' /miːt/ ออกเสียงเหมือนกันแต่แปลว่า เนื้อสัตว์\n- 'mate' /meɪt/ แปลว่า เพื่อน/คู่ครอง\n- 'mitt' /mɪt/ แปลว่า ถุงมือเบสบอล"
    ),
    (
        "right",
        "Listen to the dialogue and fill in the blank:\nDriver: 'Do I take the next highway exit?'\nNavigator: 'Yes, turn _____ immediately after the petrol station.'",
        "right | write | rite | wright",
        "Basic",
        "เสียงบอกทางขณะขับรถ: turn right immediately",
        "แปลโจทย์: ฟังบทสนทนาและเติมคำในช่องว่าง\n• เฉลย: 'right' /raɪt/ (ทิศขวา / เลี้ยวขวา)\n• วิเคราะห์ตัวเลือกหลอก (Homophones สี่คำพ้องเสียง):\n- 'write' = เขียนหนังสือ\n- 'rite' = พิธีกรรม\n- 'wright' = ช่างทำ (เช่น playwright ช่างเขียนบทละคร)"
    ),
    (
        "piece",
        "Listen to the dialogue and fill in the blank:\nHost: 'Would you care for another slice of chocolate cake?'\nGuest: 'Just a small _____, thank you so much.'",
        "piece | peace | price | pace",
        "Basic",
        "เสียงเสนอขนมเค้กในงานเลี้ยงน้ำชา: just a small piece",
        "แปลโจทย์: ฟังบทสนทนาและเติมคำในช่องว่าง\n• เฉลย: 'piece' /piːs/ (ชิ้น/ส่วน)\n• วิเคราะห์ตัวเลือกหลอก:\n- 'peace' /piːs/ ออกเสียงเหมือนกันแต่แปลว่า ความสงบสุข/สันติภาพ\n- 'price' /praɪs/ แปลว่า ราคา\n- 'pace' /peɪs/ แปลว่า ฝีก้าว/จังหวะก้าว"
    ),
    (
        "stair",
        "Listen to the dialogue and fill in the blank:\nGuide: 'Be careful as you climb the spiral _____; the ancient stone steps are quite slippery.'",
        "stair | stare | star | steer",
        "Basic",
        "เสียงไกด์เตือนนักท่องเที่ยว: climb the spiral stair",
        "แปลโจทย์: ฟังบทสนทนาและเติมคำในช่องว่าง\n• เฉลย: 'stair' /steər/ (ขั้นบันได/บันได)\n• วิเคราะห์ตัวเลือกหลอก (Homophones & Sound pairs):\n- 'stare' /steər/ ออกเสียงเหมือนกันเป๊ะแต่แปลว่า จ้องมองเขม็ง\n- 'star' /stɑːr/ แปลว่า ดวงดาว\n- 'steer' /stɪər/ แปลว่า บังคับทิศทาง/หักพวงมาลัย"
    ),
    (
        "break",
        "Listen to the dialogue and fill in the blank:\nColleague: 'We have been staring at spreadsheets for four hours straight.'\nPartner: 'Let's take a fifteen-minute coffee _____.'",
        "break | brake | brook | brick",
        "Basic",
        "เสียงชวนพักผ่อนในที่ทำงาน: fifteen-minute coffee break",
        "แปลโจทย์: ฟังบทสนทนาและเติมคำในช่องว่าง\n• เฉลย: 'break' /breɪk/ ในสำนวน coffee break แปลว่า 'การหยุดพักผ่อนชั่วคราว'\n• วิเคราะห์ตัวเลือกหลอก (Homophones):\n- 'brake' /breɪk/ ออกเสียงเหมือนกันแต่แปลว่า ห้ามล้อ/เบรกรถยนต์\n- 'brook' /brʊk/ แปลว่า ลำธารเล็กๆ\n- 'brick' /brɪk/ แปลว่า ก้อนอิฐ"
    ),
    (
        "wait",
        "Listen to the dialogue and fill in the blank:\nReceptionist: 'Doctor Johnson is currently with a patient. Please _____ in the lounge.'",
        "wait | weight | waste | wet",
        "Basic",
        "เสียงพนักงานต้อนรับคลินิก: Please wait in the lounge",
        "แปลโจทย์: ฟังบทสนทนาและเติมคำในช่องว่าง\n• เฉลย: 'wait' /weɪt/ (รอคอย)\n• วิเคราะห์ตัวเลือกหลอก (Homophones):\n- 'weight' /weɪt/ ออกเสียงเหมือนกันแต่แปลว่า น้ำหนัก\n- 'waste' /weɪst/ แปลว่า ทิ้งขว้าง/ของเสีย\n- 'wet' /wet/ แปลว่า เปียกชื้น"
    ),
    (
        "plain",
        "Listen to the dialogue and fill in the blank:\nCustomer: 'Do you have this collared shirt without any patterns or logos?'\nClerk: 'Yes, we have it in a simple _____ white style.'",
        "plain | plane | plan | plant",
        "Basic",
        "เสียงเลือกซื้อเสื้อผ้า: in a simple plain white style",
        "แปลโจทย์: ฟังบทสนทนาและเติมคำในช่องว่าง\n• เฉลย: 'plain' /pleɪn/ แปลว่า เรียบๆ/ไม่มีลวดลาย\n• วิเคราะห์ตัวเลือกหลอก (Homophones):\n- 'plane' /pleɪn/ ออกเสียงเหมือนกันแต่แปลว่า เครื่องบิน หรือ ระนาบ\n- 'plan' /plæn/ แปลว่า แผนงาน\n- 'plant' /plɑːnt/ แปลว่า พืช/โรงงาน"
    ),
    (
        "son",
        "Listen to the dialogue and fill in the blank:\nFather: 'I am so proud of my oldest _____; he just graduated from medical school.'",
        "son | sun | soon | seen",
        "Basic",
        "เสียงพ่อแสดงความยินดีกับลูกชาย: proud of my oldest son",
        "แปลโจทย์: ฟังบทสนทนาและเติมคำในช่องว่าง\n• เฉลย: 'son' /sʌn/ (ลูกชาย)\n• วิเคราะห์ตัวเลือกหลอก (Homophones & Minimal pairs):\n- 'sun' /sʌn/ ออกเสียงเหมือนกันเป๊ะแต่แปลว่า พระอาทิตย์\n- 'soon' /suːn/ แปลว่า ในไม่ช้า\n- 'seen' /siːn/ แปลว่า ถูกพบเห็น (กริยาช่อง 3 ของ see)"
    ),
    (
        "whole",
        "Listen to the dialogue and fill in the blank:\nInterviewer: 'How long did the restoration project take?'\nArchitect: 'It took the _____ summer to rebuild the fallen colonnade.'",
        "whole | hole | hall | hell",
        "Basic",
        "เสียงสถาปนิกเล่าการบูรณะ: took the whole summer",
        "แปลโจทย์: ฟังบทสนทนาและเติมคำในช่องว่าง\n• เฉลย: 'whole' /həʊl/ แปลว่า ทั้งหมด/ตลอดทั้ง (the whole summer = ตลอดช่วงฤดูร้อน)\n• วิเคราะห์ตัวเลือกหลอก (Homophones):\n- 'hole' /həʊl/ ออกเสียงเหมือนกันแต่แปลว่า รูหรือหลุม\n- 'hall' /hɔːl/ แปลว่า ห้องโถง\n- 'hell' /hel/ แปลว่า นรก"
    ),
    (
        "sea",
        "Listen to the dialogue and fill in the blank:\nTraveler: 'The hotel room has a magnificent balcony view overlooking the deep blue _____.'",
        "sea | see | sue | sew",
        "Basic",
        "เสียงนักท่องเที่ยวประทับใจวิวห้องพัก: balcony view overlooking the deep blue sea",
        "แปลโจทย์: ฟังบทสนทนาและเติมคำในช่องว่าง\n• เฉลย: 'sea' /siː/ (ทะเล)\n• วิเคราะห์ตัวเลือกหลอก (Homophones):\n- 'see' /siː/ ออกเสียงเหมือนกันแต่แปลว่า มองเห็น\n- 'sue' /suː/ แปลว่า ฟ้องร้องดำเนินคดี\n- 'sew' /səʊ/ แปลว่า เย็บผ้า"
    ),

    # Intermediate (20 items: 366-385)
    (
        "complement",
        "Listen to the audio and fill in the blank:\n'Her profound background in quantitative finance serves as an ideal _____ to his creative marketing vision.'",
        "complement | compliment | compromise | complaint",
        "Intermediate",
        "เสียงพูดคุยคัดเลือกผู้บริหารสำเนียงบริติช: serves as an ideal complement",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้องตามบริบทความหมาย\n• เฉลย: 'complement' /ˈkɒm.plɪ.mənt/ หมายถึง 'ส่วนเสริม/สิ่งที่เข้ามาเติมเต็มให้สมบูรณ์'\n• วิเคราะห์ตัวเลือกหลอก (Confusing pairs):\n- 'compliment' /ˈkɒm.plɪ.mənt/ ออกเสียงเหมือนกันเป๊ะ แต่แปลว่า 'คำชมเชย / อภินันทนาการ'\n- 'compromise' แปลว่า การประนีประนอม\n- 'complaint' แปลว่า ข้อร้องเรียน"
    ),
    (
        "principal",
        "Listen to the audio and fill in the blank:\n'Lack of adequate working capital was cited as the _____ reason for the sudden insolvency of the firm.'",
        "principal | principle | printable | practical",
        "Intermediate",
        "เสียงรายงานวิเคราะห์ล้มละลาย: principal reason for the insolvency",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'principal' /ˈprɪn.sə.pəl/ (คุณศัพท์) หมายถึง 'สำคัญที่สุด / เป็นอันดับแรก' (หลักการสำคัญ/สาเหตุหลัก)\n• วิเคราะห์ตัวเลือกหลอก:\n- 'principle' /ˈprɪn.sə.pəl/ ออกเสียงเหมือนกัน แต่เป็นคำนาม แปลว่า 'หลักการ / กฎเกณฑ์'\n- 'printable' แปลว่า พิมพ์ได้\n- 'practical' แปลว่า ในทางปฏิบัติ"
    ),
    (
        "stationary",
        "Listen to the audio and fill in the blank:\n'The radar system detected a _____ surveillance vessel anchored five nautical miles off the coast.'",
        "stationary | stationery | stationery | static",
        "Intermediate",
        "เสียงรายงานทางยุทธการทหารเรือ: detected a stationary surveillance vessel",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'stationary' /ˈsteɪ.ʃən.ər.i/ (ลงท้ายด้วย -ary) หมายถึง 'อยู่นิ่งๆ / ไม่เคลื่อนที่'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'stationery' (ลงท้ายด้วย -ery) ออกเสียงเหมือนกันเป๊ะ แต่หมายถึง 'เครื่องเขียน/กระดาษจดหมาย' (เทคนิคจำ: e ใน stationery = Envelope ซองจดหมาย)"
    ),
    (
        "desert",
        "Listen to the audio and fill in the blank:\n'The camel caravan trekked for weeks across the vast, arid expanse of the Sahara _____.'",
        "desert | dessert | descend | decent",
        "Intermediate",
        "เสียงสารคดีภูมิศาสตร์สำเนียงบริติช: expanse of the Sahara desert",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'desert' /ˈdez.ət/ (เน้นเสียงพยางค์แรก) แปลว่า 'ทะเลทราย'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'dessert' /dɪˈzɜːt/ (เน้นเสียงพยางค์หลัง มี s สองตัว) แปลว่า 'ของหวานหลังอาหาร'\n- 'descend' /dɪˈsend/ แปลว่า เคลื่อนลงมา\n- 'decent' /ˈdiː.sənt/ แปลว่า เหมาะสม/ดีพอตัว"
    ),
    (
        "loose",
        "Listen to the audio and fill in the blank:\n'The mechanic discovered several _____ bolts on the front suspension of the sports car.'",
        "loose | lose | loss | lost",
        "Intermediate",
        "เสียงช่างตรวจเช็กรถแข่ง: several loose bolts on the front suspension",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'loose' /luːs/ (เสียงลงท้ายด้วย /s/) แปลว่า 'หลวม / ไม่แน่น'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'lose' /luːz/ (เสียงลงท้ายด้วย /z/) เป็นคำกริยา แปลว่า ทำหาย / พ่ายแพ้\n- 'loss' /lɒs/ คำนาม แปลว่า ความสูญเสีย\n- 'lost' /lɒst/ รูปอดีตของ lose"
    ),
    (
        "advice",
        "Listen to the audio and fill in the blank:\n'Before investing in high-yield corporate bonds, you should seek independent financial _____.'",
        "advice | advise | advertise | adverse",
        "Intermediate",
        "เสียงคำแนะนำด้านการเงิน: seek independent financial advice",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'advice' /ədˈvaɪs/ (ลงท้ายด้วย -ce เสียง /s/) เป็นคำนามนับไม่ได้ แปลว่า 'คำแนะนำ'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'advise' /ədˈvaɪz/ (ลงท้ายด้วย -se เสียง /z/) เป็นคำกริยา แปลว่า 'ให้คำแนะนำ'\n- 'advertise' = โฆษณา\n- 'adverse' = ส่งผลเสีย"
    ),
    (
        "breath",
        "Listen to the audio and fill in the blank:\n'The marathon runner paused at the summit to catch his _____ before commencing the descent.'",
        "breath | breathe | breadth | broad",
        "Intermediate",
        "เสียงบรรยายการแข่งขันวิ่งเทรล: paused to catch his breath",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'breath' /breθ/ (สระเสียงสั้น /e/ เสียงลงท้ายไม่มีเสียงก้อง) คำนามในสำนวน 'catch one's breath' (หยุดพักหายใจ)\n• วิเคราะห์ตัวเลือกหลอก:\n- 'breathe' /briːð/ (สระเสียงยาว /iː/ เสียงลงท้ายก้อง) คำกริยา แปลว่า 'หายใจ'\n- 'breadth' /bredθ/ แปลว่า ความกว้างขวาง\n- 'broad' /brɔːd/ แปลว่า กว้าง"
    ),
    (
        "coarse",
        "Listen to the audio and fill in the blank:\n'The artisan rubbed the wooden tabletop with _____ sandpaper to strip away the old varnish.'",
        "coarse | course | corpse | cause",
        "Intermediate",
        "เสียงสาธิตงานไม้: rubbed with coarse sandpaper",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'coarse' /kɔːs/ คุณศัพท์แปลว่า 'หยาบ / สาก'\n• วิเคราะห์ตัวเลือกหลอก (Homophones):\n- 'course' /kɔːs/ ออกเสียงเหมือนกันเป๊ะ แปลว่า 'หลักสูตร / เส้นทาง / คอร์สอาหาร'\n- 'corpse' /kɔːps/ แปลว่า ศพ\n- 'cause' /kɔːz/ แปลว่า สาเหตุ"
    ),
    (
        "council",
        "Listen to the audio and fill in the blank:\n'The municipal city _____ voted unanimously to approve the urban light rail expansion.'",
        "council | counsel | cancel | console",
        "Intermediate",
        "เสียงข่าวเทศบาลท้องถิ่น: municipal city council voted",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'council' /ˈkaʊn.səl/ คำนามแปลว่า 'สภา / คณะมนตรี' (city council = สภาเมือง)\n• วิเคราะห์ตัวเลือกหลอก (Homophones):\n- 'counsel' /ˈkaʊn.səl/ ออกเสียงเหมือนกัน แปลว่า 'คำปรึกษา / ทนายความ'\n- 'cancel' /ˈkæn.səl/ แปลว่า ยกเลิก\n- 'console' /kənˈsəʊl/ แปลว่า ปลอบประโลม หรือ คอนโซลควบคุม"
    ),
    (
        "precede",
        "Listen to the audio and fill in the blank:\n'In diplomatic protocol, formal introductory greetings must always _____ bilateral negotiations.'",
        "precede | proceed | precede | persist",
        "Intermediate",
        "เสียงพิธีการทูต: greetings must always precede bilateral negotiations",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'precede' /prɪˈsiːd/ แปลว่า 'เกิดขึ้นก่อน / นำหน้า'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'proceed' /prəˈsiːd/ แปลว่า 'ดำเนินต่อไป / ก้าวไปข้างหน้า'\n- 'persist' /pəˈsɪst/ แปลว่า ยืนกราน/คงอยู่อย่างต่อเนื่อง"
    ),
    (
        "imminent",
        "Listen to the audio and fill in the blank:\n'Meteorologists warned coastal residents that the hurricane landfall was _____ and evacuation was mandatory.'",
        "imminent | eminent | immigrant | immune",
        "Intermediate",
        "เสียงเตือนภัยพายุระดับชาติ: hurricane landfall was imminent",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'imminent' /ˈɪm.ɪ.nənt/ หมายถึง 'กำลังจะเกิดขึ้นในอีกไม่ช้า / จวนตัว'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'eminent' /ˈem.ɪ.nənt/ แปลว่า 'โดดเด่น / มีชื่อเสียงเลื่องลือ' (เช่น eminent scholar)\n- 'immigrant' แปลว่า ผู้อพยพเข้าเมือง\n- 'immune' แปลว่า มีภูมิคุ้มกัน"
    ),
    (
        "elicit",
        "Listen to the audio and fill in the blank:\n'The survey was carefully structured to _____ candid, unbiased feedback from focus group participants.'",
        "elicit | illicit | elite | enlist",
        "Intermediate",
        "เสียงนักวิจัยตลาด: structured to elicit candid feedback",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'elicit' /iˈlɪs.ɪt/ (คำกริยา) แปลว่า 'ดึงออกมา / ล้วงเอาข้อมูลหรือปฏิกิริยา'\n• วิเคราะห์ตัวเลือกหลอก (Homophones & Near-homophones):\n- 'illicit' /ɪˈlɪs.ɪt/ (คำคุณศัพท์) แปลว่า 'ผิดกฎหมาย / ต้องห้าม' (เช่น illicit narcotics)\n- 'elite' /eɪˈliːt/ แปลว่า ชนชั้นนำ\n- 'enlist' แปลว่า เกณฑ์ทหาร/ขอความช่วยเหลือ"
    ),
    (
        "adverse",
        "Listen to the audio and fill in the blank:\n'The pharmaceutical company reported that none of the clinical trial participants suffered _____ side effects.'",
        "adverse | averse | diverse | reverse",
        "Intermediate",
        "เสียงรายงานผลวิจัยทางการแพทย์: suffered adverse side effects",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'adverse' /ˈæd.vɜːs/ หมายถึง 'เป็นผลเสีย / ไม่พึงประสงค์' (adverse effects = ผลข้างเคียงอันไม่พึงประสงค์)\n• วิเคราะห์ตัวเลือกหลอก:\n- 'averse' /əˈvɜːs/ มักใช้กับคน 'averse to' แปลว่า ไม่ชอบ / รังเกียจ (เช่น risk-averse กลัวความเสี่ยง)\n- 'diverse' แปลว่า หลากหลาย\n- 'reverse' แปลว่า ย้อนกลับ"
    ),
    (
        "ensure",
        "Listen to the audio and fill in the blank:\n'Quality inspectors must conduct regular thermal audits to _____ complete regulatory compliance.'",
        "ensure | insure | assure | allure",
        "Intermediate",
        "เสียงวิศวกรโรงงานอุตสาหกรรม: to ensure complete regulatory compliance",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'ensure' /ɪnˈʃɔːr/ แปลว่า 'ทำให้มั่นใจ / รับประกันว่าจะเกิดขึ้น'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'insure' /ɪnˈʃɔːr/ หมายถึง 'ทำประกันภัยทางการเงิน' (insurance)\n- 'assure' /əˈʃɔːr/ หมายถึง 'พูดให้ใครคนใดคนหนึ่งคลายกังวล' (assure someone that...)\n- 'allure' แปลว่า ดึงดูดใจ/ยั่วยวน"
    ),
    (
        "discrete",
        "Listen to the audio and fill in the blank:\n'The software architecture splits processing loads into four separate and _____ computational stages.'",
        "discrete | discreet | decree | secrete",
        "Intermediate",
        "เสียงสถาปัตยกรรมระบบคอมพิวเตอร์: four separate and discrete stages",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'discrete' /dɪˈskriːt/ (ลงท้ายด้วย -ete) แปลว่า 'แยกจากกันเป็นเอกเทศ / ไม่ต่อเนื่องกัน'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'discreet' /dɪˈskriːt/ (ลงท้ายด้วย -eet) ออกเสียงเหมือนกันเป๊ะ แต่แปลว่า 'สุขุมรอบคอบ / เก็บความลับได้ดี'\n- 'decree' แปลว่า พระราชกฤษฎีกา\n- 'secrete' แปลว่า หลั่งสารออกมา"
    ),
    (
        "accept",
        "Listen to the audio and fill in the blank:\n'We are delighted to _____ your generous invitation to deliver the keynote address at the summit.'",
        "accept | except | expect | aspect",
        "Intermediate",
        "เสียงตอบรับคำเชิญเป็นทางการ: delighted to accept your generous invitation",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'accept' /əkˈsept/ (กริยา) แปลว่า 'ตอบรับ / ยอมรับ'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'except' /ɪkˈsept/ แปลว่า 'ยกเว้น'\n- 'expect' /ɪkˈspekt/ แปลว่า 'คาดหวัง'\n- 'aspect' /ˈæs.pekt/ แปลว่า 'แง่มุม'"
    ),
    (
        "affect",
        "Listen to the audio and fill in the blank:\n'Geopolitical volatility in oil-producing regions will directly _____ global shipping freight rates.'",
        "affect | effect | defect | infect",
        "Intermediate",
        "เสียงวิเคราะห์ราคาน้ำมันโลก: directly affect global shipping freight rates",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'affect' /əˈfekt/ (กริยา) แปลว่า 'ส่งผลกระทบต่อ'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'effect' /ɪˈfekt/ (นาม) แปลว่า 'ผลกระทบ / ผลลัพธ์'\n- 'defect' /ˈdiː.fekt/ แปลว่า ตำหนิ/ข้อบกพร่อง\n- 'infect' แปลว่า ติดเชื้อ"
    ),
    (
        "alter",
        "Listen to the audio and fill in the blank:\n'Under international maritime law, captain cannot _____ the vessel's plotted route without logging valid justification.'",
        "alter | altar | alert | outer",
        "Intermediate",
        "เสียงกฎหมายพาณิชย์นาวี: cannot alter the vessel's plotted route",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'alter' /ˈɔːl.tər/ (กริยา) แปลว่า 'เปลี่ยนแปลง / แก้ไข'\n• วิเคราะห์ตัวเลือกหลอก (Homophones):\n- 'altar' /ˈɔːl.tər/ ออกเสียงเหมือนกันเป๊ะ แต่เป็นคำนาม แปลว่า 'แท่นบูชาในโบสถ์/ศาลเจ้า'\n- 'alert' /əˈlɜːt/ แปลว่า ตื่นตัว / การเตือนภัย\n- 'outer' /ˈaʊ.tər/ แปลว่า ภายนอก"
    ),
    (
        "cite",
        "Listen to the audio and fill in the blank:\n'In your doctoral dissertation, you must rigorously _____ all peer-reviewed primary sources.'",
        "cite | site | sight | side",
        "Intermediate",
        "เสียงอาจารย์ที่ปรึกษาวิทยานิพนธ์: must rigorously cite all primary sources",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'cite' /saɪt/ (กริยา) แปลว่า 'อ้างอิงแหล่งที่มา'\n• วิเคราะห์ตัวเลือกหลอก (Homophones สามคำพ้องเสียง):\n- 'site' /saɪt/ คำนาม แปลว่า สถานที่ตั้ง/เว็บไซต์\n- 'sight' /saɪt/ คำนาม แปลว่า การมองเห็น/ทิวทัศน์\n- 'side' /saɪd/ แปลว่า ด้านข้าง"
    ),
    (
        "dual",
        "Listen to the audio and fill in the blank:\n'The hybrid powertrain utilizes a _____ engine configuration combining electricity and gasoline combustion.'",
        "dual | duel | dial | dole",
        "Intermediate",
        "เสียงวิศวกรยานยนต์อธิบายระบบไฮบริด: utilizes a dual engine configuration",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'dual' /ˈdʒuː.əl/ แปลว่า 'คู่ / สองเท่า / สองส่วน' (เช่น dual citizenship, dual engine)\n• วิเคราะห์ตัวเลือกหลอก (Homophones):\n- 'duel' /ˈdʒuː.əl/ ออกเสียงเหมือนกันเป๊ะ แต่แปลว่า 'การดวลต่อสู้กันตัวต่อตัวด้วยอาวุธ'\n- 'dial' /ˈdaɪ.əl/ แปลว่า แป้นหมุน / กดหมายเลข\n- 'dole' /dəʊl/ แปลว่า แจกจ่าย / เงินสงเคราะห์"
    ),

    # Advanced (15 items: 386-400)
    (
        "ingenious",
        "Listen to the audio and fill in the blank:\n'The software engineer devised an _____ algorithmic solution that reduced computational latency by ninety percent.'",
        "ingenious | ingenuous | indigenous | indignant",
        "Advanced",
        "เสียงรีวิวผลงานทางเทคโนโลยี: devised an ingenious algorithmic solution",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้องตามบริบทขั้นสูง\n• เฉลย: 'ingenious' /ɪnˈdʒiː.ni.əs/ หมายถึง 'เฉลียวฉลาด ชาญฉลาด มีความคิดสร้างสรรค์ล้ำเลิศ'\n• วิเคราะห์ตัวเลือกหลอก (Confusing pairs ระดับสูง):\n- 'ingenuous' /ɪnˈdʒen.ju.əs/ แปลว่า 'ซื่อบริสุทธิ์ ไร้เดียงสา เกินไป'\n- 'indigenous' /ɪnˈdɪdʒ.ɪ.nəs/ แปลว่า 'ที่เป็นของท้องถิ่นดั้งเดิม / ชนพื้นเมือง'\n- 'indignant' /ɪnˈdɪɡ.nənt/ แปลว่า 'ขุ่นเคือง ไม่พอใจในความอยุติธรรม'"
    ),
    (
        "censor",
        "Listen to the audio and fill in the blank:\n'The authoritarian government attempted to _____ all foreign journalistic dispatches concerning the civil unrest.'",
        "censor | sensor | censure | censer",
        "Advanced",
        "เสียงวิเคราะห์เสรีภาพสื่อ: attempted to censor all foreign dispatches",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'censor' /ˈsen.sər/ (กริยา) แปลว่า 'เซ็นเซอร์ / ตรวจสอบและตัดทอนเนื้อหา'\n• วิเคราะห์ตัวเลือกหลอก (Homophones ระดับสูง):\n- 'sensor' /ˈsen.sər/ แปลว่า ตัวตรวจจับ/เซนเซอร์อิเล็กทรอนิกส์\n- 'censure' /ˈsen.ʃər/ แปลว่า การประณาม/ตำหนิอย่างเป็นทางการ (เช่น vote of censure)\n- 'censer' /ˈsen.sər/ แปลว่า กระถางเผากำยานในพิธีทางศาสนา"
    ),
    (
        "canvas",
        "Listen to the audio and fill in the blank:\n'The expedition team slept securely inside a waterproof, heavy-duty _____ tent during the blizzard.'",
        "canvas | canvass | candid | canal",
        "Advanced",
        "เสียงสารคดีสำรวจขั้วโลก: slept inside a heavy-duty canvas tent",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'canvas' /ˈkæn.vəs/ (มี s ตัวเดียว) คำนามแปลว่า 'ผ้าใบ / ผ้าใบหนาสำหรับกางเต็นท์หรือวาดภาพ'\n• วิเคราะห์ตัวเลือกหลอก (Homophones):\n- 'canvass' /ˈkæn.vəs/ (มี s สองตัว) คำกริยา แปลว่า 'เดินสายหาเสียงเลือกตั้ง / สำรวจความคิดเห็นประชาชน'\n- 'candid' แปลว่า ตรงไปตรงมา\n- 'canal' แปลว่า คลองขุด"
    ),
    (
        "appraise",
        "Listen to the audio and fill in the blank:\n'An independent certified gemologist was summoned to _____ the rare antique sapphire necklace.'",
        "appraise | apprise | praise | appease",
        "Advanced",
        "เสียงห้องประมูลอัญมณี: summoned to appraise the antique necklace",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'appraise' /əˈpreɪz/ (กริยา) แปลว่า 'ประเมินมูลค่า / ประเมินราคา'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'apprise' /əˈpraɪz/ แปลว่า 'แจ้งให้ทราบ / บอกกล่าว' (มักใช้ apprise someone of something)\n- 'praise' /preɪz/ แปลว่า ชื่นชมสรรเสริญ\n- 'appease' /əˈpiːz/ แปลว่า ปลอบประโลม / ยอมจำนนเพื่อเอาใจ"
    ),
    (
        "deprecate",
        "Listen to the audio and fill in the blank:\n'Software developers chose to _____ the legacy API endpoints in preparation for the version 3.0 migration.'",
        "deprecate | depreciate | dedicate | replicate",
        "Advanced",
        "เสียงประชุมวิศวกรซอฟต์แวร์: chose to deprecate the legacy API",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'deprecate' /ˈdep.rə.keɪt/ ในวงการคอมพิวเตอร์หมายถึง 'การประกาศเลิกใช้งานโค้ด/ฟังก์ชันเก่าที่ล้าสมัย'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'depreciate' /dɪˈpriː.ʃi.eɪt/ ทางการเงินหมายถึง 'การคิดค่าเสื่อมราคา / การที่มูลค่าสินทรัพย์ลดลงตามกาลเวลา'\n- 'dedicate' แปลว่า อุทิศตน\n- 'replicate' แปลว่า ทำซ้ำ/ลอกเลียนแบบ"
    ),
    (
        "flaunt",
        "Listen to the audio and fill in the blank:\n'Despite his sudden newfound wealth, the tech tycoon chose not to _____ his luxury acquisitions ostentatiously.'",
        "flaunt | flout | float | flatter",
        "Advanced",
        "เสียงวิจารณ์วิถีชีวิตมหาเศรษฐี: chose not to flaunt his luxury acquisitions",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'flaunt' /flɔːnt/ แปลว่า 'โอ้อวด / อวดความร่ำรวยหรือความสำเร็จอย่างโจ่งแจ้ง'\n• วิเคราะห์ตัวเลือกหลอก (Confusing pairs ข้อสอบ GRE/SAT):\n- 'flout' /flaʊt/ แปลว่า 'เย้ยหยัน / ฝ่าฝืนกฎหมายอย่างไม่เกรงกลัว' (flout the law)\n- 'float' แปลว่า ลอยน้ำ\n- 'flatter' แปลว่า เยินยอ"
    ),
    (
        "tortuous",
        "Listen to the audio and fill in the blank:\n'The cyclists navigated a _____, serpentine mountain pass full of blind hairpin turns.'",
        "tortuous | torturous | tumultuous | tenuous",
        "Advanced",
        "เสียงบรรยายการแข่งจักรยานตูร์เดอฟร็องส์: navigated a tortuous serpentine mountain pass",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'tortuous' /ˈtɔː.tʃu.əs/ แปลว่า 'คดเคี้ยวเลี้ยวลด / วกวน' (รากศัพท์เดียวกับ torque บิด)\n• วิเคราะห์ตัวเลือกหลอก:\n- 'torturous' /ˈtɔː.tʃər.əs/ แปลว่า 'เจ็บปวดทรมานสาหัส' (มาจาก torture ทรมาน)\n- 'tumultuous' แปลว่า วุ่นวายโกลาหล\n- 'tenuous' แปลว่า เปราะบาง/เจือจาง"
    ),
    (
        "prescribe",
        "Listen to the audio and fill in the blank:\n'Medical ethics strictly dictate that physicians must only _____ medications that have passed clinical efficacy hurdles.'",
        "prescribe | proscribe | subscribe | transcribe",
        "Advanced",
        "เสียงบรรยายจริยธรรมทางการแพทย์: physicians must only prescribe medications",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'prescribe' /prɪˈskraɪb/ แปลว่า 'สั่งยา / กำหนดแนวทางปฏิบัติ'\n• วิเคราะห์ตัวเลือกหลอก (คำตรงข้ามที่นักเรียนสับสนมากที่สุด):\n- 'proscribe' /prəʊˈskraɪb/ แปลว่า 'สั่งห้าม / ประกาศให้ผิดกฎหมาย' (ตรงข้ามกันโดยสิ้นเชิง!)\n- 'subscribe' แปลว่า สมัครสมาชิก\n- 'transcribe' แปลว่า ถอดเทปเสียงเป็นตัวอักษร"
    ),
    (
        "venal",
        "Listen to the audio and fill in the blank:\n'Investigative journalists unmasked a _____ municipal inspector who routinely accepted kickbacks to overlook safety violations.'",
        "venal | venial | verbal | vernal",
        "Advanced",
        "เสียงสารคดีสืบสวนคอร์รัปชัน: unmasked a venal municipal inspector",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'venal' /ˈviː.nəl/ แปลว่า 'ฉ้อฉล / เห็นแก่เงิน / ยอมทำผิดเพื่อแลกกับสินบน'\n• วิเคราะห์ตัวเลือกหลอก (Confusing pairs ในข้อสอบ SAT/GRE):\n- 'venial' /ˈviː.ni.əl/ แปลว่า 'ความผิดเพียงเล็กน้อยที่สามารถให้อภัยได้' (เช่น venial sin ลหุโทษ)\n- 'verbal' แปลว่า เกี่ยวกับวาจา\n- 'vernal' แปลว่า เกี่ยวกับฤดูใบไม้ผลิ"
    ),
    (
        "perquisite",
        "Listen to the audio and fill in the blank:\n'Access to the company's private corporate jet was considered the most coveted executive _____ of the job.'",
        "perquisite | prerequisite | parasite | persecution",
        "Advanced",
        "เสียงบทความสิทธิประโยชน์ผู้บริหาร: coveted executive perquisite",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'perquisite' /ˈpɜː.kwɪ.zɪt/ (คำเต็มของ 'perk') แปลว่า 'ผลประโยชน์ตอบแทนพิเศษ / อภิสิทธิ์ประจำตำแหน่ง'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'prerequisite' /priːˈrek.wɪ.zɪt/ แปลว่า 'สิ่งจำเป็นต้องมีมาก่อน / วิชาบังคับก่อน'\n- 'parasite' แปลว่า ปรสิต\n- 'persecution' แปลว่า การประหัตประหารข่มเหง"
    ),
    (
        "contiguous",
        "Listen to the audio and fill in the blank:\n'The national park spans across three _____ provinces without any intervening private territories.'",
        "contiguous | contagious | ambiguous | contentious",
        "Advanced",
        "เสียงบรรยายภูมิศาสตร์อุทยานแห่งชาติ: across three contiguous provinces",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'contiguous' /kənˈtɪɡ.ju.əs/ แปลว่า 'มีอาณาเขตติดต่อกัน / ชิดติดกัน' (เช่น the 48 contiguous states ของสหรัฐฯ)\n• วิเคราะห์ตัวเลือกหลอก:\n- 'contagious' /kənˈteɪ.dʒəs/ แปลว่า 'แพร่ระบาดติดต่อกันได้ (โรคระบาด)'\n- 'ambiguous' แปลว่า กำกวมคลุมเครือ\n- 'contentious' แปลว่า ชอบทะเลาะ / ก่อให้เกิดข้อพิพาท"
    ),
    (
        "militate",
        "Listen to the audio and fill in the blank:\n'Macroeconomic headwinds and currency devaluations _____ heavily against the success of the foreign joint venture.'",
        "militate | mitigate | meditate | mutilate",
        "Advanced",
        "เสียงวิเคราะห์ความเสี่ยงการลงทุนข้ามชาติ: militate heavily against the success",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'militate' /ˈmɪl.ɪ.teɪt/ สำนวน 'militate against' หมายถึง 'ส่งผลลบ / ขัดขวาง / เป็นอุปสรรคต่อความสำเร็จ'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'mitigate' /ˈmɪt.ɪ.ɡeɪt/ แปลว่า 'บรรเทา / ทำให้อาการเบาบางลง' (คนมักจำสับสนกันบ่อยมาก)\n- 'meditate' แปลว่า นั่งสมาธิ\n- 'mutilate' แปลว่า ทำให้พิการหรือเสียโฉม"
    ),
    (
        "discomfit",
        "Listen to the audio and fill in the blank:\n'The relentless cross-examination by the prosecutor served to thoroughly _____ the evasive defense witness.'",
        "discomfit | discomfort | disconnect | discontinue",
        "Advanced",
        "เสียงการพิจารณาคดีในศาล: thoroughly discomfit the evasive witness",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'discomfit' /dɪsˈkʌm.fɪt/ (คำกริยา) หมายถึง 'ทำให้ประหม่า อับอาย เก้อเขิน หรือสับสนเสียกระบวน'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'discomfort' /dɪsˈkʌm.fət/ (มักเป็นคำนาม) แปลว่า ความรู้สึกไม่สบายกายหรือไม่สบายใจ\n- 'disconnect' แปลว่า ตัดการเชื่อมต่อ\n- 'discontinue' แปลว่า ระงับหรือยุติ"
    ),
    (
        "climactic",
        "Listen to the audio and fill in the blank:\n'The symphony orchestra built up tension gradually before erupting into the _____ final movement.'",
        "climactic | climatic | dramatic | dogmatic",
        "Advanced",
        "เสียงคำวิจารณ์ดนตรีคลาสสิก: erupting into the climactic final movement",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'climactic' /klaɪˈmæk.tɪk/ มาจาก 'climax' แปลว่า 'ที่เป็นจุดสุดยอด / ตื่นเต้นเร้าใจที่สุด'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'climatic' /klaɪˈmæt.ɪk/ มาจาก 'climate' แปลว่า 'ที่เกี่ยวกับสภาพภูมิอากาศ' (เช่น climatic changes)\n- 'dramatic' แปลว่า น่าทึ่ง/เกี่ยวกับการละคร\n- 'dogmatic' แปลว่า ดึงดันยึดมั่นในความเชื่อโดยไม่ฟังเหตุผล"
    ),
    (
        "turbid",
        "Listen to the audio and fill in the blank:\n'Heavy monsoon rains caused the tranquil mountain stream to turn into a swirling torrent of _____ brown water.'",
        "turbid | turgid | torpid | tepid",
        "Advanced",
        "เสียงรายงานสารคดีอุทกวิทยา: swirling torrent of turbid brown water",
        "แปลโจทย์: ฟังและเติมคำที่ถูกต้อง\n• เฉลย: 'turbid' /ˈtɜː.bɪd/ แปลว่า 'ขุ่น / มัว / มีตะกอนหนาทึบ' (มักใช้อธิบายสายน้ำหรือของเหลว)\n• วิเคราะห์ตัวเลือกหลอก (คำศัพท์ขั้นสูงสี่คำที่นักเรียนสับสนบ่อยมาก):\n- 'turgid' /ˈtɜː.dʒɪd/ แปลว่า บวมพอง หรือ ใช้สำนวนภาษาหรูหราน่าเบื่อเกินเหตุ\n- 'torpid' /ˈtɔː.pɪd/ แปลว่า เฉื่อยชา เซื่องซึม\n- 'tepid' /ˈtep.ɪd/ แปลว่า อุ่นๆ หรือ ไม่กระตือรือร้น"
    )
]

for idx, spec in enumerate(SOUND_SPECS, 351):
    ans, q_txt, chs, diff, media, expl = spec
    PART4_QUESTIONS.append({
        "question_id": f"ENG_{idx:03d}",
        "game_mode": "fill_in_the_sound",
        "difficulty_level": diff,
        "question_text": q_txt,
        "media_hint": media,
        "correct_answer": ans,
        "choices": chs,
        "explanation_th": expl
    })

assert len(PART4_QUESTIONS) == 100, f"Expected 100 questions in Part 4, got {len(PART4_QUESTIONS)}"
