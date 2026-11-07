# -*- coding: utf-8 -*-
"""
Occupations (40 words) and Everyday Items (40 words)
Total: 80 words (Length: 4-10 letters, Level: Basic / Intermediate)
Rules:
- word in ALL CAPS
- length between 4 and 10
- hint_th must NOT contain translation_th
"""

OCCUPATIONS_ITEMS_DATA = [
    # ==================== OCCUPATIONS (40 words) ====================
    {
        "word": "DOCTOR",
        "length": 6,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "แพทย์",
        "hint_en": "A qualified healthcare professional who diagnoses and treats patients.",
        "hint_th": "ผู้เชี่ยวชาญสวมเสื้อกาวน์สีขาว มีหูฟังคอยตรวจรักษาอาการเจ็บป่วยในโรงพยาบาล"
    },
    {
        "word": "NURSE",
        "length": 5,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "พยาบาล",
        "hint_en": "A trained person who cares for the sick or injured in hospitals.",
        "hint_th": "บุคลากรชุดขาวคอยดูแลผู้ป่วยอย่างใกล้ชิด วัดความดัน และฉีดยาตามคำสั่งรักษา"
    },
    {
        "word": "DENTIST",
        "length": 7,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "ทันตแพทย์",
        "hint_en": "A specialist who cares for teeth and gums.",
        "hint_th": "ผู้ดูแลรักษาช่องปาก อุดฟัน ถอนฟัน และขูดหินปูนให้คนไข้"
    },
    {
        "word": "TEACHER",
        "length": 7,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "ครู",
        "hint_en": "A person who educates students in a school or classroom.",
        "hint_th": "ผู้อบรมสั่งสอนและถ่ายทอดวิชาความรู้ให้แก่นักเรียนหน้ากระดานดำ"
    },
    {
        "word": "LAWYER",
        "length": 6,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "ทนายความ",
        "hint_en": "A professional licensed to represent clients in legal matters.",
        "hint_th": "ผู้ให้คำปรึกษาด้านกฎหมายและเป็นตัวแทนว่าความต่อสู้คดีในศาล"
    },
    {
        "word": "JUDGE",
        "length": 5,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "ผู้พิพากษา",
        "hint_en": "A public official appointed to decide cases in a court of law.",
        "hint_th": "ผู้เคาะค้อนในบัลลังก์ศาลเพื่อตัดสินชี้ขาดคดีความตามตัวบทกฎหมายอย่างเป็นธรรม"
    },
    {
        "word": "PILOT",
        "length": 5,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "นักบิน",
        "hint_en": "A person qualified to operate the controls of an aircraft.",
        "hint_th": "ผู้ควบคุมคันบังคับในห้องค็อกพิทเพื่อพานกเหล็กบินข้ามทวีปบนท้องฟ้า"
    },
    {
        "word": "CHEF",
        "length": 4,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "พ่อครัว",
        "hint_en": "A professional cook in charge of a restaurant kitchen.",
        "hint_th": "หัวหน้าผู้ควบคุมเตาและรังสรรค์เมนูเลิศรสในภัตตาคารชั้นนำ"
    },
    {
        "word": "BAKER",
        "length": 5,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "คนทำขนมปัง",
        "hint_en": "Someone who bakes and sells bread and pastries.",
        "hint_th": "ผู้คลุกแป้ง นวดแป้ง และควบคุมเตาอบหอมฟุ้งในร้านเบเกอรี่ยามเช้า"
    },
    {
        "word": "WAITER",
        "length": 6,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "บริกร",
        "hint_en": "A person who serves food and drinks to customers at tables.",
        "hint_th": "ผู้ถือสมุดจดออเดอร์และยกจานอาหารมาเสิร์ฟให้ลูกค้าถึงโต๊ะในร้าน"
    },
    {
        "word": "ARTIST",
        "length": 6,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "ศิลปิน",
        "hint_en": "A person who creates paintings, drawings, or sculpture.",
        "hint_th": "ผู้ถือจานสีและพู่กันถ่ายทอดจินตนาการความงามลงบนผืนผ้าใบ"
    },
    {
        "word": "SINGER",
        "length": 6,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "นักร้อง",
        "hint_en": "A musical performer who produces melodious sounds with voice.",
        "hint_th": "ผู้จับไมโครโฟนเปล่งเสียงขับขานบทเพลงไพเราะสะกดใจผู้ฟังบนเวทีคอนเสิร์ต"
    },
    {
        "word": "DANCER",
        "length": 6,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "นักเต้น",
        "hint_en": "A performer who moves their body rhythmically to music.",
        "hint_th": "ผู้ขยับสรีระร่างกายพลิ้วไหวตามจังหวะเสียงดนตรีอย่างมีเสน่ห์"
    },
    {
        "word": "WRITER",
        "length": 6,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "นักเขียน",
        "hint_en": "An author who produces novels, articles, or books.",
        "hint_th": "ผู้จรดปากกาหรือพิมพ์แป้นพิมพ์เพื่อแต่งเรื่องราวนิยายสู่โลกวรรณกรรม"
    },
    {
        "word": "ACTOR",
        "length": 5,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "นักแสดง",
        "hint_en": "A performer portraying a fictional character in films or theatre.",
        "hint_th": "ผู้สวมบทบาทเป็นตัวละครต่างๆ หน้ากล้องถ่ายทำภาพยนตร์หรือละครเวที"
    },
    {
        "word": "POLICE",
        "length": 6,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "ตำรวจ",
        "hint_en": "Officers responsible for maintaining law and order in society.",
        "hint_th": "เจ้าหน้าที่ผู้พิทักษ์สันติราษฎร์ คอยจับกุมผู้กระทำผิดและดูแลความสงบเรียบร้อย"
    },
    {
        "word": "SOLDIER",
        "length": 7,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "ทหาร",
        "hint_en": "A person serving in the armed forces defending a nation.",
        "hint_th": "ผู้สวมเครื่องแบบลายพรางถืออาวุธปกป้องอธิปไตยของประเทศชาติ"
    },
    {
        "word": "FARMER",
        "length": 6,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "เกษตรกร",
        "hint_en": "A person who operates a farm growing crops and raising livestock.",
        "hint_th": "กระดูกสันหลังของชาติผู้ปลูกพืชพันธุ์ธัญญาหารและเลี้ยงปศุสัตว์กลางท้องทุ่ง"
    },
    {
        "word": "DRIVER",
        "length": 6,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "คนขับรถ",
        "hint_en": "A person who steers a motor vehicle.",
        "hint_th": "ผู้จับพวงมาลัยพายานพาหนะเดินทางไปยังจุดหมายปลายทางอย่างปลอดภัย"
    },
    {
        "word": "PLUMBER",
        "length": 7,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "ช่างประปา",
        "hint_en": "A tradesperson who installs and repairs pipes for water supply.",
        "hint_th": "ช่างผู้ชำนาญการซ่อมท่อระบายน้ำ ก๊อกน้ำรั่ว และระบบสุขภัณฑ์"
    },
    {
        "word": "TAILOR",
        "length": 6,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "ช่างตัดเสื้อ",
        "hint_en": "A person whose occupation is making or altering garments.",
        "hint_th": "ช่างผู้ใช้สายวัดตัว กรรไกร และเข็มด้ายเพื่อเย็บสูทหรือชุดตามสั่ง"
    },
    {
        "word": "BARBER",
        "length": 6,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "ช่างตัดผม",
        "hint_en": "A person whose business is trimming hair and shaving beards.",
        "hint_th": "ช่างผู้ใช้ปัตตาเลี่ยน กรรไกรซอย และมีดโกนหนวดในร้านที่มีไฟหมุนหน้าร้าน"
    },
    {
        "word": "CARPENTER",
        "length": 9,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "ช่างไม้",
        "hint_en": "A person who builds or repairs wooden structures and furniture.",
        "hint_th": "ช่างฝีมือผู้ใช้เลื่อย ตะปู ค้อน และกบไสสร้างโต๊ะตู้เตียงจากท่อนซุง"
    },
    {
        "word": "MECHANIC",
        "length": 8,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "ช่างยนต์",
        "hint_en": "A skilled worker who repairs and maintains vehicle engines.",
        "hint_th": "ช่างเปื้อนคราบน้ำมันเครื่อง ผู้ถือประแจขันน็อตซ่อมแซมเครื่องยนต์ยานพาหนะ"
    },
    {
        "word": "ELECTRIC",
        "length": 8,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "ช่างไฟฟ้า",
        "hint_en": "A tradesperson specializing in wiring buildings and power systems.",
        "hint_th": "ช่างผู้มีความรู้เรื่องสายไฟ เบรกเกอร์ และวงจรกระแสไฟในบ้านเรือน"
    },
    {
        "word": "PAINTER",
        "length": 7,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "ช่างทาสี",
        "hint_en": "An artisan who applies coat of paint to walls and buildings.",
        "hint_th": "ผู้ใช้ลูกกลิ้งและแปรงแต่งแต้มเฉดสีสันสดใหม่ลงบนผนังอาคารบ้านเรือน"
    },
    {
        "word": "SCIENTIST",
        "length": 9,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "นักวิทยาศาสตร์",
        "hint_en": "An expert conducting systematic research and laboratory experiments.",
        "hint_th": "ผู้ทำการทดลองในหลอดแก้วเพื่อค้นคว้าหลักความจริงทางธรรมชาติในห้องแล็บ"
    },
    {
        "word": "ENGINEER",
        "length": 8,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "วิศวกร",
        "hint_en": "A professional who designs, builds, and maintains complex machinery or structures.",
        "hint_th": "ผู้สวมหมวกนิรภัยคุมงานก่อสร้างและออกแบบระบบโครงสร้างทางเทคโนโลยี"
    },
    {
        "word": "BANKER",
        "length": 6,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "นายธนาคาร",
        "hint_en": "A senior officer or manager working in financial institution.",
        "hint_th": "ผู้เชี่ยวชาญการบริหารจัดการเงินทุน ฝากถอน และสินเชื่อในสถาบันการเงิน"
    },
    {
        "word": "ARCHITECT",
        "length": 9,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "สถาปนิก",
        "hint_en": "A professional who designs buildings and oversees their construction.",
        "hint_th": "ผู้วาดแปลนและสร้างสรรค์รูปทรงโครงสร้างตึกระฟ้าให้สวยงามและปลอดภัย"
    },
    {
        "word": "ASTRONAUT",
        "length": 9,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "นักบินอวกาศ",
        "hint_en": "A person trained to travel and work in outer space spacecraft.",
        "hint_th": "ผู้สวมชุดสูทป้องกันแรงดันลอยตัวในสภาวะไร้น้ำหนักนอกชั้นบรรยากาศโลก"
    },
    {
        "word": "DETECTIVE",
        "length": 9,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "นักสืบ",
        "hint_en": "An investigator searching for hidden clues to solve criminal mysteries.",
        "hint_th": "ผู้ถือแว่นขยายสะกดรอยตามหาเบาะแสเพื่อคลี่คลายคดีปริศนาอันซับซ้อน"
    },
    {
        "word": "JOURNAL",
        "length": 7,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "นักข่าว",
        "hint_en": "A media reporter who gathers news and interviews sources.",
        "hint_th": "ผู้ถือไมโครโฟนลงพื้นที่สัมภาษณ์แหล่งข่าวและรายงานเหตุการณ์สดแก่ประชาชน"
    },
    {
        "word": "CAPTAIN",
        "length": 7,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "กัปตัน",
        "hint_en": "The commanding officer of a ship or commercial aircraft.",
        "hint_th": "ผู้บัญชาการสูงสุดที่มีอำนาจสั่งการบนเรือเดินสมุทรหรือเครื่องบินโดยสาร"
    },
    {
        "word": "GUARD",
        "length": 5,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "รปภ",
        "hint_en": "A person who protects a place or people from danger.",
        "hint_th": "เจ้าหน้าที่ตรวจตราความปลอดภัย ยืนเฝ้าหน้าทางเข้าออกเพื่อป้องกันเหตุร้าย"
    },
    {
        "word": "COACH",
        "length": 5,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "ผู้ฝึกสอน",
        "hint_en": "An instructor who trains an athletic team or individual sport player.",
        "hint_th": "ผู้เป่านกหวีดคอยวางแผนกลยุทธ์และเคี่ยวเข็ญฝีมือนักกีฬาข้างสนาม"
    },
    {
        "word": "PRIEST",
        "length": 6,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "นักบวช",
        "hint_en": "An ordained minister having authority to perform religious rites.",
        "hint_th": "ผู้นำประกอบพิธีกรรมทางศาสนาและเทศนาสั่งสอนธรรมะในโบสถ์หรือวิหาร"
    },
    {
        "word": "SAILOR",
        "length": 6,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "กะลาสี",
        "hint_en": "A person whose work is navigating or working on a sea vessel.",
        "hint_th": "ลูกเรือผู้ร่วมออกเดินทางรอนแรมฟันฝ่าเกลียวคลื่นกลางมหาสมุทรอันกว้างใหญ่"
    },
    {
        "word": "CASHIER",
        "length": 7,
        "category": "Occupations",
        "difficulty": "Basic",
        "translation_th": "พนักงานแคชเชียร์",
        "hint_en": "A worker handling payments and giving receipts in a store.",
        "hint_th": "ผู้ยืนอยู่หลังเคาน์เตอร์ ยิงบาร์โค้ดสินค้า รับชำระเงิน และทอนเงินสดให้ลูกค้า"
    },
    {
        "word": "VENDOR",
        "length": 6,
        "category": "Occupations",
        "difficulty": "Intermediate",
        "translation_th": "พ่อค้าแม่ค้า",
        "hint_en": "A person who sells goods, especially on the street or market stall.",
        "hint_th": "ผู้เปิดแผงขายของริมทางหรือในตลาดนัด คอยร้องเรียกลูกค้ามาอุดหนุนสินค้า"
    },

    # ==================== EVERYDAY ITEMS (40 words) ====================
    {
        "word": "CHAIR",
        "length": 5,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "เก้าอี้",
        "hint_en": "A piece of furniture with four legs and a backrest for one person.",
        "hint_th": "เฟอร์นิเจอร์สี่ขามีพนักพิง สำหรับให้คนหย่อนก้นลงนั่งพักผ่อน"
    },
    {
        "word": "TABLE",
        "length": 5,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "โต๊ะ",
        "hint_en": "A piece of furniture with a flat top and one or more legs.",
        "hint_th": "เฟอร์นิเจอร์พื้นผิวราบเรียบมีขาตั้ง ใช้สำหรับวางสิ่งของหรือนั่งรับประทานอาหาร"
    },
    {
        "word": "MIRROR",
        "length": 6,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "กระจกเงา",
        "hint_en": "A reflective surface that bounces light to show your reflection.",
        "hint_th": "แผ่นผิวสะท้อนแสงสำหรับส่องตรวจดูความเรียบร้อยของใบหน้าและการแต่งตัว"
    },
    {
        "word": "CLOCK",
        "length": 5,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "นาฬิกาแขวน",
        "hint_en": "An instrument hung on a wall to measure and indicate the time.",
        "hint_th": "เครื่องบอกเวลาทรงกลมหรือเหลี่ยมที่ติดอยู่บนฝาผนังบ้าน มีเข็มสั้นเข็มยาว"
    },
    {
        "word": "WATCH",
        "length": 5,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "นาฬิกาข้อมือ",
        "hint_en": "A small timepiece strapped to a person's wrist.",
        "hint_th": "เครื่องบอกเวลาเรือนกะทัดรัดที่สวมรัดไว้รอบแขน สะดวกต่อการก้มมองเวลา"
    },
    {
        "word": "WALLET",
        "length": 6,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "กระเป๋าสตางค์",
        "hint_en": "A small flat folding case used for carrying money and bank cards.",
        "hint_th": "กระเป๋าพกพาขนาดพับได้ ใช้เก็บธนบัตร เหรียญ และบัตรประชาชนในกระเป๋ากางเกง"
    },
    {
        "word": "PURSE",
        "length": 5,
        "category": "Everyday Items",
        "difficulty": "Intermediate",
        "translation_th": "กระเป๋าถือ",
        "hint_en": "A small bag carried by hand used especially by women.",
        "hint_th": "เครื่องประดับกระเป๋าใบย่อมสำหรับสุภาพสตรีใช้พกพาเครื่องสำอางและของจุกจิก"
    },
    {
        "word": "UMBRELLA",
        "length": 8,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "ร่ม",
        "hint_en": "A folding canopy mounted on a central rod used for rain or sun.",
        "hint_th": "อุปกรณ์พับกางได้ มีด้ามจับและผืนผ้าโค้งป้องกันละอองหยดน้ำฟ้าและแสงแดดแผดเผา"
    },
    {
        "word": "BOTTLE",
        "length": 6,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "ขวดน้ำ",
        "hint_en": "A container with a narrow neck used for storing liquids.",
        "hint_th": "ภาชนะทรงกระบอกคอดแคบ มีฝาเกลียวปิด ใช้บรรจุเครื่องดื่มพกพาไปดื่มระหว่างวัน"
    },
    {
        "word": "GLASS",
        "length": 5,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "แก้วน้ำ",
        "hint_en": "A drinking vessel made of transparent brittle material.",
        "hint_th": "ภาชนะโปร่งใสเปราะบาง ตกแตกง่าย ใช้รินเครื่องดื่มเย็นๆ ดื่มดับกระหาย"
    },
    {
        "word": "PLATE",
        "length": 5,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "จาน",
        "hint_en": "A flat round dish from which food is served or eaten.",
        "hint_th": "ภาชนะก้นแบนทรงกลมสำหรับตักอาหารคาวหวานใส่ไว้รับประทานบนโต๊ะ"
    },
    {
        "word": "SPOON",
        "length": 5,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "ช้อน",
        "hint_en": "A utensil with a small shallow bowl used for eating or stirring.",
        "hint_th": "เครื่องใช้บนโต๊ะอาหารปลายมนทรงเว้า ใช้ตักของเหลวหรือกับข้าวเข้าปาก"
    },
    {
        "word": "FORK",
        "length": 4,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "ส้อม",
        "hint_en": "An eating utensil with two or more prongs used for lifting food.",
        "hint_th": "อุปกรณ์ทานอาหารที่มีซี่แหลม ใช้จิ้มเส้นหรือเนื้อสัตว์คู่กับช้อน"
    },
    {
        "word": "KNIFE",
        "length": 5,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "มีด",
        "hint_en": "A cutting tool consisting of a sharp blade attached to a handle.",
        "hint_th": "อุปกรณ์โลหะคมกริบมีที่จับกระชับมือ ใช้หั่น ซอย หรือแล่เนื้อสัตว์ในครัว"
    },
    {
        "word": "TOWEL",
        "length": 5,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "ผ้าขนหนู",
        "hint_en": "An absorbent cloth used for drying or wiping the body.",
        "hint_th": "ผืนผ้าเนื้อนุ่มซึมซับน้ำได้ดี ใช้เช็ดหยดน้ำตามตัวและผมให้แห้งหลังอาบน้ำ"
    },
    {
        "word": "BLANKET",
        "length": 7,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "ผ้าห่ม",
        "hint_en": "A large piece of thick fabric used on a bed for warmth.",
        "hint_th": "ผืนผ้าหนานุ่มขนาดใหญ่ที่คลุมตัวเวลานอนเพื่อสร้างความอบอุ่นสบายยามค่ำคืน"
    },
    {
        "word": "PILLOW",
        "length": 6,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "หมอน",
        "hint_en": "A soft cushion used to support the head while sleeping.",
        "hint_th": "เครื่องนอนนุ่มฟูสำหรับหนุนศีรษะและลำคอให้หลับสบายตลอดคืน"
    },
    {
        "word": "CANDLE",
        "length": 6,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "เทียนไข",
        "hint_en": "A cylinder of wax with an embedded wick that gives light when burned.",
        "hint_th": "แท่งขี้ผึ้งมีไส้อยู่ตรงกลาง จุดไฟแล้วให้แสงสว่างสีส้มอบอุ่นยามไฟดับ"
    },
    {
        "word": "SCISSORS",
        "length": 8,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "กรรไกร",
        "hint_en": "An instrument with two pivoted cutting blades operated by hand.",
        "hint_th": "อุปกรณ์ตัดวัสดุมีสองคมประกบกัน ขยับด้ามจับเข้าออกเพื่อตัดกระดาษหรือผ้า"
    },
    {
        "word": "COMB",
        "length": 4,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "หวี",
        "hint_en": "A strip of plastic with a row of teeth used for untangling hair.",
        "hint_th": "อุปกรณ์มีซี่เรียงเป็นแถว ใช้สางเส้นผมไม่ให้พันกันและจัดทรงให้เรียบสวย"
    },
    {
        "word": "BRUSH",
        "length": 5,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "แปรง",
        "hint_en": "An implement with bristles used for cleaning, painting, or grooming.",
        "hint_th": "ด้ามจับติดขนแข็ง ใช้ขัดถูทำความสะอาดคราบสกปรกหรือปัดฝุ่น"
    },
    {
        "word": "SOAP",
        "length": 4,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "สบู่",
        "hint_en": "A substance used with water for washing and cleansing the skin.",
        "hint_th": "ก้อนมีฟองนุ่มละมุนกลิ่นหอม ชโลมฟอกผิวกายเพื่อชำระล้างสิ่งสกปรกเวลาอาบน้ำ"
    },
    {
        "word": "SHAMPOO",
        "length": 7,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "แชมพู",
        "hint_en": "A liquid soap preparation for washing the hair.",
        "hint_th": "น้ำยาทำความสะอาดเส้นผมและหนังศีรษะ ชโลมแล้วเกิดฟองหนานุ่มและกลิ่นหอม"
    },
    {
        "word": "ERASER",
        "length": 6,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "ยางลบ",
        "hint_en": "A piece of rubber used for removing pencil marks from paper.",
        "hint_th": "ก้อนเนื้อหยุ่นใช้ถูขจัดรอยขีดเขียนสีดำออกจากหน้าสมุดเมื่อเขียนผิด"
    },
    {
        "word": "PENCIL",
        "length": 6,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "ดินสอ",
        "hint_en": "An instrument for writing with a graphite shaft inside wood.",
        "hint_th": "แท่งไม้เหลาไส้คาร์บอนสีเทาดำ ใช้ขีดเขียนหรือวาดรูปลบออกง่าย"
    },
    {
        "word": "NOTEBOOK",
        "length": 8,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "สมุดบันทึก",
        "hint_en": "A book of blank or ruled pages for writing notes.",
        "hint_th": "เล่มกระดาษมีเส้นบรรทัดเข้าเล่มสวยงาม ใช้จดเนื้อหาบทเรียนหรือข้อความสำคัญ"
    },
    {
        "word": "BACKPACK",
        "length": 8,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "กระเป๋าเป้",
        "hint_en": "A bag with shoulder straps carried on a person's back.",
        "hint_th": "กระเป๋าสะพายหลังสองสาย เหมาะสำหรับใส่อุปกรณ์การเรียนหรือสัมภาระเดินป่า"
    },
    {
        "word": "KEYBOARD",
        "length": 8,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "คีย์บอร์ด",
        "hint_en": "A panel of keys used to operate and input letters into a computer.",
        "hint_th": "แผงปุ่มกดตัวอักษรและตัวเลข ใช้เคาะป้อนข้อมูลเข้าสู่หน้าจอคอมพิวเตอร์"
    },
    {
        "word": "MOUSE",
        "length": 5,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "เมาส์",
        "hint_en": "A hand-operated electronic device that controls the computer cursor.",
        "hint_th": "อุปกรณ์จับกระชับมือ เลื่อนไปมาบนแผ่นรองเพื่อคลิกเลือกสิ่งต่างๆ บนจอคอมพิวเตอร์"
    },
    {
        "word": "SCREEN",
        "length": 6,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "หน้าจอ",
        "hint_en": "The flat display surface of a television, monitor, or phone.",
        "hint_th": "แผ่นกระจกแสดงภาพดิจิทัลและตัวหนังสือของโทรทัศน์หรือโทรศัพท์มือถือ"
    },
    {
        "word": "CAMERA",
        "length": 6,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "กล้องถ่ายรูป",
        "hint_en": "A device for recording visual images in the form of photographs.",
        "hint_th": "อุปกรณ์บันทึกความทรงจำ มีเลนส์และปุ่มชัตเตอร์กดเพื่อเก็บภาพนิ่ง"
    },
    {
        "word": "HEADSET",
        "length": 7,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "หูฟังพร้อมไมค์",
        "hint_en": "A pair of headphones combined with a microphone.",
        "hint_th": "อุปกรณ์ครอบหูสองข้างมีก้านไมโครโฟนยื่นออกมา ใช้ฟังและคุยสายเล่นเกม"
    },
    {
        "word": "SPEAKER",
        "length": 7,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "ลำโพง",
        "hint_en": "An apparatus that converts electrical impulses into sound.",
        "hint_th": "กล่องขยายเสียงขับกระแสเบสและเมโลดี้ให้ดังกังวานทั่วห้อง"
    },
    {
        "word": "CHARGER",
        "length": 7,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "ที่ชาร์จแบต",
        "hint_en": "A device used to put energy into a secondary cell or rechargeable battery.",
        "hint_th": "หัวปลั๊กพร้อมสายเสียบเข้าเต้ารับ เพื่อเติมประจุพลังงานให้อุปกรณ์สื่อสาร"
    },
    {
        "word": "BATTERY",
        "length": 7,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "แบตเตอรี่",
        "hint_en": "A container consisting of cells producing an electric current.",
        "hint_th": "แหล่งกักเก็บพลังงานไฟฟ้าเคมีขนาดพกพา มีขั้วบวกและขั้วลบ"
    },
    {
        "word": "REMOTE",
        "length": 6,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "รีโมตคอนโทรล",
        "hint_en": "A handheld wireless device used to control an appliance from a distance.",
        "hint_th": "แท่งกดปุ่มไร้สาย ใช้ยิงสัญญาณอินฟราเรดเพื่อเปิดปิดแอร์หรือเปลี่ยนช่องทีวี"
    },
    {
        "word": "HEATER",
        "length": 6,
        "category": "Everyday Items",
        "difficulty": "Intermediate",
        "translation_th": "เครื่องทำความร้อน",
        "hint_en": "A device that produces heat to warm a room in cold weather.",
        "hint_th": "เครื่องใช้ไฟฟ้าปล่อยไอร้อนช่วยคลายความเหน็บหนาวในบ้านช่วงฤดูหิมะตก"
    },
    {
        "word": "FRIDGE",
        "length": 6,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "ตู้เย็น",
        "hint_en": "An appliance kept cold inside to preserve food and drinks.",
        "hint_th": "ตู้สี่เหลี่ยมปล่อยไอเย็นฉ่ำเพื่อถนอมความสดของผักผลไม้และแช่น้ำดื่ม"
    },
    {
        "word": "KETTLE",
        "length": 6,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "กาต้มน้ำ",
        "hint_en": "A metal or plastic vessel with a spout used for boiling water.",
        "hint_th": "หม้อทรงก้นกลมมีพวยกา เสียบปลั๊กแล้วต้มน้ำจนเดือดปุดๆ ภายในไม่กี่นาที"
    },
    {
        "word": "TOASTER",
        "length": 7,
        "category": "Everyday Items",
        "difficulty": "Basic",
        "translation_th": "เครื่องปิ้งขนมปัง",
        "hint_en": "An electrical appliance for toasting bread slices until brown.",
        "hint_th": "เครื่องเสียบแผ่นแป้งสองช่อง พอสุกกรอบเกรียมสีทองแล้วจะดีดตัวขึ้นมาอัตโนมัติ"
    }
]
