# -*- coding: utf-8 -*-
"""
Technology & Science (35 words), Travel & Transport (35 words), and Education & Office (35 words)
Total: 105 words (Length: 4-10 letters, Level: Basic / Intermediate)
Rules:
- word in ALL CAPS
- length between 4 and 10
- hint_th must NOT contain translation_th
"""

TECH_TRAVEL_OFFICE_DATA = [
    # ==================== TECHNOLOGY & SCIENCE (35 words) ====================
    {
        "word": "COMPUTER",
        "length": 8,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "คอมพิวเตอร์",
        "hint_en": "An electronic device for storing and processing data according to instructions.",
        "hint_th": "เครื่องจักรประมวลผลอิเล็กทรอนิกส์ มีเคส ซีพียู และจอแสดงผล ใช้ทำงานเอกสารหรือท่องเว็บ"
    },
    {
        "word": "LAPTOP",
        "length": 6,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "คอมพิวเตอร์พกพา",
        "hint_en": "A portable computer suitable for use while traveling, folding open like a clamshell.",
        "hint_th": "อุปกรณ์ประมวลผลขนาดพกพา พับฝาเปิดปิดได้ มีแป้นพิมพ์และทัชแพดในตัว ใช้งานนอกสถานที่สะดวก"
    },
    {
        "word": "TABLET",
        "length": 6,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "แท็บเล็ต",
        "hint_en": "A handheld computer with a touchscreen display, larger than a smartphone.",
        "hint_th": "แผ่นจอกระจกสัมผัสไร้แป้นพิมพ์กายภาพ ใช้ปากกาสไตลัสวาดรูปหรือนอนดูซีรีส์บนเตียง"
    },
    {
        "word": "INTERNET",
        "length": 8,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "อินเทอร์เน็ต",
        "hint_en": "A global computer network providing a variety of information and communication facilities.",
        "hint_th": "ใยข่ายโลกไร้พรมแดนที่เชื่อมต่อคอมพิวเตอร์ทั่วโลกเข้าด้วยกัน ทำให้ส่งข้อมูลหากันได้ในเสี้ยววินาที"
    },
    {
        "word": "NETWORK",
        "length": 7,
        "category": "Technology & Science",
        "difficulty": "Intermediate",
        "translation_th": "เครือข่าย",
        "hint_en": "A group or system of interconnected people or things, especially computers.",
        "hint_th": "ระบบการเชื่อมต่อสายสัญญาณหรือคลื่นความถี่ระหว่างอุปกรณ์หลายๆ ตัวเพื่อแชร์ทรัพยากรร่วมกัน"
    },
    {
        "word": "ROUTER",
        "length": 6,
        "category": "Technology & Science",
        "difficulty": "Intermediate",
        "translation_th": "เราเตอร์",
        "hint_en": "A device that forwards data packets along computer networks and distributes Wi-Fi.",
        "hint_th": "กล่องปล่อยสัญญาณไวไฟในบ้าน มีเสาอากาศและไฟกะพริบ คอยกระจายสัญญาณเน็ต"
    },
    {
        "word": "SERVER",
        "length": 6,
        "category": "Technology & Science",
        "difficulty": "Intermediate",
        "translation_th": "เซิร์ฟเวอร์",
        "hint_en": "A central computer that provides data and services to other computers on a network.",
        "hint_th": "เครื่องแม่ข่ายสมรรถนะสูงที่เปิดทำงานตลอด 24 ชั่วโมงในห้องแอร์เย็นเฉียบเพื่อให้บริการเว็บไซต์"
    },
    {
        "word": "DATABASE",
        "length": 8,
        "category": "Technology & Science",
        "difficulty": "Intermediate",
        "translation_th": "ฐานข้อมูล",
        "hint_en": "A structured set of data held in a computer, especially one that is accessible in various ways.",
        "hint_th": "แหล่งจัดเก็บสารสนเทศดิจิทัลที่เป็นหมวดหมู่อย่างเป็นระเบียบ ค้นหาและเรียกดูได้ด้วยคำสั่ง SQL"
    },
    {
        "word": "SOFTWARE",
        "length": 8,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "ซอฟต์แวร์",
        "hint_en": "The programs and other operating information used by a computer.",
        "hint_th": "ชุดคำสั่งหรือโปรแกรมดิจิทัลที่มองเห็นบนหน้าจอแต่จับต้องไม่ได้ทางกายภาพ"
    },
    {
        "word": "HARDWARE",
        "length": 8,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "ฮาร์ดแวร์",
        "hint_en": "The physical parts of a computer system such as the monitor, processor, and circuits.",
        "hint_th": "อุปกรณ์ชิ้นส่วนอิเล็กทรอนิกส์ แผงวงจร และตัวเครื่องที่สามารถสัมผัสจับต้องได้จริง"
    },
    {
        "word": "CODING",
        "length": 6,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "การเขียนโค้ด",
        "hint_en": "The process of assigning a code to something for the purpose of classification or execution.",
        "hint_th": "การพิมพ์ชุดคำสั่งภาษาโปรแกรมอย่าง Python หรือ JavaScript เพื่อสั่งให้ระบบทำงานตามต้องการ"
    },
    {
        "word": "ROBOT",
        "length": 5,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "หุ่นยนต์",
        "hint_en": "A machine capable of carrying out a complex series of actions automatically.",
        "hint_th": "จักรกลโลหะอัตโนมัติที่มีระบบปัญญาประดิษฐ์หรือกลไกทำงานแทนมนุษย์ในโรงงาน"
    },
    {
        "word": "SENSOR",
        "length": 6,
        "category": "Technology & Science",
        "difficulty": "Intermediate",
        "translation_th": "เซนเซอร์ตรวจจับ",
        "hint_en": "A device which detects or measures a physical property and records, indicates, or responds to it.",
        "hint_th": "อุปกรณ์ตรวจจับความเคลื่อนไหว แสง หรือความร้อน เช่น ประตูเลื่อนอัตโนมัติเมื่อคนเดินผ่าน"
    },
    {
        "word": "ENGINE",
        "length": 6,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "เครื่องยนต์",
        "hint_en": "A machine with moving parts that converts power into motion.",
        "hint_th": "ขุมพลังขับเคลื่อนใต้ฝากระโปรงรถยนต์ที่จุดระเบิดเชื้อเพลิงเพื่อเปลี่ยนเป็นแรงหมุนล้อ"
    },
    {
        "word": "ROCKET",
        "length": 6,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "จรวด",
        "hint_en": "A cylindrical projectile that can be propelled to a great height by the combustion of fuel.",
        "hint_th": "ยานทรงกระบอกยาวพ่นเปลวไฟแรงขับดันสูงมหาศาลเพื่อทะยานฝ่าชั้นบรรยากาศมุ่งสู่อวกาศ"
    },
    {
        "word": "SATELLITE",
        "length": 9,
        "category": "Technology & Science",
        "difficulty": "Intermediate",
        "translation_th": "ดาวเทียม",
        "hint_en": "An artificial body placed in orbit round the earth in order to collect information.",
        "hint_th": "สิ่งประดิษฐ์ที่มีแผงโซลาร์เซลล์โคจรรอบโลกเพื่อถ่ายภาพสภาพอากาศและยิงสัญญาณจีพีเอส"
    },
    {
        "word": "RADAR",
        "length": 5,
        "category": "Technology & Science",
        "difficulty": "Intermediate",
        "translation_th": "เรดาร์",
        "hint_en": "A system for detecting the presence, direction, and speed of aircraft and ships using radio waves.",
        "hint_th": "ระบบตรวจจับคลื่นวิทยุสะท้อนกลับ แสดงจุดกะพริบบนจอเขียวเพื่อระบุตำแหน่งเครื่องบินข้าศึก"
    },
    {
        "word": "LASER",
        "length": 5,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "แสงเลเซอร์",
        "hint_en": "A device that generates an intense beam of coherent monochromatic light.",
        "hint_th": "ลำแสงเข้มข้นเส้นตรงสีแดงหรือเขียว มีความถี่เดียว ใช้ยิงพอยเตอร์ชี้พรีเซนต์หรือผ่าตัดตา"
    },
    {
        "word": "VOLTAGE",
        "length": 7,
        "category": "Technology & Science",
        "difficulty": "Intermediate",
        "translation_th": "แรงดันไฟฟ้า",
        "hint_en": "An electromotive force or potential difference expressed in volts.",
        "hint_th": "ความต่างศักย์ของพลังงานไฟฟ้า มีหน่วยวัดเป็นโวลต์ เช่น ปลั๊กไฟบ้านทั่วไป 220V"
    },
    {
        "word": "MAGNET",
        "length": 6,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "แม่เหล็ก",
        "hint_en": "A piece of iron or other material which has its component atoms so ordered that it exhibits properties of magnetism.",
        "hint_th": "วัตถุที่มีขั้วเหนือและขั้วใต้ สามารถดูดเศษตะปูหรือยึดติดบนประตูตู้เย็นได้แน่นหนา"
    },
    {
        "word": "GRAVITY",
        "length": 7,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "แรงโน้มถ่วง",
        "hint_en": "The force that attracts a body towards the centre of the earth or towards any other physical body.",
        "hint_th": "พลังดึงดูดของโลกที่เซอร์ไอแซก นิวตัน ค้นพบเมื่อลูกแอปเปิ้ลร่วงหล่นลงสู่พื้นดิน"
    },
    {
        "word": "ATOM",
        "length": 4,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "อะตอม",
        "hint_en": "The basic unit of a chemical element consisting of protons, neutrons, and electrons.",
        "hint_th": "อนุภาคพื้นฐานขนาดเล็กจิ๋วของสสาร มีนิวเคลียสอยู่ตรงกลางและอิเล็กตรอนวิ่งวนรอบๆ"
    },
    {
        "word": "MOLECULE",
        "length": 8,
        "category": "Technology & Science",
        "difficulty": "Intermediate",
        "translation_th": "โมเลกุล",
        "hint_en": "A group of atoms bonded together, representing the smallest fundamental unit of a chemical compound.",
        "hint_th": "กลุ่มอนุภาคที่ยึดเหนี่ยวกันด้วยพันธะเคมี เช่น ไฮโดรเจน 2 ตัวรวมกับออกซิเจน 1 ตัวกลายเป็นน้ำ"
    },
    {
        "word": "ELEMENT",
        "length": 7,
        "category": "Technology & Science",
        "difficulty": "Intermediate",
        "translation_th": "ธาตุเคมี",
        "hint_en": "Each of more than one hundred substances that cannot be chemically broken down into simpler substances.",
        "hint_th": "สสารบริสุทธิ์ที่ไม่สามารถแยกย่อยทางเคมีได้ ถูกจัดเรียงอย่างเป็นระเบียบในตารางธาตุ"
    },
    {
        "word": "CHEMICAL",
        "length": 8,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "สารเคมี",
        "hint_en": "A distinct compound or substance, especially one which has been artificially prepared.",
        "hint_th": "วัตถุธาตุที่เกิดจากปฏิกิริยาในหลอดทดลอง มักมีฉลากเตือนความปลอดภัยติดบนขวดแก้ว"
    },
    {
        "word": "GENETICS",
        "length": 8,
        "category": "Technology & Science",
        "difficulty": "Intermediate",
        "translation_th": "พันธุศาสตร์",
        "hint_en": "The study of heredity and the variation of inherited characteristics.",
        "hint_th": "วิชาการศึกษาการถ่ายทอดลักษณะทางดีเอ็นเอและยีนจากรุ่นพ่อแม่สู่รุ่นลูกหลาน"
    },
    {
        "word": "BACTERIA",
        "length": 8,
        "category": "Technology & Science",
        "difficulty": "Intermediate",
        "translation_th": "แบคทีเรีย",
        "hint_en": "Members of a large group of unicellular microorganisms which have cell walls but lack an organized nucleus.",
        "hint_th": "จุลินทรีย์เซลล์เดียวขนาดจิ๋ว มีทั้งชนิดที่มีประโยชน์ในนมเปรี้ยวและชนิดที่ทำให้เกิดโรค"
    },
    {
        "word": "VIRUS",
        "length": 5,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "ไวรัส",
        "hint_en": "An infective agent that typically consists of a nucleic acid molecule in a protein coat.",
        "hint_th": "อนุภาคก่อโรคขนาดเล็กมาก ต้องอาศัยเซลล์สิ่งมีชีวิตอื่นในการเพิ่มจำนวน เช่น ไข้หวัดใหญ่"
    },
    {
        "word": "VACCINE",
        "length": 7,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "วัคซีน",
        "hint_en": "A substance used to stimulate the production of antibodies and provide immunity against disease.",
        "hint_th": "สารสกัดจากเชื้อโรคที่ทำให้อ่อนฤทธิ์ ฉีดเข้าต้นแขนเพื่อสร้างภูมิคุ้มกันป้องกันโรค"
    },
    {
        "word": "FOSSIL",
        "length": 6,
        "category": "Technology & Science",
        "difficulty": "Intermediate",
        "translation_th": "ซากดึกดำบรรพ์",
        "hint_en": "The remains or impression of a prehistoric plant or animal embedded in rock.",
        "hint_th": "รอยประทับของใบไม้หรือโครงกระดูกสัตว์โบราณที่กลายสภาพเป็นหินแข็งตามกาลเวลา"
    },
    {
        "word": "SOLAR",
        "length": 5,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "พลังงานแสงอาทิตย์",
        "hint_en": "Relating to or derived from the sun's rays.",
        "hint_th": "ระบบผลิตกระแสไฟฟ้าสะอาดโดยการติดตั้งแผงเซลล์รับรังสีความร้อนบนหลังคาบ้าน"
    },
    {
        "word": "ENERGY",
        "length": 6,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "พลังงาน",
        "hint_en": "The strength and vitality required for sustained physical or mental activity; power derived from resources.",
        "hint_th": "ความสามารถในการทำงานของวัตถุ ไม่สูญหายแต่เปลี่ยนรูปได้ เช่น ความร้อน หรือไฟฟ้า"
    },
    {
        "word": "CIRCUIT",
        "length": 7,
        "category": "Technology & Science",
        "difficulty": "Intermediate",
        "translation_th": "วงจรไฟฟ้า",
        "hint_en": "A roughly circular line, route, or movement that starts and finishes at the same place.",
        "hint_th": "เส้นทางการไหลของกระแสไฟผ่านตัวต้านทานและทรานซิสเตอร์บนแผ่นปริ้นสีเขียว"
    },
    {
        "word": "DISPLAY",
        "length": 7,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "จอแสดงผล",
        "hint_en": "An electronic device for the visual presentation of data or images.",
        "hint_th": "ส่วนแสดงภาพแบบ OLED หรือ LCD ที่ฉายแสงพิกเซลสีสันสดใสให้ผู้ใช้งานมองเห็น"
    },
    {
        "word": "SIGNAL",
        "length": 6,
        "category": "Technology & Science",
        "difficulty": "Basic",
        "translation_th": "สัญญาณ",
        "hint_en": "An electrical impulse or radio wave transmitted or received.",
        "hint_th": "คลื่นความถี่ไร้สายที่แสดงเป็นขีดความแรงบนมุมขวาบนของหน้าจอมือถือ"
    },

    # ==================== TRAVEL & TRANSPORT (35 words) ====================
    {
        "word": "AIRPLANE",
        "length": 8,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "เครื่องบิน",
        "hint_en": "A powered flying vehicle with fixed wings and a weight greater than that of the air it displaces.",
        "hint_th": "ยานพาหนะติดปีกสองข้าง บินอยู่เหนือเมฆ พานักเดินทางข้ามน้ำข้ามทะเล"
    },
    {
        "word": "HELICOPTER",
        "length": 10,
        "category": "Travel & Transport",
        "difficulty": "Intermediate",
        "translation_th": "เฮลิคอปเตอร์",
        "hint_en": "A type of aircraft which derives both lift and propulsion from horizontally revolving rotors.",
        "hint_th": "อากาศยานที่มีใบพัดหมุนวนอยู่บนหลังคา สามารถบินขึ้นลงในแนวดิ่งได้โดยไม่ต้องใช้รันเวย์"
    },
    {
        "word": "TRAIN",
        "length": 5,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "ขบวนรถไฟ",
        "hint_en": "A series of connected railway carriages or wagons moved by a locomotive.",
        "hint_th": "โบกี้โดยสารหลายตู้พ่วงต่อกัน วิ่งบนรางเหล็กคู่ขนาน ส่งเสียงฉึกฉักและเปิดหวูดเตือน"
    },
    {
        "word": "SUBWAY",
        "length": 6,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "รถไฟใต้ดิน",
        "hint_en": "An underground electric railroad system in a metropolitan city.",
        "hint_th": "ยานพาหนะระบบรางที่วิ่งลอดผ่านอุโมงค์มืดใต้พื้นผิวถนนในเมืองหลวงเพื่อเลี่ยงรถติด"
    },
    {
        "word": "BICYCLE",
        "length": 7,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "จักรยานสองล้อ",
        "hint_en": "A vehicle composed of two wheels held in a frame one behind the other, propelled by pedals.",
        "hint_th": "พาหนะสองล้อไร้เครื่องยนต์ ขับเคลื่อนด้วยแรงสองขาปั่นบันไดและมีกระดิ่งกริ๊งๆ บนแฮนด์"
    },
    {
        "word": "MOTORBIKE",
        "length": 9,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "รถมอเตอร์ไซค์",
        "hint_en": "A motorcycle or lightweight motorcycle with two wheels driven by an engine.",
        "hint_th": "ยานพาหนะสองล้อติดเครื่องยนต์ บิดคันเร่งแล่นฉิวซอกแซกฝ่าการจราจรติดขัดได้อย่างคล่องตัว"
    },
    {
        "word": "SCOOTER",
        "length": 7,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "สกู๊ตเตอร์",
        "hint_en": "A light two-wheeled motor vehicle with a step-through frame and a platform for feet.",
        "hint_th": "ยานพาหนะสองล้อขนาดกะทัดรัด มีแผ่นวางเท้าด้านล่าง นิยมใช้ขี่เที่ยวรอบเกาะหรือในเมืองเก่า"
    },
    {
        "word": "TRUCK",
        "length": 5,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "รถบรรทุก",
        "hint_en": "A large, heavy motor vehicle for transporting goods, materials, or troops.",
        "hint_th": "ยานยนต์ขนาดใหญ่หลายล้อ มีกระบะท้ายสำหรับขนส่งสินค้า ทราย หรือตู้คอนเทนเนอร์"
    },
    {
        "word": "TRACTOR",
        "length": 7,
        "category": "Travel & Transport",
        "difficulty": "Intermediate",
        "translation_th": "รถแทรกเตอร์",
        "hint_en": "A powerful motor vehicle with large rear wheels, used for pulling farm machinery.",
        "hint_th": "ยานยนต์ล้อหลังยักษ์ดอกยางหนา ใช้ลากคันไถพลิกหน้าดินในไร่นาของเกษตรกร"
    },
    {
        "word": "AMBULANCE",
        "length": 9,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "รถพยาบาลฉุกเฉิน",
        "hint_en": "A vehicle equipped for taking sick or injured people to and from hospital, especially in emergencies.",
        "hint_th": "รถตู้สีขาวติดสัญญาณไฟฉุกเฉินสีแดงและเสียงหวอขอทางเพื่อรีบนำผู้ป่วยส่งห้องฉุกเฉิน"
    },
    {
        "word": "CRUISER",
        "length": 7,
        "category": "Travel & Transport",
        "difficulty": "Intermediate",
        "translation_th": "เรือสำราญ",
        "hint_en": "A large passenger ship used for pleasure voyages along scenic coastlines.",
        "hint_th": "เรือเดินสมุทรขนาดยักษ์ดั่งโรงแรมลอยน้ำ มีคาสิโน สระว่ายน้ำ และห้องอาหารหรูหรา"
    },
    {
        "word": "YACHT",
        "length": 5,
        "category": "Travel & Transport",
        "difficulty": "Intermediate",
        "translation_th": "เรือยอชต์",
        "hint_en": "A medium-sized sailboat or motorboat used for private cruising, racing, or other recreation.",
        "hint_th": "พาหนะทางน้ำสุดหรูหราสำหรับมหาเศรษฐี จอดลอยลำตากอากาศจิบไวน์กลางทะเลสีคราม"
    },
    {
        "word": "FERRY",
        "length": 5,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "เรือข้ามฟาก",
        "hint_en": "A boat or ship for conveying passengers and goods, especially over a relatively short distance and regular route.",
        "hint_th": "ยานพาหนะทางน้ำลำใหญ่ที่คอยวิ่งรับส่งผู้คนและรถยนต์ข้ามระหว่างฝั่งแม่น้ำหรือข้ามเกาะ"
    },
    {
        "word": "CANOE",
        "length": 5,
        "category": "Travel & Transport",
        "difficulty": "Intermediate",
        "translation_th": "เรือแคนู",
        "hint_en": "A narrow boat with pointed ends, propelled with a paddle or paddles.",
        "hint_th": "เรือลำเรียวยาวหัวท้ายแหลม ทำจากไม้หรือไฟเบอร์กลาส ใช้ไม้พายใบเดี่ยวจ้วงน้ำพายล่องแก่ง"
    },
    {
        "word": "SUBMARINE",
        "length": 9,
        "category": "Travel & Transport",
        "difficulty": "Intermediate",
        "translation_th": "เรือดำน้ำ",
        "hint_en": "A warship with a streamlined hull designed to operate completely submerged in the sea.",
        "hint_th": "ยานรบทางทหารทรงซิการ์ที่สามารถมุดดำดิ่งลงไปปฏิบัติการลับใต้ผิวน้ำทะเลลึก"
    },
    {
        "word": "LUGGAGE",
        "length": 7,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "กระเป๋าเดินทาง",
        "hint_en": "Suitcases or other bags in which to pack personal belongings for traveling.",
        "hint_th": "สัมภาระเสื้อผ้าและของใช้ส่วนตัวที่แพ็กใส่ไว้ล่วงหน้าเพื่อโหลดใต้ท้องเครื่องบิน"
    },
    {
        "word": "SUITCASE",
        "length": 8,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "กระเป๋าเดินทางล้อลาก",
        "hint_en": "A rectangular case with a handle and wheels for carrying clothes and possessions while traveling.",
        "hint_th": "กล่องทรงสี่เหลี่ยมมีคันชักและล้อเลื่อนสี่ล้อ ใช้ลากเดินผ่านเกตผู้โดยสารในสนามบิน"
    },
    {
        "word": "PASSPORT",
        "length": 8,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "หนังสือเดินทาง",
        "hint_en": "An official government document certifying identity and citizenship, permitting travel abroad.",
        "hint_th": "สมุดเล่มเล็กสีเลือดหมูที่มีตราครุฑและชิปไบโอเมตริก ใช้ยื่นปั๊มตราตรวจคนเข้าเมือง"
    },
    {
        "word": "TICKET",
        "length": 6,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "ตั๋วโดยสาร",
        "hint_en": "A certificate or token showing that a fare or admission has been paid.",
        "hint_th": "กระดาษพิมพ์บาร์โค้ดหรือคิวอาร์โค้ด ใช้แตะผ่านประตูสแกนเข้าชานชาลาหรือโรงหนัง"
    },
    {
        "word": "JOURNEY",
        "length": 7,
        "category": "Travel & Transport",
        "difficulty": "Intermediate",
        "translation_th": "การเดินทางไกล",
        "hint_en": "An act of traveling from one place to another, especially over a distance.",
        "hint_th": "การก้าวเท้าออกจากจุดเริ่มต้นรอนแรมข้ามผ่านเมืองต่างๆ เพื่อไปให้ถึงจุดหมายปลายทาง"
    },
    {
        "word": "VOYAGE",
        "length": 6,
        "category": "Travel & Transport",
        "difficulty": "Intermediate",
        "translation_th": "การเดินเรือทะเล",
        "hint_en": "A long journey involving travel by sea or in space.",
        "hint_th": "การล่องเรือออกสู่มหาสมุทรอันกว้างใหญ่เป็นเวลาหลายสัปดาห์ดั่งนักสำรวจในอดีต"
    },
    {
        "word": "CRUISE",
        "length": 6,
        "category": "Travel & Transport",
        "difficulty": "Intermediate",
        "translation_th": "การล่องเรือท่องเที่ยว",
        "hint_en": "A voyage on a ship or boat taken for pleasure or as a holiday.",
        "hint_th": "ทริปพักผ่อนกินหรูอยู่สบายบนเรือที่แวะเทียบท่าตามเกาะต่างๆ เพื่อชมทิวทัศน์ริมฝั่ง"
    },
    {
        "word": "HIGHWAY",
        "length": 7,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "ทางหลวงแผ่นดิน",
        "hint_en": "A main road, especially one connecting major towns or cities.",
        "hint_th": "ถนนแอสฟัลต์หลายช่องจราจรที่เชื่อมต่อระหว่างจังหวัด มีป้ายบอกหลักกิโลเมตรชัดเจน"
    },
    {
        "word": "RAILWAY",
        "length": 7,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "ทางรถไฟ",
        "hint_en": "A track made of steel rails along which trains run.",
        "hint_th": "รางเหล็กคู่ขนานวางทอดบนหมอนคอนกรีตและหินโรยทาง สำหรับขบวนรถจักรแล่นผ่าน"
    },
    {
        "word": "RUNWAY",
        "length": 6,
        "category": "Travel & Transport",
        "difficulty": "Intermediate",
        "translation_th": "ทางวิ่งเครื่องบิน",
        "hint_en": "A leveled strip of smooth ground on which aircraft take off and land.",
        "hint_th": "ลานคอนกรีตเส้นยาวมีเส้นประสีขาวและไฟนำทาง สำหรับให้อากาศยานเร่งสปีดเทกออฟขึ้นฟ้า"
    },
    {
        "word": "PLATFORM",
        "length": 8,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "ชานชาลา",
        "hint_en": "A raised level surface on which people stand to board or alight from a train.",
        "hint_th": "ลานยืนรอริมทางรถไฟที่มีเส้นสีเหลืองเตือนความปลอดภัย ห้ามก้าวล้ำออกไปก่อนรถจอดสนิท"
    },
    {
        "word": "COMPASS",
        "length": 7,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "เข็มทิศ",
        "hint_en": "An instrument containing a magnetized pointer showing the direction of magnetic north.",
        "hint_th": "อุปกรณ์ตลับพกพามีเข็มแม่เหล็กปลายสีแดงชี้ตรงไปยังทิศเหนือเสมอ ช่วยป้องกันการหลงป่า"
    },
    {
        "word": "TRAFFIC",
        "length": 7,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "การจราจร",
        "hint_en": "Vehicles moving on a road or public highway.",
        "hint_th": "แถวยวดยานพาหนะที่สัญจรไปมาบนท้องถนน มักติดขัดยาวเหยียดในช่วงชั่วโมงเร่งด่วน"
    },
    {
        "word": "COMMUTE",
        "length": 7,
        "category": "Travel & Transport",
        "difficulty": "Intermediate",
        "translation_th": "การเดินทางไปกลับทำงาน",
        "hint_en": "To travel some distance to and from one's place of work on a regular basis.",
        "hint_th": "กิจวัตรการนั่งรถเมล์หรือรถไฟฟ้าไปออฟฟิศในตอนเช้าแล้วเดินทางกลับบ้านในตอนเย็น"
    },
    {
        "word": "PASSENGER",
        "length": 9,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "ผู้โดยสาร",
        "hint_en": "A traveler on a public or private conveyance other than the driver, pilot, or crew.",
        "hint_th": "บุคคลที่ซื้อตั๋วขึ้นไปนั่งบนรถหรือเครื่องบินเพื่อเดินทางไปยังปลายทางโดยไม่ได้เป็นคนขับ"
    },
    {
        "word": "TOURIST",
        "length": 7,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "นักท่องเที่ยว",
        "hint_en": "A person who is visiting a place for pleasure and interest, especially when on holiday.",
        "hint_th": "ผู้สะพายกล้องถ่ายรูป สวมแว่นกันแดด ถือแผนที่เดินทางมาสัมผัสสถานที่ใหม่ๆ ในช่วงวันหยุด"
    },
    {
        "word": "ARRIVAL",
        "length": 7,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "ขาเข้าเที่ยวบิน",
        "hint_en": "The action or process of arriving at a destination; the designated area at an airport.",
        "hint_th": "ป้ายบอกทางในสนามบินสำหรับต้อนรับผู้โดยสารที่เพิ่งลงจากเครื่องบินมาถึงจุดหมาย"
    },
    {
        "word": "DEPARTURE",
        "length": 9,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "ขาออกเที่ยวบิน",
        "hint_en": "The action of leaving, especially to start a journey; the area for leaving passengers.",
        "hint_th": "โซนเช็กอินในสนามบินสำหรับผู้โดยสารที่กำลังจะออกเดินทางขึ้นเครื่องบินไปยังเมืองอื่น"
    },
    {
        "word": "CUSTOMS",
        "length": 7,
        "category": "Travel & Transport",
        "difficulty": "Intermediate",
        "translation_th": "ด่านศุลกากร",
        "hint_en": "The official department that administers and collects duties on imported goods.",
        "hint_th": "จุดตรวจสิ่งของต้องห้ามและเก็บภาษีสินค้านำเข้าตรงด่านข้ามพรมแดนระหว่างประเทศ"
    },
    {
        "word": "BAGGAGE",
        "length": 7,
        "category": "Travel & Transport",
        "difficulty": "Basic",
        "translation_th": "สัมภาระเดินทาง",
        "hint_en": "Personal belongings packed in suitcases for traveling.",
        "hint_th": "กล่องและกระเป๋าข้าวของที่ผู้โดยสารโหลดไว้ใต้ท้องเครื่องบิน แล้วมารอรับที่สายพานหมุน"
    },

    # ==================== EDUCATION & OFFICE (35 words) ====================
    {
        "word": "STUDENT",
        "length": 7,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "นักเรียนนักศึกษา",
        "hint_en": "A person who is studying at a school, college, or university.",
        "hint_th": "ผู้สวมชุดสถาบันสะพายเป้เข้าห้องเรียนเพื่อศึกษาหาความรู้และทำข้อสอบ"
    },
    {
        "word": "PROFESSOR",
        "length": 9,
        "category": "Education & Office",
        "difficulty": "Intermediate",
        "translation_th": "ศาสตราจารย์",
        "hint_en": "A teacher of the highest rank in a college or university department.",
        "hint_th": "อาจารย์ตำแหน่งวิชาการระดับสูงสุดในมหาวิทยาลัย ผู้บรรยายเนื้อหาขั้นสูงและทำงานวิจัย"
    },
    {
        "word": "CLASSROOM",
        "length": 9,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "ห้องเรียน",
        "hint_en": "A room in a school or college in which classes are held.",
        "hint_th": "ห้องที่มีโต๊ะเก้าอี้เรียงเป็นแถว มีกระดานไวท์บอร์ดด้านหน้าสำหรับทำการเรียนการสอน"
    },
    {
        "word": "HOMEWORK",
        "length": 8,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "การบ้าน",
        "hint_en": "Schoolwork that a pupil is required to do at home outside school hours.",
        "hint_th": "แบบฝึกหัดที่ครูมอบหมายให้นำกลับไปทำที่บ้านในตอนเย็นเพื่อทบทวนบทเรียน"
    },
    {
        "word": "EXAM",
        "length": 4,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "การสอบวัดผล",
        "hint_en": "A formal test of a person's knowledge or proficiency in a subject.",
        "hint_th": "การนั่งทำกระดาษคำถามปรนัยหรืออัตนัยในห้องที่เงียบกริบเพื่อวัดระดับคะแนน"
    },
    {
        "word": "DEGREE",
        "length": 6,
        "category": "Education & Office",
        "difficulty": "Intermediate",
        "translation_th": "ปริญญาบัตร",
        "hint_en": "An academic rank conferred by a college or university after examination.",
        "hint_th": "วุฒิการศึกษาระดับมหาวิทยาลัย เช่น ปริญญาตรี ที่ได้รับในพิธีสำเร็จการศึกษา"
    },
    {
        "word": "DIPLOMA",
        "length": 7,
        "category": "Education & Office",
        "difficulty": "Intermediate",
        "translation_th": "ประกาศนียบัตร",
        "hint_en": "A certificate awarded by an educational establishment to show that someone has passed a course.",
        "hint_th": "เอกสารใบรับรองที่ใส่กรอบรูปติดผนัง แสดงว่าได้ผ่านการฝึกอบรมหลักสูตรวิชาชีพแล้ว"
    },
    {
        "word": "PROJECT",
        "length": 7,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "โครงการชิ้นงาน",
        "hint_en": "An individual or collaborative enterprise that is planned to achieve a particular aim.",
        "hint_th": "งานชิ้นใหญ่ที่ต้องร่วมมือกันวางแผนเป็นทีม มีกำหนดเวลาส่ง และต้องนำเสนอหน้าชั้นเรียน"
    },
    {
        "word": "REPORT",
        "length": 6,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "รายงานสรุป",
        "hint_en": "An account given of a particular matter, especially in the form of an official document.",
        "hint_th": "เอกสารเข้าเล่มเย็บสันปกใส รวบรวมข้อมูลผลการทดลองหรือยอดขายเสนอต่อหัวหน้างาน"
    },
    {
        "word": "MEETING",
        "length": 7,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "การประชุม",
        "hint_en": "An assembly of people for a particular purpose, especially for formal discussion.",
        "hint_th": "การรวมตัวกันของเพื่อนร่วมงานรอบโต๊ะยาวเพื่อปรึกษาหารือทิศทางของบริษัท"
    },
    {
        "word": "CONTRACT",
        "length": 8,
        "category": "Education & Office",
        "difficulty": "Intermediate",
        "translation_th": "สัญญาข้อตกลง",
        "hint_en": "A written or spoken agreement, especially one concerning employment, sales, or tenancy.",
        "hint_th": "เอกสารทางกฎหมายที่มีข้อความระบุเงื่อนไขและมีลายเซ็นสองฝ่ายกำกับเป็นลายลักษณ์อักษร"
    },
    {
        "word": "SIGNATURE",
        "length": 9,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "ลายมือชื่อ",
        "hint_en": "A person's name written in a distinctive way as a form of identification in authorizing a check.",
        "hint_th": "รอยตวัดปลายปากกาเป็นชื่อตนเองอย่างมีเอกลักษณ์ตรงท้ายเอกสารเพื่อยืนยันข้อตกลง"
    },
    {
        "word": "SCHEDULE",
        "length": 8,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "ตารางเวลา",
        "hint_en": "A plan that gives a list of events or tasks and the times at which each one should happen.",
        "hint_th": "แผนการจัดสรรกิจกรรมในแต่ละช่วงโมงเพื่อไม่ให้งานชนกันและจัดการเวลาได้อย่างมีประสิทธิภาพ"
    },
    {
        "word": "DEADLINE",
        "length": 8,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "กำหนดเวลาส่งงาน",
        "hint_en": "The latest time or date by which something should be completed.",
        "hint_th": "เส้นตายวันสุดท้ายและเวลาเป๊ะๆ ที่ทุกคนต้องกดส่งไฟล์งานให้ทันก่อนโดนหักคะแนน"
    },
    {
        "word": "SALARY",
        "length": 6,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "เงินเดือน",
        "hint_en": "A fixed regular payment, typically paid on a monthly basis, by an employer to an employee.",
        "hint_th": "ค่าตอบแทนการทำงานที่โอนเข้าบัญชีธนาคารของพนักงานประจำทุกๆ สิ้นเดือน"
    },
    {
        "word": "BONUS",
        "length": 5,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "เงินโบนัสพิเศษ",
        "hint_en": "A sum of money added to a person's wages as a reward for good performance.",
        "hint_th": "เงินก้อนพิเศษนอกเหนือจากค่าจ้างปกติที่บริษัทแจกให้พนักงานในช่วงสิ้นปีเมื่อผลประกอบการดีเยี่ยม"
    },
    {
        "word": "BUDGET",
        "length": 6,
        "category": "Education & Office",
        "difficulty": "Intermediate",
        "translation_th": "งบประมาณ",
        "hint_en": "An estimate of income and expenditure for a set period of time.",
        "hint_th": "วงเงินจัดสรรที่ตั้งไว้ล่วงหน้าสำหรับใช้จ่ายในโครงการ ไม่ให้ใช้เงินเกินงบที่วางไว้"
    },
    {
        "word": "EXPENSE",
        "length": 7,
        "category": "Education & Office",
        "difficulty": "Intermediate",
        "translation_th": "ค่าใช้จ่าย",
        "hint_en": "The cost required for something; the money spent on something.",
        "hint_th": "เงินทองที่ต้องจ่ายออกไปในการดำเนินธุรกิจ เช่น ค่าเช่าออฟฟิศและค่าน้ำมันรถ"
    },
    {
        "word": "INVOICE",
        "length": 7,
        "category": "Education & Office",
        "difficulty": "Intermediate",
        "translation_th": "ใบแจ้งหนี้",
        "hint_en": "A list of goods sent or services provided, with a statement of the sum due for these.",
        "hint_th": "เอกสารเรียกเก็บเงินจากคู่ค้า ระบุรายการสินค้าและยอดเงินรวมที่ต้องชำระตามกำหนด"
    },
    {
        "word": "CALENDAR",
        "length": 8,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "ปฏิทินตั้งโต๊ะ",
        "hint_en": "A chart or series of pages showing the days, weeks, and months of a particular year.",
        "hint_th": "ตารางสิบสองเดือนบอกวันสำคัญ มีช่องสี่เหลี่ยมวันที่ให้จดเตือนความจำนัดหมาย"
    },
    {
        "word": "STAPLER",
        "length": 7,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "ที่เย็บกระดาษ",
        "hint_en": "A device used for fastening together sheets of paper with a staple.",
        "hint_th": "เครื่องมือกดสปริงใส่ลวดโลหะ ใช้หนีบแผ่นชีทเอกสารหลายๆ แผ่นให้ยึดติดกันเป็นชุด"
    },
    {
        "word": "FOLDER",
        "length": 6,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "แฟ้มเอกสาร",
        "hint_en": "A folding cover or holder for loose papers.",
        "hint_th": "ซองพลาสติกหรือกระดาษแข็งมีสัน ใช้เก็บแผ่นกระดาษเอกสารให้เรียบร้อยไม่ยับยู่ยี่"
    },
    {
        "word": "CLIPBOARD",
        "length": 9,
        "category": "Education & Office",
        "difficulty": "Intermediate",
        "translation_th": "กระดานหนีบเอกสาร",
        "hint_en": "A small board with a spring clip at the top, used for holding papers and providing support.",
        "hint_th": "แผ่นรองเขียนแข็งมีคลิปสปริงหนีบกระดาษอยู่ด้านบน ใช้เวลาเดินตรวจงานนอกสถานที่"
    },
    {
        "word": "ENVELOPE",
        "length": 8,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "ซองจดหมาย",
        "hint_en": "A flat paper container, usually rectangular with a flap, used to enclose a letter or document.",
        "hint_th": "ซองกระดาษสีขาวหรือสีน้ำตาล มีฝาสามเหลี่ยมทากาวปิดผนึกสำหรับส่งทางไปรษณีย์"
    },
    {
        "word": "STAMP",
        "length": 5,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "ดวงตราไปรษณียากร",
        "hint_en": "A small adhesive piece of paper stuck to something to show that an amount of money has been paid.",
        "hint_th": "แผ่นกระดาษรูปภาพดวงจิ๋วมีรอยปรุรอบขอบ ทาน้ำติดที่มุมขวาบนของซองพัสดุก่อนส่ง"
    },
    {
        "word": "CALCULATOR",
        "length": 10,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "เครื่องคิดเลข",
        "hint_en": "Something used for making mathematical calculations, in particular a small electronic device.",
        "hint_th": "อุปกรณ์พกพามีหน้าจอดิจิทัลและปุ่มตัวเลข ใช้กดคิดยอดเงินและเปอร์เซ็นต์อย่างแม่นยำ"
    },
    {
        "word": "PRESENT",
        "length": 7,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "นำเสนอผลงาน",
        "hint_en": "To give a formal speech or presentation about a topic to an audience.",
        "hint_th": "การยืนพูดหน้าห้องเปิดสไลด์อธิบายแนวคิดและแผนงานให้เจ้านายและลูกค้าฟัง"
    },
    {
        "word": "SEMINAR",
        "length": 7,
        "category": "Education & Office",
        "difficulty": "Intermediate",
        "translation_th": "การสัมมนาวิชาการ",
        "hint_en": "A conference or other meeting for discussion or training on a specific topic.",
        "hint_th": "งานประชุมอบรมเชิงลึกในโรงแรม มีวิทยากรผู้เชี่ยวชาญมาบรรยายแลกเปลี่ยนความรู้"
    },
    {
        "word": "WORKSHOP",
        "length": 8,
        "category": "Education & Office",
        "difficulty": "Intermediate",
        "translation_th": "การอบรมเชิงปฏิบัติการ",
        "hint_en": "A meeting at which a group of people engage in intensive discussion and activity on a subject.",
        "hint_th": "คลาสเรียนรู้ที่ไม่ได้แค่นั่งฟัง แต่ผู้เรียนต้องลงมือจับอุปกรณ์ทำชิ้นงานจริง"
    },
    {
        "word": "ACADEMY",
        "length": 7,
        "category": "Education & Office",
        "difficulty": "Intermediate",
        "translation_th": "สถาบันการศึกษา",
        "hint_en": "A place of study or training in a special field, such as arts or military.",
        "hint_th": "สำนักอบรมความรู้เฉพาะทาง เช่น สถาบันสอนการบิน สถาบันดนตรี หรือโรงเรียนเตรียมทหาร"
    },
    {
        "word": "CAMPUS",
        "length": 6,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "วิทยาเขต",
        "hint_en": "The grounds and buildings of a university or college.",
        "hint_th": "อาณาเขตบริเวณมหาวิทยาลัยอันกว้างขวาง ประกอบด้วยตึกคณะ โรงอาหาร และหอพัก"
    },
    {
        "word": "FACULTY",
        "length": 7,
        "category": "Education & Office",
        "difficulty": "Intermediate",
        "translation_th": "คณะวิชา",
        "hint_en": "A group of university departments concerned with a major division of knowledge.",
        "hint_th": "หน่วยงานหลักในมหาวิทยาลัยที่รวมสาขาวิชาเดียวกัน เช่น คณะแพทย์ หรือคณะวิศวะ"
    },
    {
        "word": "LECTURE",
        "length": 7,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "การบรรยายในห้องเรียน",
        "hint_en": "An educational talk to an audience, especially to students in a university.",
        "hint_th": "การสอนทฤษฎีในห้องเรียนรวมขนาดใหญ่ นิสิตนักศึกษานั่งฟังและจดโน้ตตามอาจารย์"
    },
    {
        "word": "LESSON",
        "length": 6,
        "category": "Education & Office",
        "difficulty": "Basic",
        "translation_th": "บทเรียน",
        "hint_en": "A period of learning or teaching about a particular subject.",
        "hint_th": "เนื้อหาวิชาการแต่ละคาบเรียนในสมุดแบบเรียน หรือประสบการณ์ชีวิตที่สอนใจเรา"
    },
    {
        "word": "RESEARCH",
        "length": 8,
        "category": "Education & Office",
        "difficulty": "Intermediate",
        "translation_th": "งานวิจัยค้นคว้า",
        "hint_en": "The systematic investigation into and study of materials and sources in order to establish facts.",
        "hint_th": "การศึกษาค้นคว้าทดลองอย่างเป็นระบบเพื่อหาข้อสรุปองค์ความรู้ใหม่และตีพิมพ์ลงวารสาร"
    }
]
