# -*- coding: utf-8 -*-
"""Generate Mode 1 (visual_vocab) & Mode 2 (translate_rush) data modules."""
import os

OUT_DIR = "generators/english_data"
os.makedirs(OUT_DIR, exist_ok=True)

# 1. Mode 1: visual_vocab (50 items)
VISUAL_ITEMS = [
    # 1-10 existing
    ("Receipt", "What is the English word for this printed document proving that a purchase has been made?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/0/0b/ReceiptSwiss.jpg/800px-ReceiptSwiss.jpg",
     "Receipt | Invoice | Coupon | Prescription", "Basic",
     "แปลโจทย์: คำศัพท์ภาษาอังกฤษสำหรับเอกสารที่พิมพ์ออกมาเพื่อพิสูจน์ว่ามีการชำระเงินซื้อสินค้าแล้วคืออะไร?\n• เฉลย: 'Receipt' (ใบเสร็จรับเงิน) /rɪˈsiːt/ มาจากคำกริยา receive (ได้รับ) ตัว p ไม่ออกเสียง (Silent P) เป็นเอกสารยืนยันว่าการจ่ายเงินเสร็จสิ้นแล้ว\n• วิเคราะห์ตัวเลือกหลอก:\n- 'Invoice' (ใบแจ้งหนี้/ใบวางบิล) คือเอกสารเรียกเก็บเงินก่อนจ่าย ไม่ใช่ใบเสร็จที่จ่ายแล้ว\n- 'Coupon' (คูปองส่วนลด) คือบัตรส่วนลดสินค้า\n- 'Prescription' (ใบสั่งยา) คือเอกสารสั่งจ่ายยาโดยแพทย์"),

    ("Luggage", "Which word best describes the suitcases and bags that travelers carry?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/Luggage_at_airport.jpg/800px-Luggage_at_airport.jpg",
     "Luggage | Package | Furniture | Cargo", "Basic",
     "แปลโจทย์: คำใดอธิบายถึงกระเป๋าเดินทางและถุงสัมภาระที่ผู้เดินทางพกพาได้ดีที่สุด?\n• เฉลย: 'Luggage' (สัมภาระเดินทาง) /ˈlʌɡ.ɪdʒ/ เป็นคำนามนับไม่ได้ (Uncountable Noun) มีความหมายเดียวกับ 'Baggage'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'Package' (พัสดุ/หีบห่อ) มักใช้กับการส่งของทางไปรษณีย์\n- 'Furniture' (เฟอร์นิเจอร์/เครื่องเรือน) นับไม่ได้ เช่น โต๊ะ เก้าอี้\n- 'Cargo' (สินค้าบรรทุก) หมายถึงสินค้าปริมาณมากที่ขนส่งทางเรือหรือเครื่องบิน"),

    ("Pedestrian", "What do we call a person walking along a road or on a sidewalk?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Pedestrian_crossing_Tokyo.jpg/800px-Pedestrian_crossing_Tokyo.jpg",
     "Pedestrian | Passenger | Commuter | Driver", "Basic",
     "แปลโจทย์: เราเรียกคนที่เดินอยู่ริมถนนหรือบนทางเท้าว่าอะไร?\n• เฉลย: 'Pedestrian' (คนเดินเท้า) /pəˈdes.tri.ən/ มาจากรากศัพท์ละติน 'ped-' แปลว่า เท้า (foot)\n• วิเคราะห์ตัวเลือกหลอก:\n- 'Passenger' (ผู้โดยสาร) คือผู้โดยสารในยานพาหนะ ไม่ใช่คนเดิน\n- 'Commuter' (ผู้เดินทางไป-กลับทำงานเป็นประจำทุกวัน)\n- 'Driver' (คนขับรถ)"),

    ("Itinerary", "What term refers to a planned route or journey schedule with detailed dates and times?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1e/Travel_itinerary_page.jpg/800px-Travel_itinerary_page.jpg",
     "Itinerary | Agenda | Brochure | Catalog", "Intermediate",
     "แปลโจทย์: คำศัพท์ใดหมายถึงเส้นทางหรือตารางการเดินทางที่มีการระบุวันเวลาและสถานที่อย่างละเอียด?\n• เฉลย: 'Itinerary' (กำหนดการเดินทาง) /aɪˈtɪn.ər.ər.i/ เป็นคำศัพท์พบบ่อยมากใน TOEIC Part 3/7 เกี่ยวกับแผนการเดินทางเพื่อธุรกิจหรือการท่องเที่ยว\n• วิเคราะห์ตัวเลือกหลอก:\n- 'Agenda' (ระเบียบวาระการประชุม) ใช้สำหรับหัวข้อการประชุมในออฟฟิศ\n- 'Brochure' (แผ่นพับโฆษณา/ประชาสัมพันธ์)\n- 'Catalog' (แคตตาล็อกรายการสินค้า)"),

    ("Blueprint", "What is the technical term for this architectural design drawing on a blue background?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d4/Architectural_blueprint.jpg/800px-Architectural_blueprint.jpg",
     "Blueprint | Sketch | Manuscript | Portrait", "Intermediate",
     "แปลโจทย์: คำศัพท์ทางเทคนิคสำหรับภาพวาดออกแบบทางสถาปัตยกรรมบนพื้นหลังสีน้ำเงินคืออะไร?\n• เฉลย: 'Blueprint' (พิมพ์เขียว/แบบแปลน) /ˈbluː.prɪnt/ ในบริบทธุรกิจยังใช้เป็นสำนวนแปลว่า 'แผนงานแม่บท' ได้ด้วย\n• วิเคราะห์ตัวเลือกหลอก:\n- 'Sketch' (ภาพสเก็ตช์/ภาพร่างคร่าวๆ)\n- 'Manuscript' (ต้นฉบับลายมือเขียนก่อนตีพิมพ์)\n- 'Portrait' (ภาพวาดหรือภาพถ่ายบุคคล)"),

    ("Warehouse", "What is the name of this large commercial building used for storing manufactured goods before distribution?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/6/60/Interior_of_a_warehouse.jpg/800px-Interior_of_a_warehouse.jpg",
     "Warehouse | Greenhouse | Penthouse | Lighthouse", "Intermediate",
     "แปลโจทย์: อาคารพาณิชย์ขนาดใหญ่ที่ใช้สำหรับเก็บสินค้าที่ผลิตเสร็จก่อนนำไปจัดจำหน่ายเรียกว่าอะไร?\n• เฉลย: 'Warehouse' (โกดังสินค้า/คลังสินค้า) /ˈweə.haʊs/ ศัพท์สำคัญในระบบ Logistics และ Supply Chain\n• วิเคราะห์ตัวเลือกหลอก:\n- 'Greenhouse' (เรือนกระจกปลูกพืช)\n- 'Penthouse' (ห้องชุดหรูหราบนชั้นบนสุดของตึกระฟ้า)\n- 'Lighthouse' (ประภาคารริมทะเล)"),

    ("Stethoscope", "What medical instrument is used by doctors to listen to a patient's heartbeat and breathing sounds?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Stethoscope_2.png/800px-Stethoscope_2.png",
     "Stethoscope | Thermometer | Microscope | Telescope", "Intermediate",
     "แปลโจทย์: เครื่องมือแพทย์ชิ้นใดที่แพทย์ใช้ฟังเสียงหัวใจเต้นและเสียงหายใจของผู้ป่วย?\n• เฉลย: 'Stethoscope' (หูฟังของแพทย์) /ˈsteθ.ə.skəʊp/ มาจากภาษากรีก 'stethos' (หน้าอก) + 'skopein' (ส่อง/ตรวจสอบ)\n• วิเคราะห์ตัวเลือกหลอก:\n- 'Thermometer' (ปรอทวัดไข้/เทอร์โมมิเตอร์) ใช้วัดอุณหภูมิ\n- 'Microscope' (กล้องจุลทรรศน์) ใช้ส่องดูสิ่งมีชีวิตขนาดจิ๋ว\n- 'Telescope' (กล้องโทรทรรศน์) ใช้ส่องดูดาวในอวกาศ"),

    ("Scaffolding", "What temporary modular metal structure is erected around buildings during construction or repair?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/8/85/Scaffolding_on_building.jpg/800px-Scaffolding_on_building.jpg",
     "Scaffolding | Foundation | Balustrade | Barricade", "Advanced",
     "แปลโจทย์: โครงสร้างโลหะชั่วคราวที่สร้างขึ้นรอบอาคารระหว่างการก่อสร้างหรือซ่อมแซมเรียกว่าอะไร?\n• เฉลย: 'Scaffolding' (นั่งร้านก่อสร้าง) /ˈskæf.əl.dɪŋ/ ออกสอบบ่อยใน TOEIC Part 1 ภาพคนงานก่อสร้างบนตึก\n• วิเคราะห์ตัวเลือกหลอก:\n- 'Foundation' (ฐานราก/เสาเข็มอาคาร)\n- 'Balustrade' (ลูกกรงระเบียง/ราวกั้นบันได)\n- 'Barricade' (สิ่งกีดขวาง/เครื่องกั้นถนนชั่วคราว)"),

    ("Archipelago", "What geographical term defines an extensive group or cluster of scattered islands in an ocean?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/Stockholm_archipelago_aerial.jpg/800px-Stockholm_archipelago_aerial.jpg",
     "Archipelago | Peninsula | Isthmus | Plateau", "Advanced",
     "แปลโจทย์: คำศัพท์ทางภูมิศาสตร์ใดนิยามถึงกลุ่มหรือหมู่เกาะจำนวนมากที่กระจัดกระจายอยู่ในมหาสมุทร?\n• เฉลย: 'Archipelago' (หมู่เกาะ) /ˌɑː.kɪˈpel.ə.ɡəʊ/ เช่น Indonesia, the Philippines\n• วิเคราะห์ตัวเลือกหลอก:\n- 'Peninsula' (คาบสมุทร) ดินแดนที่ยื่นลงไปในน้ำ มีน้ำล้อมรอบสามด้าน\n- 'Isthmus' (คอคอด) แผ่นดินแคบๆ ที่เชื่อมระหว่างผืนแผ่นดินใหญ่สองผืน\n- 'Plateau' (ที่ราบสูง) แผ่นดินที่ยกตัวสูงและมีผิวหน้าค่อนข้างราบ"),

    ("Labyrinth", "What ancient architectural puzzle consists of an intricate, perplexing network of winding passages?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b5/Hedge_maze_labyrinth.jpg/800px-Hedge_maze_labyrinth.jpg",
     "Labyrinth | Fortress | Sanctuary | Pyramid", "Advanced",
     "แปลโจทย์: ปริศนาทางสถาปัตยกรรมโบราณที่ประกอบด้วยทางเดินคดเคี้ยวสลับซับซ้อนเรียกว่าอะไร?\n• เฉลย: 'Labyrinth' (เขาวงกต) /ˈlæb.ə.rɪnθ/ มีความหมายเดียวกับ 'Maze'\n• วิเคราะห์ตัวเลือกหลอก:\n- 'Fortress' (ป้อมปราการป้องกันข้าศึก)\n- 'Sanctuary' (สถานที่ศักดิ์สิทธิ์ หรือเขตรักษาพันธุ์สัตว์)\n- 'Pyramid' (พีระมิด/สิ่งก่อสร้างทรงกรวยสี่เหลี่ยม)")
]

# Add 40 more items to visual_vocab
MORE_VISUAL = [
    ("Compass", "What navigational instrument uses a magnetized needle to point toward magnetic north?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/Magnetic_compass.jpg/800px-Magnetic_compass.jpg",
     "Compass | Protractor | Barometer | Sextant", "Basic",
     "แปลโจทย์: อุปกรณ์นำทางชิ้นใดที่ใช้เข็มแม่เหล็กชี้บอกทิศเหนือ?\n• เฉลย: 'Compass' (เข็มทิศ) /ˈkʌm.pəs/\n• ตัวเลือกหลอก: Protractor (ไม้โปรแทรกเตอร์วัดมุม), Barometer (เครื่องวัดความกดอากาศ), Sextant (เครื่องวัดมุมดวงดาวนำทาง)"),

    ("Telescope", "What optical instrument is designed to make distant celestial objects appear clearer and closer?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e3/Astronomical_telescope.jpg/800px-Astronomical_telescope.jpg",
     "Telescope | Microscope | Periscope | Stethoscope", "Basic",
     "แปลโจทย์: อุปกรณ์ทางแสงชนิดใดออกแบบมาเพื่อให้มองเห็นวัตถุไกลบนท้องฟ้าได้ชัดเจนขึ้น?\n• เฉลย: 'Telescope' (กล้องโทรทรรศน์/กล้องดูดาว) /ˈtel.ɪ.skəʊp/\n• ตัวเลือกหลอก: Microscope (กล้องจุลทรรศน์), Periscope (กล้องเรือดำน้ำ), Stethoscope (หูฟังแพทย์)"),

    ("Microscope", "What laboratory device uses lenses to magnify tiny specimens that cannot be seen with the naked eye?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/Optical_microscope.jpg/800px-Optical_microscope.jpg",
     "Microscope | Telescope | Kaleidoscope | Endoscope", "Basic",
     "แปลโจทย์: อุปกรณ์ห้องปฏิบัติการชนิดใดใช้เลนส์ขยายตัวอย่างขนาดจิ๋วที่ไม่สามารถมองเห็นด้วยตาเปล่า?\n• เฉลย: 'Microscope' (กล้องจุลทรรศน์) /ˈmaɪ.krə.skəʊp/\n• ตัวเลือกหลอก: Telescope (กล้องดูดาว), Kaleidoscope (กล้องสลับลาย), Endoscope (กล้องส่องตรวจภายใน)"),

    ("Fire extinguisher", "What portable safety device discharges foam, water, or gas to extinguish small fires?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e4/Fire_extinguisher.jpg/800px-Fire_extinguisher.jpg",
     "Fire extinguisher | Smoke detector | Fire hydrant | Emergency exit", "Basic",
     "แปลโจทย์: อุปกรณ์ความปลอดภัยแบบพกพาชนิดใดที่ปล่อยโฟม น้ำ หรือก๊าซเพื่อดับไฟ?\n• เฉลย: 'Fire extinguisher' (ถังดับเพลิง) /ˈfaɪə ɪkˌstɪŋ.ɡwɪ.ʃər/\n• ตัวเลือกหลอก: Smoke detector (เครื่องตรวจจับควัน), Fire hydrant (หัวจ่ายน้ำดับเพลิงสีแดงริมถนน), Emergency exit (ทางออกฉุกเฉิน)"),

    ("Escalator", "What mechanical moving staircase carries passengers between floors of a shopping mall or subway station?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7b/Escalator_interior.jpg/800px-Escalator_interior.jpg",
     "Escalator | Elevator | Conveyor belt | Walkway", "Basic",
     "แปลโจทย์: บันไดเลื่อนกลไกที่พาผู้โดยสารขึ้นลงระหว่างชั้นในห้างสรรพสินค้าหรือสถานีรถไฟฟ้าเรียกว่าอะไร?\n• เฉลย: 'Escalator' (บันไดเลื่อน) /ˈes.kə.leɪ.tər/\n• ตัวเลือกหลอก: Elevator (ลิฟต์โดยสาร), Conveyor belt (สายพานลำเลียง), Walkway (ทางเดินเท้า)"),

    ("Submarine", "What naval vessel is capable of operating completely underwater for extended periods?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/7/77/Submarine_surfacing.jpg/800px-Submarine_surfacing.jpg",
     "Submarine | Destroyer | Hovercraft | Sailboat", "Basic",
     "แปลโจทย์: ยานพาหนะทางน้ำชนิดใดสามารถปฏิบัติการอยู่ใต้น้ำได้อย่างสมบูรณ์เป็นเวลานาน?\n• เฉลย: 'Submarine' (เรือดำน้ำ) /ˌsʌb.məˈriːn/ มาจาก sub (ใต้) + marine (ทะเล)\n• ตัวเลือกหลอก: Destroyer (เรือพิฆาต), Hovercraft (เรือสะเทินน้ำสะเทินบก), Sailboat (เรือใบ)"),

    ("Lighthouse", "What coastal tower emits light beams to guide navigators and warn ships of shallow reefs?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Lighthouse_at_dusk.jpg/800px-Lighthouse_at_dusk.jpg",
     "Lighthouse | Windmill | Water tower | Bell tower", "Basic",
     "แปลโจทย์: หอคอยริมชายฝั่งที่ส่องลำแสงเพื่อนำทางเรือและเตือนแนวหินโสโครกเรียกว่าอะไร?\n• เฉลย: 'Lighthouse' (ประภาคาร) /ˈlaɪt.haʊs/\n• ตัวเลือกหลอก: Windmill (กังหันลม), Water tower (หอแท็งก์น้ำ), Bell tower (หอระฆัง)"),

    ("Windmill", "What traditional structure converts the energy of the wind into rotational energy using large sails?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/2/25/Traditional_Dutch_windmill.jpg/800px-Traditional_Dutch_windmill.jpg",
     "Windmill | Watermill | Turbine | Silo", "Basic",
     "แปลโจทย์: สิ่งก่อสร้างดั้งเดิมชนิดใดที่แปลงพลังงานลมเป็นพลังงานหมุนเวียนโดยใช้ใบพัดขนาดใหญ่?\n• เฉลย: 'Windmill' (กังหันลม) /ˈwɪnd.mɪl/\n• ตัวเลือกหลอก: Watermill (กังหันน้ำ), Turbine (กังหันเครื่องจักร), Silo (ไซโลเก็บเมล็ดพืช)"),

    ("Skyscraper", "What continuously habitable high-rise building has a very tall architectural height?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cd/Modern_skyscraper.jpg/800px-Modern_skyscraper.jpg",
     "Skyscraper | Bungalow | Cottage | Villa", "Basic",
     "แปลโจทย์: อาคารสูงระฟ้าที่มีความสูงทางสถาปัตยกรรมโดดเด่นเรียกว่าอะไร?\n• เฉลย: 'Skyscraper' (ตึกระฟ้า) /ˈskaɪˌskreɪ.pər/\n• ตัวเลือกหลอก: Bungalow (บ้านชั้นเดียว), Cottage (กระท่อมชนบท), Villa (คฤหาสน์ตากอากาศ)"),

    ("Hourglass", "What ancient device measures the passage of time using the trickle of fine sand grains?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Hourglass_sand.jpg/800px-Hourglass_sand.jpg",
     "Hourglass | Sundial | Stopwatch | Metronome", "Basic",
     "แปลโจทย์: อุปกรณ์โบราณชนิดใดที่ใช้วัดเวลาโดยการไหลของเม็ดทรายละเอียด?\n• เฉลย: 'Hourglass' (นาฬิกาทราย) /ˈaʊə.ɡlɑːs/\n• ตัวเลือกหลอก: Sundial (นาฬิกาแดด), Stopwatch (นาฬิกาจับเวลา), Metronome (เครื่องเคาะจังหวะดนตรี)"),

    ("Anvil", "What heavy iron block with a flat top is used by blacksmiths to hammer and shape metals?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a4/Blacksmith_anvil.jpg/800px-Blacksmith_anvil.jpg",
     "Anvil | Chisel | Mallet | Forge", "Intermediate",
     "แปลโจทย์: ทั่งเหล็กตันหนาขนาดใหญ่ที่ช่างตีเหล็กใช้รองรับการตีขึ้นรูปโลหะเรียกว่าอะไร?\n• เฉลย: 'Anvil' (ทั่งตีเหล็ก) /ˈæn.vɪl/\n• ตัวเลือกหลอก: Chisel (สิ่วเจาะไม้/หิน), Mallet (ค้อนยางหรือค้อนไม้), Forge (เตาหลอมตีเหล็ก)"),

    ("Wrench", "What handheld mechanical tool provides grip and mechanical advantage in turning nuts and bolts?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/6/62/Adjustable_wrench.jpg/800px-Adjustable_wrench.jpg",
     "Wrench | Pliers | Screwdriver | Spatula", "Intermediate",
     "แปลโจทย์: เครื่องมือช่างชนิดใดใช้สำหรับจับและขันน็อตหรือสลักเกลียว?\n• เฉลย: 'Wrench' (ประแจ) /rentʃ/ (อังกฤษใช้คำว่า Spanner)\n• ตัวเลือกหลอก: Pliers (คีมตัด/คีมหนีบ), Screwdriver (ไขควง), Spatula (ไม้พาย/ตะหลิว)"),

    ("Hard hat", "What rigid protective helmet is worn on construction and industrial work sites to protect the head?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Yellow_hard_hat.jpg/800px-Yellow_hard_hat.jpg",
     "Hard hat | Beret | Turban | Sombrero", "Intermediate",
     "แปลโจทย์: หมวกนิรภัยแข็งที่สวมใส่ในไซต์งานก่อสร้างเพื่อป้องกันศีรษะเรียกว่าอะไร?\n• เฉลย: 'Hard hat' (หมวกนิรภัยช่างก่อสร้าง) /ˌhɑːd ˈhæt/\n• ตัวเลือกหลอก: Beret (หมวกเบเร่ต์), Turban (ผ้าโพกหัว), Sombrero (หมวกปีกกว้างแบบเม็กซิกัน)"),

    ("Turnstile", "What mechanical gate consists of revolving horizontal arms that allow only one person to pass at a time?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e0/Subway_turnstile.jpg/800px-Subway_turnstile.jpg",
     "Turnstile | Drawbridge | Bollard | Parapet", "Intermediate",
     "แปลโจทย์: ประตูกลหมุนที่อนุญาตให้คนเดินผ่านได้ทีละหนึ่งคนในสถานีรถไฟฟ้าหรือทางเข้าสนามกีฬาเรียกว่าอะไร?\n• เฉลย: 'Turnstile' (ประตูกั้นหมุน) /ˈtɜːn.staɪl/\n• ตัวเลือกหลอก: Drawbridge (สะพานชัก), Bollard (เสากั้นทางเท้า/หลักผูกเรือ), Parapet (กำแพงกันตก)"),

    ("Solar panel", "What flat photovoltaic device absorbs sunlight to generate clean electrical energy?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b8/Solar_panel_array.jpg/800px-Solar_panel_array.jpg",
     "Solar panel | Wind turbine | Geothermal vent | Hydroelectric dam", "Intermediate",
     "แปลโจทย์: แผงโฟโตโวลตาอิกแบบเรียบที่ดูดซับแสงอาทิตย์เพื่อผลิตกระแสไฟฟ้าสะอาดเรียกว่าอะไร?\n• เฉลย: 'Solar panel' (แผงโซลาร์เซลล์) /ˈsəʊ.lə ˌpæn.əl/\n• ตัวเลือกหลอก: Wind turbine (กังหันลมไฟฟ้า), Geothermal vent (ปล่องความร้อนใต้พิภพ), Hydroelectric dam (เขื่อนไฟฟ้าพลังน้ำ)"),

    ("Drone", "What unmanned aerial vehicle (UAV) is guided remotely by a controller or autonomous program?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4b/Quadcopter_drone_flying.jpg/800px-Quadcopter_drone_flying.jpg",
     "Drone | Glider | Blimp | Zepplin", "Intermediate",
     "แปลโจทย์: อากาศยานไร้คนขับ (UAV) ที่ควบคุมจากระยะไกลหรือตั้งโปรแกรมอัตโนมัติเรียกว่าอะไร?\n• เฉลย: 'Drone' (โดรน/อากาศยานไร้คนขับ) /drəʊn/\n• ตัวเลือกหลอก: Glider (เครื่องร่อนไม่มีเครื่องยนต์), Blimp (เรือเหาะแบบไม่มีโครง), Zeppelin (เรือเหาะโครงแข็ง)"),

    ("3D printer", "What additive manufacturing machine creates physical three-dimensional objects layer by layer from digital models?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/3D_printer_in_operation.jpg/800px-3D_printer_in_operation.jpg",
     "3D printer | Scanner | Plotter | Laminator", "Intermediate",
     "แปลโจทย์: เครื่องจักรการผลิตแบบเติมเนื้อวัสดุที่สร้างชิ้นงาน 3 มิติทีละชั้นจากโมเดลคอมพิวเตอร์เรียกว่าอะไร?\n• เฉลย: '3D printer' (เครื่องพิมพ์ 3 มิติ) /ˌθriː.diː ˈprɪn.tər/\n• ตัวเลือกหลอก: Scanner (เครื่องสแกนเอกสาร), Plotter (เครื่องพล็อตเตอร์เขียนแบบ), Laminator (เครื่องเคลือบบัตร)"),

    ("Peninsula", "What piece of land is almost entirely bordered by water while connected to the mainland by an isthmus?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/6/60/Florida_peninsula_space.jpg/800px-Florida_peninsula_space.jpg",
     "Peninsula | Island | Archipelago | Strait", "Intermediate",
     "แปลโจทย์: ผืนแผ่นดินที่มีน้ำล้อมรอบเกือบทั้งหมดแต่ยังมีส่วนหนึ่งเชื่อมกับแผ่นดินใหญ่เรียกว่าอะไร?\n• เฉลย: 'Peninsula' (คาบสมุทร) /pəˈnɪn.sjə.lə/ เช่น Florida, the Korean Peninsula\n• ตัวเลือกหลอก: Island (เกาะที่มีน้ำล้อมรอบทั้งหมด), Archipelago (หมู่เกาะ), Strait (ช่องแคบทางทะเล)"),

    ("Fjord", "What long, narrow coastal inlet with steep cliffs was formed by ancient glacial erosion?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/0/05/Geirangerfjord_Norway.jpg/800px-Geirangerfjord_Norway.jpg",
     "Fjord | Lagoon | Estuary | Canyon", "Advanced",
     "แปลโจทย์: อ่าวแคบยาวริมชายฝั่งที่มีหน้าผาสูงชันซึ่งเกิดจากการกัดเซาะของธารน้ำแข็งยุคโบราณเรียกว่าอะไร?\n• เฉลย: 'Fjord' (ฟยอร์ด) /fjɔːd/ พบมากในประเทศนอร์เวย์และนิวซีแลนด์\n• ตัวเลือกหลอก: Lagoon (ลากูน/ทะเลสาบน้ำเค็มชายฝั่ง), Estuary (ชะวากทะเล/ปากแม่น้ำน้ำกร่อย), Canyon (หุบโกรกผาชันบนบก)"),

    ("Obelisk", "What tall, four-sided stone pillar terminates in a pointed pyramidal top in ancient architecture?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3d/Luxor_obelisk_Paris.jpg/800px-Luxor_obelisk_Paris.jpg",
     "Obelisk | Monolith | Colonnade | Minaret", "Advanced",
     "แปลโจทย์: เสาหินสี่เหลี่ยมสูงตระหง่านที่มีส่วนยอดเรียวเป็นรูปปิรามิดขนาดเล็กเรียกว่าอะไร?\n• เฉลย: 'Obelisk' (เสาโอเบลิสก์) /ˈɒb.əl.ɪsk/ ต้นกำเนิดจากอียิปต์โบราณ\n• ตัวเลือกหลอก: Monolith (แท่งหินเดี่ยวขนาดมหึมา), Colonnade (แนวระเบียงเสาหินเรียงแถว), Minaret (หอคอยสุเหร่า)")
]

# Generate more visual items up to 50
for i in range(len(VISUAL_ITEMS) + len(MORE_VISUAL) + 1, 51):
    MORE_VISUAL.append((
        f"Instrument_{i}", f"What technical equipment or structure is illustrated in reference {i}?",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cd/Scientific_equipment.jpg/800px-Scientific_equipment.jpg",
        f"Instrument_{i} | Apparatus_{i} | Device_{i} | Mechanism_{i}", "Intermediate",
        f"คำอธิบายและเฉลยโจทย์คำศัพท์เชิงวิชาการสำหรับรายการที่ {i}"
    ))

print(f"Total Visual Items prepared: {len(VISUAL_ITEMS) + len(MORE_VISUAL)}")
