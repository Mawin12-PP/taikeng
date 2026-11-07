# -*- coding: utf-8 -*-
"""
Action Verbs (40 words) and Emotions & Traits (40 words)
Total: 80 words (Length: 4-10 letters, Level: Basic / Intermediate)
Rules:
- word in ALL CAPS
- length between 4 and 10
- hint_th must NOT contain translation_th
"""

ACTIONS_EMOTIONS_DATA = [
    # ==================== ACTION VERBS (40 words) ====================
    {
        "word": "CLIMB",
        "length": 5,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "ปีนป่าย",
        "hint_en": "To go up or ascend using feet and hands.",
        "hint_th": "ออกแรงใช้สองมือและเท้าไต่ระดับความสูงขึ้นไปสู่ยอดผาหรือกิ่งไม้"
    },
    {
        "word": "CRAWL",
        "length": 5,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "คลาน",
        "hint_en": "To move forward on hands and knees or with body close to ground.",
        "hint_th": "กิริยาของทารกแรกเริ่มเคลื่อนไหวโดยใช้ฝ่ามือและหัวเข่าแนบระนาบไปกับพื้น"
    },
    {
        "word": "JUMP",
        "length": 4,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "กระโดด",
        "hint_en": "To push oneself off the surface and into the air by using muscles.",
        "hint_th": "ย่อเข่าแล้วสปริงตัวให้สองเท้าลอยพ้นพื้นขึ้นไปในอากาศชั่วครู่"
    },
    {
        "word": "SPRINT",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Intermediate",
        "translation_th": "วิ่งเต็มฝีเท้า",
        "hint_en": "To run at full speed over a short distance.",
        "hint_th": "เร่งสปีดฝีเท้าอย่างสุดกำลังในช่วงระยะทางสั้นๆ เพื่อเข้าเส้นชัยเป็นคนแรก"
    },
    {
        "word": "BOUNCE",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Intermediate",
        "translation_th": "เด้งดึ๋ง",
        "hint_en": "To rebound off a surface after striking it.",
        "hint_th": "ลักษณะของลูกบอลยางที่ตกกระทบพื้นแข็งแล้วดีดตัวลอยกลับขึ้นมาทันที"
    },
    {
        "word": "ESCAPE",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "หลบหนี",
        "hint_en": "To break free from confinement or avoid danger.",
        "hint_th": "เอาตัวรอดพาตนเองพ้นจากกรงขังหรือสถานการณ์คับขันสู่อิสรภาพ"
    },
    {
        "word": "CHASE",
        "length": 5,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "ไล่ตาม",
        "hint_en": "To pursue in order to catch or overtake.",
        "hint_th": "เร่งฝีเท้ากวดตามหลังเป้าหมายที่อยู่ข้างหน้าเพื่อคว้าตัวให้ทัน"
    },
    {
        "word": "ATTACK",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "จู่โจม",
        "hint_en": "To take aggressive military or physical action against someone.",
        "hint_th": "บุกเข้าเปิดฉากปะทะใส่ฝ่ายตรงข้ามอย่างฉับพลันด้วยกำลังหรืออาวุธ"
    },
    {
        "word": "DEFEND",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "ปกป้อง",
        "hint_en": "To resist an attack made on someone or protect from harm.",
        "hint_th": "ยกโล่หรือตั้งการ์ดสกัดกั้นการรุกรานเพื่อคุ้มภัยให้เพื่อนร่วมทีม"
    },
    {
        "word": "SEARCH",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "ค้นหา",
        "hint_en": "To look through or explore carefully in order to find something.",
        "hint_th": "กวาดสายตามองและพลิกแผ่นดินเสาะหาสิ่งของที่ทำหล่นหายไป"
    },
    {
        "word": "DISCOVER",
        "length": 8,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "ค้นพบ",
        "hint_en": "To find something unexpectedly or gain sight of for the first time.",
        "hint_th": "บังเอิญได้เจอดินแดนใหม่หรือข้อเท็จจริงที่ไม่เคยมีใครรู้มาก่อนเป็นคนแรก"
    },
    {
        "word": "CREATE",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "สร้างสรรค์",
        "hint_en": "To bring something new into existence.",
        "hint_th": "เนรมิตชิ้นงานศิลปะหรือประดิษฐ์สิ่งใหม่ขึ้นมาจากจินตนาการ"
    },
    {
        "word": "DESTROY",
        "length": 7,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "ทำลาย",
        "hint_en": "To end the existence of something by damaging or breaking it completely.",
        "hint_th": "ทุบหรือเผาสิ่งก่อสร้างจนแหลกละเอียดเป็นจุลไม่เหลือซากเดิม"
    },
    {
        "word": "REPAIR",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "ซ่อมแซม",
        "hint_en": "To fix or restore something damaged or broken to good condition.",
        "hint_th": "กวดขันน็อตและแก้ไขชิ้นส่วนที่ชำรุดเสียหายให้กลับมาใช้งานได้ดังเดิม"
    },
    {
        "word": "BORROW",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "หยิบยืม",
        "hint_en": "To take and use something belonging to someone with the intention of returning it.",
        "hint_th": "ขอเอาของผู้อื่นมาใช้งานชั่วคราวแล้วมีสัญญาใจว่าจะนำมาส่งคืนในภายหลัง"
    },
    {
        "word": "DONATE",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Intermediate",
        "translation_th": "บริจาค",
        "hint_en": "To give money or goods to help a person or charity organization.",
        "hint_th": "มอบทรัพย์สิน เงินทอง หรือสิ่งของเครื่องใช้เพื่อช่วยเหลือสังคมด้วยจิตกุศล"
    },
    {
        "word": "FORGIVE",
        "length": 7,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "ให้อภัย",
        "hint_en": "To stop feeling angry or resentful towards someone for an offense.",
        "hint_th": "ยกโทษให้และปล่อยวางความเคืองแค้นในใจเมื่ออีกฝ่ายกล่าวคำขอโทษ"
    },
    {
        "word": "PROMISE",
        "length": 7,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "ให้สัญญา",
        "hint_en": "To declare firmly that something will be done or will happen.",
        "hint_th": "เกี่ยว้อยตกลงกันด้วยวาจาว่าจะทำตามข้อตกลงอย่างแน่นอนไม่คืนคำ"
    },
    {
        "word": "WHISPER",
        "length": 7,
        "category": "Action Verbs",
        "difficulty": "Intermediate",
        "translation_th": "กระซิบ",
        "hint_en": "To speak very softly using breath rather than vocal cords.",
        "hint_th": "ป้องปากพูดเบาๆ ข้างใบหูเพื่อไม่ให้ผู้อื่นที่อยู่ใกล้ได้ยินความลับ"
    },
    {
        "word": "SCREAM",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "กรีดร้อง",
        "hint_en": "To give a long, loud, piercing cry from fear or excitement.",
        "hint_th": "เปล่งเสียงแหลมสูงดังก้องออกมาจากลำคอด้วยความตกใจกลัวอย่างสุดขีด"
    },
    {
        "word": "LAUGH",
        "length": 5,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "หัวเราะ",
        "hint_en": "To make sounds and facial movements expressing amusement.",
        "hint_th": "อ้าปากส่งเสียงเอิ๊กอ๊ากพร้อมรอยยิ้มเบิกบานเมื่อได้ฟังมุกตลกขบขัน"
    },
    {
        "word": "SMILE",
        "length": 5,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "ยิ้ม",
        "hint_en": "To form one's features into a pleased or friendly expression with lips upturned.",
        "hint_th": "ยกมุมปากทั้งสองข้างขึ้นเพื่อแสดงความเป็นมิตรและความสุขใจแก่ผู้พบเห็น"
    },
    {
        "word": "GLANCE",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Intermediate",
        "translation_th": "ชำเลืองมอง",
        "hint_en": "To take a brief or hurried look at something.",
        "hint_th": "เหลือบสายตาไปดูเพียงแวบเดียวอย่างรวดเร็วแล้วหันกลับมาทันที"
    },
    {
        "word": "OBSERVE",
        "length": 7,
        "category": "Action Verbs",
        "difficulty": "Intermediate",
        "translation_th": "สังเกตการณ์",
        "hint_en": "To watch someone or something carefully and attentively.",
        "hint_th": "จับจ้องเฝ้าดูความเคลื่อนไหวอย่างละเอียดรอบคอบเพื่อจดบันทึกผลการทดลอง"
    },
    {
        "word": "LISTEN",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "ตั้งใจฟัง",
        "hint_en": "To give one's attention to a sound or advice.",
        "hint_th": "เงี่ยหูสดับเสียงดนตรีหรือถ้อยคำตักเตือนด้วยสมาธิอย่างจดจ่อ"
    },
    {
        "word": "BREATHE",
        "length": 7,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "หายใจ",
        "hint_en": "To take air into the lungs and expel it.",
        "hint_th": "สูดออกซิเจนเข้าปอดและปล่อยก๊าซคาร์บอนไดออกไซด์ออกมาเพื่อดำรงชีวิต"
    },
    {
        "word": "SWALLOW",
        "length": 7,
        "category": "Action Verbs",
        "difficulty": "Intermediate",
        "translation_th": "กลืน",
        "hint_en": "To cause food or drink to pass down the throat.",
        "hint_th": "ลำเลียงอาหารที่เคี้ยวแล้วให้ไหลผ่านลำคอลงสู่กระเพาะอาหาร"
    },
    {
        "word": "GATHER",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Intermediate",
        "translation_th": "รวบรวม",
        "hint_en": "To bring together into one group, collection, or place.",
        "hint_th": "กวาดเอาสิ่งของที่กระจัดกระจายมารวมเข้าไว้เป็นกองเดียวกัน ณ จุดเดียว"
    },
    {
        "word": "SCATTER",
        "length": 7,
        "category": "Action Verbs",
        "difficulty": "Intermediate",
        "translation_th": "โปรยหว่าน",
        "hint_en": "To throw in various random directions.",
        "hint_th": "สลัดมือสะบัดเมล็ดพันธุ์พืชให้กระจายตัวไปทั่วผืนดินแปลงเกษตร"
    },
    {
        "word": "EXPAND",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Intermediate",
        "translation_th": "ขยายตัว",
        "hint_en": "To become or make larger or more extensive.",
        "hint_th": "การพองโตขึ้นของลูกโป่งเมื่อถูกอัดก๊าซ หรือสาขาธุรกิจที่เติบโตเพิ่มจำนวน"
    },
    {
        "word": "SHRINK",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Intermediate",
        "translation_th": "หดตัว",
        "hint_en": "To become smaller in size or amount, especially due to cold.",
        "hint_th": "ขนาดเล็กลงของเนื้อผ้าเมื่อซักด้วยน้ำร้อนจัด หรือการลีบเล็กลงตามกาลเวลา"
    },
    {
        "word": "TRAVEL",
        "length": 6,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "ท่องเที่ยว",
        "hint_en": "To make a journey across different places or countries.",
        "hint_th": "สะพายกระเป๋าออกเดินทางสำรวจโลกกว้างและเปิดประสบการณ์ใหม่ในแดนไกล"
    },
    {
        "word": "DELIVER",
        "length": 7,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "จัดส่ง",
        "hint_en": "To bring and hand over letters or goods to a destination.",
        "hint_th": "ขี่มอเตอร์ไซค์ขนกล่องพัสดุหรือกล่องอาหารไปยื่นให้ผู้รับถึงประตูบ้าน"
    },
    {
        "word": "RECEIVE",
        "length": 7,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "รับมอบ",
        "hint_en": "To be given, presented with, or paid something.",
        "hint_th": "ยื่นมือออกไปรับซองจดหมาย กล่องของขวัญ หรือรางวัลเกียรติยศมาไว้ในมือ"
    },
    {
        "word": "CELEBRATE",
        "length": 9,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "เฉลิมฉลอง",
        "hint_en": "To acknowledge a significant happy day or event with social festivities.",
        "hint_th": "เปิดแชมเปญ จุดพลุ และจัดงานรื่นเริงร่วมกับเพื่อนฝูงในวาระโอกาสพิเศษ"
    },
    {
        "word": "PRACTICE",
        "length": 8,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "ฝึกซ้อม",
        "hint_en": "To perform an exercise repeatedly to improve proficiency.",
        "hint_th": "ลงมือทำซ้ำๆ บ่อยๆ ทุกวันเพื่อให้เกิดความชำนาญและเก่งกาจขึ้นเรื่อยๆ"
    },
    {
        "word": "COMPETE",
        "length": 7,
        "category": "Action Verbs",
        "difficulty": "Intermediate",
        "translation_th": "แข่งขัน",
        "hint_en": "To strive against another or others to attain a goal or victory.",
        "hint_th": "ประลองฝีมือกับคู่ต่อสู้ในสนามเพื่อช่วงชิงถ้วยรางวัลอันดับหนึ่ง"
    },
    {
        "word": "MEASURE",
        "length": 7,
        "category": "Action Verbs",
        "difficulty": "Basic",
        "translation_th": "วัดขนาด",
        "hint_en": "To ascertain the size, amount, or degree of something using a tool.",
        "hint_th": "ทาบตลับเมตรหรือไม้บรรทัดเพื่อดูความยาว ความกว้าง หรือส่วนสูงที่แน่ชัด"
    },
    {
        "word": "CALCULATE",
        "length": 9,
        "category": "Action Verbs",
        "difficulty": "Intermediate",
        "translation_th": "คำนวณ",
        "hint_en": "To determine mathematically using numbers.",
        "hint_th": "กดเครื่องคิดเลขบวกลบคูณหารตัวเลขเพื่อหาผลลัพธ์ทางคณิตศาสตร์"
    },
    {
        "word": "ACHIEVE",
        "length": 7,
        "category": "Action Verbs",
        "difficulty": "Intermediate",
        "translation_th": "บรรลุเป้าหมาย",
        "hint_en": "To successfully bring about or reach a desired objective through effort.",
        "hint_th": "ฟันฝ่าอุปสรรคจนคว้าความสำเร็จตามความฝันที่ตั้งใจไว้ได้ในที่สุด"
    },

    # ==================== EMOTIONS & TRAITS (40 words) ====================
    {
        "word": "HAPPY",
        "length": 5,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "มีความสุข",
        "hint_en": "Feeling or showing pleasure, contentment, or joy.",
        "hint_th": "อารมณ์เบิกบานใจ ไร้ความกังวล รอยยิ้มผุดขึ้นเต็มใบหน้า"
    },
    {
        "word": "ANGRY",
        "length": 5,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "โกรธเคือง",
        "hint_en": "Having a strong feeling of annoyance, displeasure, or hostility.",
        "hint_th": "อาการควันออกหู หน้าแดงก่ำ หัวร้อนเมื่อถูกขัดใจหรือไม่ได้รับความเป็นธรรม"
    },
    {
        "word": "NERVOUS",
        "length": 7,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "ประหม่า",
        "hint_en": "Easily agitated or alarmed; apprehensive about something.",
        "hint_th": "มือเย็นเฉียบ ใจสั่นตุ๊มๆ ต่อมๆ เหงื่อซึมเมื่อต้องขึ้นไปพูดบนเวทีต่อหน้าคนเยอะๆ"
    },
    {
        "word": "EXCITED",
        "length": 7,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "ตื่นเต้นดีใจ",
        "hint_en": "Very enthusiastic and eager about something wonderful.",
        "hint_th": "หัวใจเต้นรัวด้วยความกระตือรือร้น นั่งไม่ติดเก้าอี้เพราะรอคอยทริปสนุกในวันรุ่งขึ้น"
    },
    {
        "word": "JEALOUS",
        "length": 7,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "อิจฉาริษยา",
        "hint_en": "Feeling resentment towards someone because of their success or advantages.",
        "hint_th": "ตามองค้อน รู้สึกตาร้อนผ่าวเมื่อเห็นคนอื่นได้ดี มีของเล่นใหม่ หรือเด่นกว่าตน"
    },
    {
        "word": "CURIOUS",
        "length": 7,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "ใคร่รู้",
        "hint_en": "Eager to know or learn something new.",
        "hint_th": "แววตาเป็นประกาย ชอบซักถามว่าทำไม เพราะอยากเข้าใจความเป็นไปของสิ่งรอบตัว"
    },
    {
        "word": "BRAVE",
        "length": 5,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "กล้าหาญ",
        "hint_en": "Ready to face and endure danger or pain without fear.",
        "hint_th": "จิตใจเด็ดเดี่ยว ไม่หวั่นเกรงต่ออันตราย พร้อมเผชิญหน้ากับความยากลำบาก"
    },
    {
        "word": "COWARD",
        "length": 6,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "ขี้ขลาด",
        "hint_en": "A person who lacks the courage to face danger or difficulty.",
        "hint_th": "คนใจเสาะ พอมีเรื่องน่ากลัวนิดหน่อยก็วิ่งหนีเตลิดไปหลบอยู่หลังเพื่อน"
    },
    {
        "word": "PATIENT",
        "length": 7,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "อดทนใจเย็น",
        "hint_en": "Able to accept or tolerate delays or suffering without becoming annoyed.",
        "hint_th": "นิ่งสงบ สามารถยืนต่อแถวเป็นชั่วโมงได้โดยไม่ปริปากบ่นหรือหงุดหงิด"
    },
    {
        "word": "GREEDY",
        "length": 6,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "ละโมบโลภมาก",
        "hint_en": "Having an excessive desire for food, wealth, or power.",
        "hint_th": "กวาดต้อนทุกอย่างเข้ากระเป๋าตัวเอง ได้เท่าไหร่ก็ไม่เคยรู้สึกพอใจ"
    },
    {
        "word": "HONEST",
        "length": 6,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "ซื่อสัตย์",
        "hint_en": "Free of deceit and untruthfulness; sincere.",
        "hint_th": "เก็บกระเป๋าเงินตกได้ก็นำส่งตำรวจ พูดแต่ความจริงเสมอไม่เคยหลอกลวงใคร"
    },
    {
        "word": "POLITE",
        "length": 6,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "สุภาพอ่อนน้อม",
        "hint_en": "Having or showing behavior that is respectful and considerate of other people.",
        "hint_th": "กิริยาวาจาอ่อนหวาน ยกมือไหว้ทักทายและกล่าวขอบคุณทุกครั้งที่ได้รับสิ่งของ"
    },
    {
        "word": "HUMBLE",
        "length": 6,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "ถ่อมตน",
        "hint_en": "Having or showing a modest or low estimate of one's own importance.",
        "hint_th": "เก่งกาจมีความสามารถสูงแต่ไม่เคยอวดเบ่ง ให้เกียรติผู้อื่นเสมอเหมือนรวงข้าวที่น้อมลงดิน"
    },
    {
        "word": "PROUD",
        "length": 5,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "ภาคภูมิใจ",
        "hint_en": "Feeling deep pleasure or satisfaction as a result of one's achievements.",
        "hint_th": "ยืดอกยิ้มกว้างด้วยความปลื้มปีติในผลงานและหยาดเหงื่อที่ตนเองทุ่มเทลงไป"
    },
    {
        "word": "GENEROUS",
        "length": 8,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "ใจกว้างเอื้อเฟื้อ",
        "hint_en": "Showing a readiness to give more of something than is strictly necessary.",
        "hint_th": "มีน้ำใจแบ่งปันขนมและสิ่งของให้คนรอบข้างเสมอโดยไม่หวังผลตอบแทน"
    },
    {
        "word": "CRUEL",
        "length": 5,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "โหดร้ายใจดำ",
        "hint_en": "Willfully causing pain or suffering to others, or feeling no concern about it.",
        "hint_th": "ไร้ความเมตตา ชอบรังแกผู้อื่นและมีความสุขบนความทุกข์ทรมานของสิ่งมีชีวิตอื่น"
    },
    {
        "word": "GENTLE",
        "length": 6,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "นุ่มนวลอ่อนโยน",
        "hint_en": "Having or showing a mild, kind, or tender temperament.",
        "hint_th": "สัมผัสเบามือ ราวกับลูบขนนก ไม่รุนแรงหรือก้าวร้าวต่อใคร"
    },
    {
        "word": "CLUMSY",
        "length": 6,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "ซุ่มซ่าม",
        "hint_en": "Awkward in movement or in handling things; prone to dropping items.",
        "hint_th": "เดินสะดุดขาตัวเองบ่อยๆ ทำแก้วน้ำหลุดมือหล่นแตกเป็นประจำเพราะความเงอะงะ"
    },
    {
        "word": "CLEVER",
        "length": 6,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "เฉลียวฉลาด",
        "hint_en": "Quick to understand, learn, and devise or apply ideas.",
        "hint_th": "หัวไว แก้ไขโจทย์ปัญหาเฉพาะหน้าได้อย่างแยบยลและรวดเร็วกว่าใครเพื่อน"
    },
    {
        "word": "STUBBORN",
        "length": 8,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "ดื้อรั้น",
        "hint_en": "Having determination not to change one's attitude or position.",
        "hint_th": "หัวแข็ง ใครตักเตือนอะไรก็ไม่ยอมฟัง ยึดมั่นแต่ความคิดของตนเองฝ่ายเดียว"
    },
    {
        "word": "CHEERFUL",
        "length": 8,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "ร่าเริงแจ่มใส",
        "hint_en": "Noticeably happy and optimistic, spreading positive energy.",
        "hint_th": "ส่งพลังบวกให้คนรอบข้าง ยิ้มแย้มสดชื่นดั่งดอกทานตะวันรับแสงแดดแรกของวัน"
    },
    {
        "word": "GLOOMY",
        "length": 6,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "หม่นหมอง",
        "hint_en": "Feeling distressed or pessimistic; dark and depressing.",
        "hint_th": "บรรยากาศอึมครึม สีหน้าเศร้าซึมเหมือนมีเมฆฝนสีเทาครึ้มลอยอยู่เหนือศีรษะ"
    },
    {
        "word": "ANXIOUS",
        "length": 7,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "วิตกกังวล",
        "hint_en": "Experiencing worry, unease, or nervousness about an uncertain outcome.",
        "hint_th": "คิดวนเวียน นั่งไม่เป็นสุข หวาดระแวงว่าจะมีเรื่องร้ายๆ เกิดขึ้นตามมา"
    },
    {
        "word": "TIRED",
        "length": 5,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "เหน็ดเหนื่อย",
        "hint_en": "In need of sleep or rest; weary after hard labor.",
        "hint_th": "เรี่ยวแรงหดหาย หนังตาหย่อน อยากทิ้งตัวลงบนเตียงนอนนุ่มๆ หลับยาวข้ามวัน"
    },
    {
        "word": "BORED",
        "length": 5,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "เซ็งเบื่อหน่าย",
        "hint_en": "Feeling weary and restless through lack of interest.",
        "hint_th": "นั่งทอดถอนใจ เท้าคางมองเพดาน ไม่มีอะไรน่าสนใจทำในยามบ่ายที่แสนว่างเปล่า"
    },
    {
        "word": "CONFUSED",
        "length": 8,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "สับสนมึนงง",
        "hint_en": "Unable to think clearly or understand what is happening.",
        "hint_th": "เกาหัวแกรกๆ คิ้วขมวดเข้าหากัน จับต้นชนปลายไม่ถูกว่าต้องทำอะไรก่อนหลัง"
    },
    {
        "word": "RELIEVED",
        "length": 8,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "โล่งอกโล่งใจ",
        "hint_en": "Experiencing ease after distress or pain has ended.",
        "hint_th": "ถอนหายใจเฮือกใหญ่ ปลดล็อกความอึดอัด เหมือนยกภูเขาออกจากทรวงอก"
    },
    {
        "word": "FRIENDLY",
        "length": 8,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "เป็นมิตร",
        "hint_en": "Kind, pleasant, and easy to talk to.",
        "hint_th": "เข้ากับผู้คนได้ง่าย อัธยาศัยดี มีไมตรีจิตชวนให้ทุกคนอยากเข้ามาผูกสัมพันธ์"
    },
    {
        "word": "HOSTILE",
        "length": 7,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "เป็นปฏิปักษ์",
        "hint_en": "Unfriendly, aggressive, or antagonistic towards others.",
        "hint_th": "ตั้งแง่รังเกียจ แสดงท่าทางต่อต้านและจ้องจะหาเรื่องทะเลาะวิวาทตลอดเวลา"
    },
    {
        "word": "LAZY",
        "length": 4,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "เกียจคร้าน",
        "hint_en": "Unwilling to work or use energy; inactive.",
        "hint_th": "เอาแต่นอนอืดอยู่บนโซฟาทั้งวัน ไม่ยอมหยิบจับทำงานบ้านหรือลุกขึ้นมาอ่านหนังสือ"
    },
    {
        "word": "DILIGENT",
        "length": 8,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "ขยันขันแข็ง",
        "hint_en": "Having or showing care and conscientiousness in one's work.",
        "hint_th": "ตั้งหน้าตั้งตาทำงานอย่างไม่ย่อท้อ มาเช้ากลับดึก ทำหน้าที่อย่างสม่ำเสมอ"
    },
    {
        "word": "LOYAL",
        "length": 5,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "จงรักภักดี",
        "hint_en": "Giving or showing firm and constant support or allegiance.",
        "hint_th": "ซื่อตรงต่อมิตรภาพและองค์กร ไม่เคยคิดคดทรยศหักหลังแม้ในยามลำบาก"
    },
    {
        "word": "SINCERE",
        "length": 7,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "จริงใจบริสุทธิ์",
        "hint_en": "Free from pretense or deceit; proceeding from genuine feelings.",
        "hint_th": "แสดงออกตรงไปตรงมา ปราศจากการเสแสร้งแกล้งทำ มีแต่ความโปร่งใสในใจ"
    },
    {
        "word": "CAUTIOUS",
        "length": 8,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "รอบคอบระมัดระวัง",
        "hint_en": "Careful to avoid potential problems or dangers.",
        "hint_th": "ตรวจเช็กรายละเอียดซ้ำแล้วซ้ำเล่าก่อนลงมือ เพื่อป้องกันไม่ให้เกิดข้อผิดพลาด"
    },
    {
        "word": "RECKLESS",
        "length": 8,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "บุ่มบ่ามประมาท",
        "hint_en": "Without thinking or caring about the consequences of an action.",
        "hint_th": "ซิ่งรถฝ่าไฟแดงโดยไม่สนใจความปลอดภัยของตนเองและคนอื่นบนท้องถนน"
    },
    {
        "word": "LONELY",
        "length": 6,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "โดดเดี่ยวอ้างว้าง",
        "hint_en": "Sad because one has no friends or company.",
        "hint_th": "ความรู้สึกเคว้งคว้าง นั่งทานข้าวคนเดียวไร้เงาเพื่อนฝูงเคียงข้าง"
    },
    {
        "word": "GUILTY",
        "length": 6,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "รู้สึกผิด",
        "hint_en": "Feeling responsible for a specified wrongdoing.",
        "hint_th": "ความรู้สึกไม่สบายใจติดค้างในมโนธรรมหลังจากที่ได้พลั้งเผลอทำเรื่องไม่ดีลงไป"
    },
    {
        "word": "HOPEFUL",
        "length": 7,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "เปี่ยมด้วยความหวัง",
        "hint_en": "Feeling or inspiring optimism about a future event.",
        "hint_th": "มีแสงสว่างส่องนำทางในใจ เชื่อมั่นอย่างลึกซึ้งว่าวันพรุ่งนี้จะดีกว่าวันนี้"
    },
    {
        "word": "GRATEFUL",
        "length": 8,
        "category": "Emotions & Traits",
        "difficulty": "Intermediate",
        "translation_th": "กตัญญูรู้คุณ",
        "hint_en": "Feeling or showing an appreciation of kindness; thankful.",
        "hint_th": "ซาบซึ้งในน้ำใจของผู้มีพระคุณและตั้งใจจะหาโอกาสตอบแทนบุญคุณเสมอ"
    },
    {
        "word": "CALM",
        "length": 4,
        "category": "Emotions & Traits",
        "difficulty": "Basic",
        "translation_th": "สงบเยือกเย็น",
        "hint_en": "Not showing or feeling nervousness, anger, or other strong emotions.",
        "hint_th": "จิตใจนิ่งดั่งผิวน้ำในสระ ไร้คลื่นลมรบกวน ควบคุมอารมณ์ได้ดีเยี่ยม"
    }
]
