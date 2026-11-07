# -*- coding: utf-8 -*-
"""
Animals (40 words) and Food & Drinks (40 words)
Total: 80 words (Length: 4-10 letters, Level: Basic / Intermediate)
Rules:
- word in ALL CAPS
- length between 4 and 10
- hint_th must NOT contain translation_th
"""

ANIMALS_FOOD_DATA = [
    # ==================== ANIMALS (40 words) ====================
    {
        "word": "LION",
        "length": 4,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "สิงโต",
        "hint_en": "The king of the jungle with a majestic mane.",
        "hint_th": "ราชาแห่งทุ่งหญ้าสะวันนาตัวผู้จะมีแผงคอหนาดูน่าเกรงขาม"
    },
    {
        "word": "TIGER",
        "length": 5,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "เสือ",
        "hint_en": "A large wild cat with orange fur and black stripes.",
        "hint_th": "สัตว์นักล่าลายพาดกลอน เจ้าแห่งป่าดงดิบที่คำรามดังก้อง"
    },
    {
        "word": "ZEBRA",
        "length": 5,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "ม้าลาย",
        "hint_en": "An African wild animal with distinct black and white stripes.",
        "hint_th": "สัตว์กีบกินพืชแถบแอฟริกา ลำตัวมีริ้วแถบสลับขาวดำทั้งตัว"
    },
    {
        "word": "MONKEY",
        "length": 6,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "ลิง",
        "hint_en": "A playful animal with a long tail that loves swinging on trees.",
        "hint_th": "สิ่งมีชีวิตแสนซน ชอบปีนป่ายต้นไม้และชอบกินกล้วยเป็นชีวิตจิตใจ"
    },
    {
        "word": "RABBIT",
        "length": 6,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "กระต่าย",
        "hint_en": "A small furry mammal with long ears that hops around.",
        "hint_th": "สัตว์ตัวเล็กขนปุยหูยาวสองข้าง ชอบกระโดดไปมาและแทะแครอท"
    },
    {
        "word": "DOLPHIN",
        "length": 7,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "โลมา",
        "hint_en": "A highly intelligent marine mammal known for its playful jumps.",
        "hint_th": "สัตว์เลี้ยงลูกด้วยนมในทะเลแสนฉลาด มีครีบหลังและชอบกระโดดเหนือน้ำ"
    },
    {
        "word": "PENGUIN",
        "length": 7,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "เพนกวิน",
        "hint_en": "A flightless black-and-white bird that thrives in icy waters.",
        "hint_th": "นกบินไม่ได้ใส่ชุดคล้ายทักซิโด้ อาศัยอยู่ขั้วโลกใต้และว่ายน้ำจับปลาเก่งมาก"
    },
    {
        "word": "GIRAFFE",
        "length": 7,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "ยีราฟ",
        "hint_en": "The tallest living terrestrial animal with an extremely long neck.",
        "hint_th": "สิ่งมีชีวิตที่สูงที่สุดในโลก สามารถเอื้อมกินยอดไม้อยู่สูงลิบลิ่วได้อย่างสบาย"
    },
    {
        "word": "ELEPHANT",
        "length": 8,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "ช้าง",
        "hint_en": "The largest land mammal with big ears and a long flexible trunk.",
        "hint_th": "สัตว์บกยักษ์ใหญ่ใบหูกว้าง มีงวงยาวยืดหยุ่นและงาสีขาวสง่างาม"
    },
    {
        "word": "KANGAROO",
        "length": 8,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "จิงโจ้",
        "hint_en": "An Australian marsupial with strong hind legs and a pouch.",
        "hint_th": "สัตว์สัญลักษณ์แห่งแดนออสเตรเลีย มีกระเป๋าหน้าท้องสำหรับอุ้มลูกน้อยและกระโดดไปมา"
    },
    {
        "word": "EAGLE",
        "length": 5,
        "category": "Animals",
        "difficulty": "Intermediate",
        "translation_th": "อินทรี",
        "hint_en": "A majestic bird of prey with incredible eyesight and sharp talons.",
        "hint_th": "นกนักล่าเจ้าเวหา สายตาเฉียบคม บินร่อนโฉบจับเหยื่อด้วยกรงเล็บแหลมคม"
    },
    {
        "word": "PARROT",
        "length": 6,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "นกแก้ว",
        "hint_en": "A colorful tropical bird that can imitate human speech.",
        "hint_th": "สัตว์ปีกขนหลากสีสันสดใส มีจะงอยปากโค้งและสามารถเลียนเสียงมนุษย์ได้"
    },
    {
        "word": "TURTLE",
        "length": 6,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "เต่า",
        "hint_en": "A slow-moving reptile protected by a hard bony shell.",
        "hint_th": "สัตว์เลื้อยคลานอายุยืน เคลื่อนไหวช้าๆ และสามารถหดหัวเข้ากระดองแข็งได้"
    },
    {
        "word": "LIZARD",
        "length": 6,
        "category": "Animals",
        "difficulty": "Intermediate",
        "translation_th": "กิ้งก่า",
        "hint_en": "A small scaly reptile with four legs and a long tail.",
        "hint_th": "สัตว์เลื้อยคลานขนาดเล็กมีสี่ขา ผิวหนังเป็นเกล็ด บางสายพันธุ์เปลี่ยนสีพรางตัวได้"
    },
    {
        "word": "SPIDER",
        "length": 6,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "แมงมุม",
        "hint_en": "An eight-legged creature that weaves intricate webs to catch insects.",
        "hint_th": "สิ่งมีชีวิตแปดขาที่ผลิตเส้นใยชักเป็นตาข่ายดักจับแมลงกินเป็นอาหาร"
    },
    {
        "word": "BEETLE",
        "length": 6,
        "category": "Animals",
        "difficulty": "Intermediate",
        "translation_th": "ด้วง",
        "hint_en": "An insect with hard, protective front wings covering its back.",
        "hint_th": "แมลงที่มีปีกหน้าแข็งแรงประกบหลัง หลายชนิดมีเขาแหลมใช้ต่อสู้กัน"
    },
    {
        "word": "SALMON",
        "length": 6,
        "category": "Animals",
        "difficulty": "Intermediate",
        "translation_th": "ปลาแซลมอน",
        "hint_en": "A popular fish with pinkish flesh that swims upstream to spawn.",
        "hint_th": "สัตว์น้ำเนื้อสีส้มอมชมพูยอดนิยม มีพฤติกรรมว่ายทวนกระแสน้ำขึ้นไปวางไข่"
    },
    {
        "word": "SHARK",
        "length": 5,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "ฉลาม",
        "hint_en": "A fierce ocean predator with triangular fins and sharp teeth.",
        "hint_th": "นักล่าใต้ท้องทะเลลึกที่มีฟันแหลมคมหลายแถว พร้อมครีบหลังโผล่เหนือน้ำ"
    },
    {
        "word": "WHALE",
        "length": 5,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "วาฬ",
        "hint_en": "The largest mammal on Earth that breathes through a blowhole.",
        "hint_th": "สัตว์เลี้ยงลูกด้วยนมขนาดยักษ์ที่สุดในมหาสมุทร พ่นละอองน้ำขึ้นจากช่องหายใจ"
    },
    {
        "word": "OCTOPUS",
        "length": 7,
        "category": "Animals",
        "difficulty": "Intermediate",
        "translation_th": "หมึกยักษ์",
        "hint_en": "A soft-bodied sea animal with eight flexible arms lined with suckers.",
        "hint_th": "สัตว์ทะเลไร้กระดูกสันหลัง มีหนวดแปดเส้นพร้อมปุ่มดูดและพ่นหมึกสีดำเพื่อหนีศัตรู"
    },
    {
        "word": "CAMEL",
        "length": 5,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "อูฐ",
        "hint_en": "A desert animal with one or two humps storing fat.",
        "hint_th": "พาหนะกลางทะเลทราย มีหนอกเก็บไขมันไว้บนหลัง ทนต่อความแห้งแล้งได้ดีเยี่ยม"
    },
    {
        "word": "PANDA",
        "length": 5,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "แพนด้า",
        "hint_en": "A cute black-and-white bear native to China that feeds on bamboo.",
        "hint_th": "สัตว์ขนปุยสีขาวแต้มวงตาดำจากแดนมังกร ชอบนั่งเคี้ยวต้นไผ่ทั้งวัน"
    },
    {
        "word": "CHEETAH",
        "length": 7,
        "category": "Animals",
        "difficulty": "Intermediate",
        "translation_th": "ชีตาห์",
        "hint_en": "The fastest land mammal capable of incredible sprint speeds.",
        "hint_th": "สัตว์บกที่วิ่งเร็วที่สุดในโลก ลำตัวเพรียวลมมีจุดสีดำกลมทั่วตัว"
    },
    {
        "word": "GORILLA",
        "length": 7,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "กอริลลา",
        "hint_en": "A ground-dwelling, predominantly herbivorous ape native to Central Africa.",
        "hint_th": "วานรขนาดใหญ่ที่สุดในตระกูลเอป มีกล้ามเนื้อบึกบึนและชอบทุบอกแสดงพลัง"
    },
    {
        "word": "WOLF",
        "length": 4,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "หมาป่า",
        "hint_en": "A wild canine that hunts in packs and howls at the full moon.",
        "hint_th": "สัตว์นักล่าตระกูลสุนัขที่ออกล่าเป็นฝูงและชอบส่งเสียงหอนใต้แสงจันทร์"
    },
    {
        "word": "KOALA",
        "length": 5,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "โคอาลา",
        "hint_en": "An Australian marsupial with round ears that feeds on eucalyptus leaves.",
        "hint_th": "สัตว์น่ารักขนปุยจากออสเตรเลีย หูใหญ่กลม ชอบนอนเกาะต้นยูคาลิปตัส"
    },
    {
        "word": "BEAR",
        "length": 4,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "หมี",
        "hint_en": "A heavy wild mammal with thick fur that hibernates in winter.",
        "hint_th": "สัตว์ขนหนาร่างท้วมแรงเยอะ ชอบกินน้ำผึ้งและจำศีลในถ้ำตลอดฤดูหนาว"
    },
    {
        "word": "DEER",
        "length": 4,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "กวาง",
        "hint_en": "A graceful forest animal whose males usually grow branching antlers.",
        "hint_th": "สัตว์กินพืชปราดเปรียว ตัวผู้มีเขาแตกกิ่งก้านเป็นเอกลักษณ์งดงาม"
    },
    {
        "word": "SHEEP",
        "length": 5,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "แกะ",
        "hint_en": "A domesticated ruminant raised for its thick wool and milk.",
        "hint_th": "สัตว์ฟาร์มขนปุยสีขาวหนานุ่มที่มนุษย์นิยมตัดขนไปทอเป็นเสื้อกันหนาว"
    },
    {
        "word": "GOAT",
        "length": 4,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "แพะ",
        "hint_en": "A hardy animal with horns and a beard that climbs mountains well.",
        "hint_th": "สัตว์เคี้ยวเอื้องมีเคราใต้คางและมีเขาโค้ง ปีนป่ายหน้าผาชันได้อย่างคล่องแคล่ว"
    },
    {
        "word": "HORSE",
        "length": 5,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "ม้า",
        "hint_en": "A powerful four-legged animal used for riding and racing.",
        "hint_th": "สัตว์สี่เท้าฝีเท้าจัด มีแผงคอสง่างาม คนนิยมขี่และใช้เทียมเกวียน"
    },
    {
        "word": "DONKEY",
        "length": 6,
        "category": "Animals",
        "difficulty": "Intermediate",
        "translation_th": "ลา",
        "hint_en": "A domesticated mammal of the horse family with long ears.",
        "hint_th": "สัตว์คล้ายม้าแต่ตัวเล็กกว่า หูยาว อดทนสูง นิยมใช้แบกสัมภาระข้ามภูเขา"
    },
    {
        "word": "OTTER",
        "length": 5,
        "category": "Animals",
        "difficulty": "Intermediate",
        "translation_th": "นาก",
        "hint_en": "A playful semi-aquatic mammal that floats on its back.",
        "hint_th": "สัตว์ครึ่งบกครึ่งน้ำขนกันน้ำได้ ชอบนอนหงายลอยคอบนผิวน้ำและกินหอย"
    },
    {
        "word": "BEAVER",
        "length": 6,
        "category": "Animals",
        "difficulty": "Intermediate",
        "translation_th": "บีเวอร์",
        "hint_en": "A rodent known for cutting down trees and building dams across streams.",
        "hint_th": "สัตว์ฟันแทะหางแบนที่ชอบแทะลำต้นไม้มาสร้างเขื่อนกั้นทางน้ำในลำธาร"
    },
    {
        "word": "BADGER",
        "length": 6,
        "category": "Animals",
        "difficulty": "Intermediate",
        "translation_th": "แบดเจอร์",
        "hint_en": "A burrowing mammal with black and white striped markings on its face.",
        "hint_th": "สัตว์ชอบขุดโพรงใต้ดิน ใบหน้ามีแถบขาวสลับดำ นิสัยดุร้ายไม่กลัวใคร"
    },
    {
        "word": "PEACOCK",
        "length": 7,
        "category": "Animals",
        "difficulty": "Intermediate",
        "translation_th": "นกยูง",
        "hint_en": "A male bird with a magnificent iridescent fan of tail feathers.",
        "hint_th": "สัตว์ปีกตัวผู้ที่ชอบรำแพนหางสีเขียวมรกตแวววาวเพื่ออวดเสน่ห์ตัวเมีย"
    },
    {
        "word": "OSTRICH",
        "length": 7,
        "category": "Animals",
        "difficulty": "Intermediate",
        "translation_th": "นกกระจอกเทศ",
        "hint_en": "The largest and heaviest living bird that can run at high speeds.",
        "hint_th": "สัตว์ปีกขนาดใหญ่ที่สุดในโลก บินไม่ได้แต่ขายาววิ่งได้เร็วมากและวางไข่ฟองยักษ์"
    },
    {
        "word": "FLAMINGO",
        "length": 8,
        "category": "Animals",
        "difficulty": "Intermediate",
        "translation_th": "ฟลามิงโก",
        "hint_en": "A tall wading bird famous for its bright pink feathers and long legs.",
        "hint_th": "นกลุยน้ำขนสีชมพูสดใส คอยาว ขาเรียวยาว และชอบยืนกระต่ายขาเดียวพักผ่อน"
    },
    {
        "word": "FALCON",
        "length": 6,
        "category": "Animals",
        "difficulty": "Intermediate",
        "translation_th": "เหยี่ยว",
        "hint_en": "A bird of prey known for diving through the air at incredible speeds.",
        "hint_th": "นกนักล่าปีกเรียวแหลม ทิ้งดิ่งกลางเวหาโฉบจับนกตัวเล็กได้อย่างรวดเร็วเป็นเลิศ"
    },
    {
        "word": "SWAN",
        "length": 4,
        "category": "Animals",
        "difficulty": "Basic",
        "translation_th": "หงส์",
        "hint_en": "A graceful large waterbird with a long flexible neck and white plumage.",
        "hint_th": "สัตว์น้ำแสนสง่างาม ลอยคอเหนือน้ำอย่างอ่อนช้อย ขนสีขาวบริสุทธิ์คู่กับความรัก"
    },

    # ==================== FOOD & DRINKS (40 words) ====================
    {
        "word": "APPLE",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "แอปเปิ้ล",
        "hint_en": "A crisp round fruit that can be red, green, or yellow.",
        "hint_th": "ผลไม้ทรงกลมเนื้อกรอบสีแดงหรือเขียว มีคำกล่าวว่าวันละลูกช่วยให้ห่างไกลหมอ"
    },
    {
        "word": "BANANA",
        "length": 6,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "กล้วย",
        "hint_en": "A long curved tropical fruit with yellow peel and sweet flesh.",
        "hint_th": "ผลไม้ทรงโค้งยาวเปลือกสีเหลือง ปอกง่าย เนื้อหวานนุ่ม อุดมไปด้วยโพแทสเซียม"
    },
    {
        "word": "ORANGE",
        "length": 6,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "ส้ม",
        "hint_en": "A round citrus fruit packed with vitamin C and divided into segments.",
        "hint_th": "ผลไม้รสเปรี้ยวอมหวาน ผิวสีแสดสดใส แกะออกเป็นกลีบๆ ชุ่มฉ่ำชื่นใจ"
    },
    {
        "word": "MANGO",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "มะม่วง",
        "hint_en": "A sweet tropical fruit with golden flesh often eaten with sticky rice.",
        "hint_th": "ผลไม้หน้าร้อนเนื้อสีเหลืองทอง นิยมทานคู่กับข้าวเหนียวมูนราดกะทิ"
    },
    {
        "word": "PAPAYA",
        "length": 6,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "มะละกอ",
        "hint_en": "An elongated tropical fruit with orange flesh, also used in spicy salad.",
        "hint_th": "ผลไม้ผลยาว หากสุกเนื้อจะเป็นสีส้ม แต่ถ้าดิบจะนำมาสับทำส้มตำรสแซ่บ"
    },
    {
        "word": "CHERRY",
        "length": 6,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "เชอร์รี่",
        "hint_en": "A small round red stone fruit with a slender green stem.",
        "hint_th": "ผลไม้ลูกกลมสีแดงสดขนาดกะทัดรัด มีก้านเรียวยาว นิยมประดับบนหน้าเค้กวันเกิด"
    },
    {
        "word": "GRAPE",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "องุ่น",
        "hint_en": "A small round juicy fruit growing in clusters used to make wine.",
        "hint_th": "ผลไม้ลูกกลมฉ่ำน้ำที่ออกผลเป็นพวง มีทั้งพันธุ์สีเขียวและสีม่วง ใช้หมักไวน์"
    },
    {
        "word": "MELON",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "เมลอน",
        "hint_en": "A sweet juicy fruit with thick rind and fragrant green or orange flesh.",
        "hint_th": "ผลไม้เปลือกลายตาข่าย เนื้อด้านในฉ่ำหวานหอมสดชื่น ดับร้อนได้ดี"
    },
    {
        "word": "LEMON",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "เลมอน",
        "hint_en": "A sour yellow citrus fruit commonly squeezed into iced tea or lemonade.",
        "hint_th": "ผลไม้เปลือกสีเหลืองสด รสชาติเปรี้ยวจี๊ด นิยมนำน้ำมาปรุงรสเครื่องดื่มสดชื่น"
    },
    {
        "word": "PEACH",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Intermediate",
        "translation_th": "พีช",
        "hint_en": "A soft fuzzy fruit with sweet pinkish-yellow flesh and a central stone.",
        "hint_th": "ผลไม้ผิวนุ่มมีขนอ่อนบางๆ กลิ่นหอมหวานละมุน โทนสีชมพูอมส้มสุดน่ารัก"
    },
    {
        "word": "BREAD",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "ขนมปัง",
        "hint_en": "A staple baked food made of flour, water, and yeast.",
        "hint_th": "อาหารหลักยามเช้าทำจากแป้งสาลีอบจนพองฟู หอมกรุ่น ใช้ทาแยมหรือเนย"
    },
    {
        "word": "CHEESE",
        "length": 6,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "ชีส",
        "hint_en": "A dairy product made from pressed milk curds with rich savory flavor.",
        "hint_th": "ผลิตภัณฑ์แปรรูปจากน้ำนมวัว สีเหลืองนวล รสเค็มมันกลมกล่อม ยืดเยิ้มบนพิซซ่า"
    },
    {
        "word": "BUTTER",
        "length": 6,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "เนย",
        "hint_en": "A solid yellow fatty food made by churning fresh cream.",
        "hint_th": "ไขมันสีเหลืองที่ได้จากการตีครีมนม ละลายง่ายในกระทะ ใช้ทำเบเกอรี่กลิ่นหอมฟุ้ง"
    },
    {
        "word": "YOGURT",
        "length": 6,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "โยเกิร์ต",
        "hint_en": "A thick creamy food made by fermenting milk with healthy bacteria.",
        "hint_th": "ของว่างเนื้อครีมข้นรสเปรี้ยวกลมกล่อม ทำจากนมหมักจุลินทรีย์ดีต่อลำไส้"
    },
    {
        "word": "NOODLE",
        "length": 6,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "ก๋วยเตี๋ยว",
        "hint_en": "Long thin strips of dough cooked in boiling broth or stir-fried.",
        "hint_th": "อาหารเส้นยาวนุ่มที่ต้มในน้ำซุปร้อนๆ หรือนำมาผัด รับประทานด้วยตะเกียบ"
    },
    {
        "word": "PIZZA",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "พิซซ่า",
        "hint_en": "An Italian dish of flat round dough topped with tomato sauce and cheese.",
        "hint_th": "อาหารอิตาเลียนถาดกลมราดซอสมะเขือเทศ โรยหน้าด้วยเครื่องและชีสเยิ้มๆ อบจนเกรียม"
    },
    {
        "word": "BURGER",
        "length": 6,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "เบอร์เกอร์",
        "hint_en": "A grilled patty placed between halves of a round sesame bun.",
        "hint_th": "อาหารฟาสต์ฟู้ดยอดนิยม มีเนื้อบดกริลล์ประกบด้วยก้อนแป้งกลมโรยงา"
    },
    {
        "word": "SANDWICH",
        "length": 8,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "แซนด์วิช",
        "hint_en": "Two slices of bread with meat, vegetables, or cheese between them.",
        "hint_th": "อาหารจานด่วนที่สอดไส้แฮม ผักสลัด และซอส ไว้ตรงกลางระหว่างแผ่นแป้งสองแผ่น"
    },
    {
        "word": "SALAD",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "สลัด",
        "hint_en": "A cold dish of mixed fresh raw vegetables served with dressing.",
        "hint_th": "จานผักสดกรุบกรอบหลากสี คลุกเคล้าด้วยน้ำปรุงรสเพื่อสุขภาพที่ดี"
    },
    {
        "word": "SOUP",
        "length": 4,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "ซุป",
        "hint_en": "A liquid dish prepared by boiling vegetables, meat, or fish in water.",
        "hint_th": "อาหารประเภทน้ำต้มเคี่ยววัตถุดิบจนกลมกล่อม ซดคล่องคอร้อนๆ ในถ้วย"
    },
    {
        "word": "STEAK",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "สเต๊ก",
        "hint_en": "A high-quality slice of meat or fish grilled or fried at high heat.",
        "hint_th": "ชิ้นเนื้อสันเกรดพรีเมียมย่างบนเตาร้อน เลือกระดับความสุกอย่างมีเดียมแรร์ได้"
    },
    {
        "word": "SAUSAGE",
        "length": 7,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "ไส้กรอก",
        "hint_en": "Minced meat packed into a cylindrical skin and cooked.",
        "hint_th": "เนื้อสัตว์บกบดละเอียดปรุงรส บรรจุในปลอกทรงกระบอกยาวแล้วนำไปรมควันหรือทอด"
    },
    {
        "word": "BACON",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "เบคอน",
        "hint_en": "Cured pork belly cut into thin strips and fried until crispy.",
        "hint_th": "เนื้อหมูสามชั้นรมควันหั่นแผ่นบาง ทอดในกระทะจนกรอบและส่งกลิ่นหอมยั่วน้ำลาย"
    },
    {
        "word": "PANCAKE",
        "length": 7,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "แพนเค้ก",
        "hint_en": "A flat round cake made on a griddle and topped with maple syrup.",
        "hint_th": "แป้งกลมแบนทอดบนกระทะจนเป็นสีน้ำตาลทอง ราดด้วยน้ำเชื่อมเมเปิ้ลยามเช้า"
    },
    {
        "word": "WAFFLE",
        "length": 6,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "วาฟเฟิล",
        "hint_en": "A crisp batter cake baked in an iron patterned with square grids.",
        "hint_th": "ขนมอบลายตารางสี่เหลี่ยม กรอบนอกนุ่มใน เสิร์ฟคู่กับไอศกรีมหรือผลไม้สด"
    },
    {
        "word": "COOKIE",
        "length": 6,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "คุกกี้",
        "hint_en": "A small sweet baked biscuit often filled with chocolate chips.",
        "hint_th": "ขนมอบชิ้นกลมกรอบ หวานมัน นิยมโรยหน้าด้วยเม็ดช็อกโกแลตชิป"
    },
    {
        "word": "BISCUIT",
        "length": 7,
        "category": "Food & Drinks",
        "difficulty": "Intermediate",
        "translation_th": "บิสกิต",
        "hint_en": "A crisp, dry, unleavened baked bread cake.",
        "hint_th": "ขนมอบเนื้อร่วนแห้ง รสชาติเค็มมัน ทานคู่กับชายามบ่ายสไตล์อังกฤษ"
    },
    {
        "word": "COFFEE",
        "length": 6,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "กาแฟ",
        "hint_en": "A popular dark brewed beverage made from roasted beans.",
        "hint_th": "เครื่องดื่มสีเข้มกลิ่นหอมกรุ่น สกัดจากเมล็ดคั่ว มีคาเฟอีนช่วยให้ตื่นตัว"
    },
    {
        "word": "PASTA",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "พาสต้า",
        "hint_en": "Italian food made from durum wheat dough shaped into noodles or tubes.",
        "hint_th": "อาหารแป้งสาลีสัญชาติอิตาลีรูปทรงเส้นหรือเกลียว คลุกเคล้ากับซอสมะเขือเทศหรือคาโบนารา"
    },
    {
        "word": "JUICE",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "น้ำผลไม้",
        "hint_en": "The natural liquid contained in fruit or vegetables.",
        "hint_th": "เครื่องดื่มคั้นสดจากสวน รสชาติหวานสดชื่น ดื่มแก้กระหายได้ดี"
    },
    {
        "word": "MILK",
        "length": 4,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "นม",
        "hint_en": "A white liquid produced by female mammals to feed their young.",
        "hint_th": "ของเหลวสีขาวอุดมด้วยแคลเซียม ดื่มทุกวันช่วยให้กระดูกและฟันแข็งแรง"
    },
    {
        "word": "WATER",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "น้ำเปล่า",
        "hint_en": "The clear liquid without taste or smell essential for all living things.",
        "hint_th": "ของเหลวใสสะอาดไร้กลิ่น ไร้รสชาติ ขาดไม่ได้ต่อการดำรงชีวิตของสิ่งมีชีวิตทุกชนิด"
    },
    {
        "word": "BEER",
        "length": 4,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "เบียร์",
        "hint_en": "An alcoholic drink brewed from malted barley and hops with foamy head.",
        "hint_th": "เครื่องดื่มแอลกอฮอล์ฟองหนานุ่มที่หมักจากข้าวบาร์เลย์และฮอปส์ รสขมนิดๆ"
    },
    {
        "word": "WINE",
        "length": 4,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "ไวน์",
        "hint_en": "An alcoholic drink made from fermented grapes served in a stemmed glass.",
        "hint_th": "เครื่องดื่มแอลกอฮอล์ระดับพรีเมียม หมักจากพวงผลไม้สีม่วงหรือเขียว เสิร์ฟในแก้วก้านสูง"
    },
    {
        "word": "HONEY",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "น้ำผึ้ง",
        "hint_en": "A sweet golden liquid made by bees from flower nectar.",
        "hint_th": "ของเหลวสีอำพันรสหวานเจี๊ยบที่แมลงตัวลายสร้างขึ้นจากเกสรดอกไม้"
    },
    {
        "word": "SUGAR",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "น้ำตาล",
        "hint_en": "A sweet crystalline substance obtained from sugarcane or sugar beet.",
        "hint_th": "เกล็ดสีขาวละเอียดรสหวาน ได้จากการเคี่ยวน้ำอ้อย ใช้ปรุงรสอาหารและขนม"
    },
    {
        "word": "PEPPER",
        "length": 6,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "พริกไทย",
        "hint_en": "A pungent hot spice made from dried crushed peppercorns.",
        "hint_th": "เครื่องเทศเม็ดกลมกลิ่นฉุน รสเผ็ดร้อน นิยมบดโรยหน้าไข่ดาวหรือสเต๊ก"
    },
    {
        "word": "GARLIC",
        "length": 6,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "กระเทียม",
        "hint_en": "A strong-smelling bulb used in cooking with segmented cloves.",
        "hint_th": "พืชหัวกลิ่นฉุนเป็นกลีบสีขาว ใช้เจียวในน้ำมันเพื่อเพิ่มความหอมให้อาหารคาว"
    },
    {
        "word": "ONION",
        "length": 5,
        "category": "Food & Drinks",
        "difficulty": "Basic",
        "translation_th": "หอมใหญ่",
        "hint_en": "A round vegetable with pungent layers that often makes you cry when cut.",
        "hint_th": "พืชทรงกลมมีเปลือกสีน้ำตาล ซอยเป็นชั้นๆ แล้วชอบทำให้แสบตาจนน้ำตาไหล"
    },
    {
        "word": "GINGER",
        "length": 6,
        "category": "Food & Drinks",
        "difficulty": "Intermediate",
        "translation_th": "ขิง",
        "hint_en": "A spicy pungent root used as a spice and herbal medicine.",
        "hint_th": "พืชเหง้าใต้ดินรสเผ็ดซ่า นิยมนำมาต้มเป็นน้ำสมุนไพรร้อนช่วยขับลมในกระเพาะ"
    }
]
