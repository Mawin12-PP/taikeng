# -*- coding: utf-8 -*-
"""Part 1: Modes 1 & 2 (100 Questions: ENG_001 to ENG_100)."""

import os
import json
import re

TOOLS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools")
VURL_PATH = os.path.join(TOOLS_DIR, "visual_vocab_urls.json")
with open(VURL_PATH, "r", encoding="utf-8") as _vf:
    VISUAL_URLS = json.load(_vf)

PART1_QUESTIONS = []

# --- 1. visual_vocab (50 items: ENG_001 to ENG_050) ---
VISUAL_SPECS = [
    ("Receipt", "What is the English word for this printed document proving that a purchase has been made?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/0/0b/ReceiptSwiss.jpg/800px-ReceiptSwiss.jpg (ใบเสร็จรับเงิน)",
     "Receipt | Invoice | Coupon | Prescription", "Basic",
     "แปลโจทย์: คำศัพท์ภาษาอังกฤษสำหรับเอกสารที่พิมพ์ออกมาเพื่อพิสูจน์ว่ามีการชำระเงินซื้อสินค้าแล้วคืออะไร?\n• เฉลย: 'Receipt' (ใบเสร็จรับเงิน) /rɪˈsiːt/ ตัว p ไม่ออกเสียง (Silent P) เป็นเอกสารยืนยันว่าการจ่ายเงินเสร็จสิ้นแล้ว\n• ตัวเลือกหลอก: Invoice (ใบแจ้งหนี้/ใบวางบิลก่อนจ่าย), Coupon (คูปองส่วนลด), Prescription (ใบสั่งยา)"),

    ("Luggage", "Which word best describes the suitcases and bags that travelers carry?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/Luggage_at_airport.jpg/800px-Luggage_at_airport.jpg (กระเป๋าเดินทางสัมภาระ)",
     "Luggage | Package | Furniture | Cargo", "Basic",
     "แปลโจทย์: คำใดอธิบายถึงกระเป๋าเดินทางและถุงสัมภาระที่ผู้เดินทางพกพาได้ดีที่สุด?\n• เฉลย: 'Luggage' (สัมภาระเดินทาง) /ˈlʌɡ.ɪdʒ/ เป็นคำนามนับไม่ได้ มีความหมายเดียวกับ 'Baggage'\n• ตัวเลือกหลอก: Package (พัสดุไปรษณีย์), Furniture (เฟอร์นิเจอร์เครื่องเรือน), Cargo (สินค้าบรรทุกทางเรือ/เครื่องบิน)"),

    ("Pedestrian", "What do we call a person walking along a road or on a sidewalk?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Pedestrian_crossing_Tokyo.jpg/800px-Pedestrian_crossing_Tokyo.jpg (คนเดินข้ามทางม้าลาย)",
     "Pedestrian | Passenger | Commuter | Driver", "Basic",
     "แปลโจทย์: เราเรียกคนที่เดินอยู่ริมถนนหรือบนทางเท้าว่าอะไร?\n• เฉลย: 'Pedestrian' (คนเดินเท้า) /pəˈdes.tri.ən/ รากศัพท์ละติน ped- แปลว่าเท้า\n• ตัวเลือกหลอก: Passenger (ผู้โดยสารในรถ), Commuter (คนเดินทางไปกลับที่ทำงานเป็นประจำ), Driver (คนขับรถ)"),

    ("Itinerary", "What term refers to a planned route or journey schedule with detailed dates and times?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1e/Travel_itinerary_page.jpg/800px-Travel_itinerary_page.jpg (ตารางกำหนดการเดินทาง)",
     "Itinerary | Agenda | Brochure | Catalog", "Intermediate",
     "แปลโจทย์: คำศัพท์ใดหมายถึงเส้นทางหรือตารางการเดินทางที่มีการระบุวันเวลาและสถานที่อย่างละเอียด?\n• เฉลย: 'Itinerary' (กำหนดการเดินทาง) /aɪˈtɪn.ər.ər.i/ ศัพท์พบบ่อยใน TOEIC\n• ตัวเลือกหลอก: Agenda (วาระการประชุม), Brochure (แผ่นพับโฆษณา), Catalog (แคตตาล็อกสินค้า)"),

    ("Blueprint", "What is the technical term for this architectural design drawing on a blue background?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d4/Architectural_blueprint.jpg/800px-Architectural_blueprint.jpg (แบบแปลนพิมพ์เขียว)",
     "Blueprint | Sketch | Manuscript | Portrait", "Intermediate",
     "แปลโจทย์: คำศัพท์ทางเทคนิคสำหรับภาพวาดออกแบบทางสถาปัตยกรรมบนพื้นหลังสีน้ำเงินคืออะไร?\n• เฉลย: 'Blueprint' (พิมพ์เขียว/แบบแปลน) /ˈbluː.prɪnt/\n• ตัวเลือกหลอก: Sketch (ภาพสเก็ตช์ร่างคร่าวๆ), Manuscript (ต้นฉบับลายมือเขียน), Portrait (ภาพวาดบุคคล)"),

    ("Warehouse", "What is the name of this large commercial building used for storing manufactured goods before distribution?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/6/60/Interior_of_a_warehouse.jpg/800px-Interior_of_a_warehouse.jpg (คลังสินค้าโกดัง)",
     "Warehouse | Greenhouse | Penthouse | Lighthouse", "Intermediate",
     "แปลโจทย์: อาคารพาณิชย์ขนาดใหญ่ที่ใช้สำหรับเก็บสินค้าที่ผลิตเสร็จก่อนนำไปจัดจำหน่ายเรียกว่าอะไร?\n• เฉลย: 'Warehouse' (โกดังสินค้า/คลังสินค้า) /ˈweə.haʊs/\n• ตัวเลือกหลอก: Greenhouse (เรือนกระจกปลูกพืช), Penthouse (ห้องชุดหรูบนชั้นบนสุด), Lighthouse (ประภาคาร)"),

    ("Stethoscope", "What medical instrument is used by doctors to listen to a patient's heartbeat and breathing sounds?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Stethoscope_2.png/800px-Stethoscope_2.png (หูฟังของแพทย์)",
     "Stethoscope | Thermometer | Microscope | Telescope", "Intermediate",
     "แปลโจทย์: เครื่องมือแพทย์ชิ้นใดที่แพทย์ใช้ฟังเสียงหัวใจเต้นและเสียงหายใจของผู้ป่วย?\n• เฉลย: 'Stethoscope' (หูฟังของแพทย์) /ˈsteθ.ə.skəʊp/ ภาษากรีก stethos (หน้าอก) + skopein (ตรวจดู)\n• ตัวเลือกหลอก: Thermometer (ปรอทวัดไข้), Microscope (กล้องจุลทรรศน์), Telescope (กล้องโทรทรรศน์)"),

    ("Scaffolding", "What temporary modular metal structure is erected around buildings during construction or repair?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/8/85/Scaffolding_on_building.jpg/800px-Scaffolding_on_building.jpg (นั่งร้านก่อสร้างอาคาร)",
     "Scaffolding | Foundation | Balustrade | Barricade", "Advanced",
     "แปลโจทย์: โครงสร้างโลหะชั่วคราวที่สร้างขึ้นรอบอาคารระหว่างการก่อสร้างหรือซ่อมแซมเรียกว่าอะไร?\n• เฉลย: 'Scaffolding' (นั่งร้านก่อสร้าง) /ˈskæf.əl.dɪŋ/ ออกสอบบ่อยใน TOEIC Part 1 ภาพไซต์งานก่อสร้าง\n• ตัวเลือกหลอก: Foundation (ฐานรากอาคาร), Balustrade (ราวกั้นระเบียง), Barricade (เครื่องกั้นถนน)"),

    ("Archipelago", "What geographical term defines an extensive group or cluster of scattered islands in an ocean?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/Stockholm_archipelago_aerial.jpg/800px-Stockholm_archipelago_aerial.jpg (หมู่เกาะในทะเล)",
     "Archipelago | Peninsula | Isthmus | Plateau", "Advanced",
     "แปลโจทย์: คำศัพท์ทางภูมิศาสตร์ใดนิยามถึงกลุ่มหรือหมู่เกาะจำนวนมากที่กระจัดกระจายอยู่ในมหาสมุทร?\n• เฉลย: 'Archipelago' (หมู่เกาะ) /ˌɑː.kɪˈpel.ə.ɡəʊ/ เช่น Indonesia, the Philippines\n• ตัวเลือกหลอก: Peninsula (คาบสมุทร), Isthmus (คอคอด), Plateau (ที่ราบสูง)"),

    ("Labyrinth", "What ancient architectural puzzle consists of an intricate, perplexing network of winding passages?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b5/Hedge_maze_labyrinth.jpg/800px-Hedge_maze_labyrinth.jpg (เขาวงกตพุ่มไม้)",
     "Labyrinth | Fortress | Sanctuary | Pyramid", "Advanced",
     "แปลโจทย์: ปริศนาทางสถาปัตยกรรมโบราณที่ประกอบด้วยทางเดินคดเคี้ยวสลับซับซ้อนเรียกว่าอะไร?\n• เฉลย: 'Labyrinth' (เขาวงกต) /ˈlæb.ə.rɪnθ/ หรือ Maze\n• ตัวเลือกหลอก: Fortress (ป้อมปราการ), Sanctuary (สถานที่ศักดิ์สิทธิ์/เขตอนุรักษ์), Pyramid (พีระมิด)"),

    ("Compass", "What navigational instrument uses a magnetized needle to point toward magnetic north?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/Magnetic_compass.jpg/800px-Magnetic_compass.jpg (เข็มทิศนำทาง)",
     "Compass | Protractor | Barometer | Sextant", "Basic",
     "แปลโจทย์: อุปกรณ์นำทางชิ้นใดที่ใช้เข็มแม่เหล็กชี้บอกทิศเหนือ?\n• เฉลย: 'Compass' (เข็มทิศ) /ˈkʌm.pəs/\n• ตัวเลือกหลอก: Protractor (ไม้โปรแทรกเตอร์), Barometer (เครื่องวัดความกดอากาศ), Sextant (เครื่องวัดมุมดวงดาวนำทางเรือ)"),

    ("Telescope", "What optical instrument is designed to make distant celestial objects appear clearer and closer?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e3/Astronomical_telescope.jpg/800px-Astronomical_telescope.jpg (กล้องโทรทรรศน์ดูดาว)",
     "Telescope | Microscope | Periscope | Stethoscope", "Basic",
     "แปลโจทย์: อุปกรณ์ทางแสงชนิดใดออกแบบมาเพื่อให้มองเห็นวัตถุไกลบนท้องฟ้าได้ชัดเจนขึ้น?\n• เฉลย: 'Telescope' (กล้องโทรทรรศน์/กล้องดูดาว) /ˈtel.ɪ.skəʊp/\n• ตัวเลือกหลอก: Microscope (กล้องจุลทรรศน์), Periscope (กล้องเรือดำน้ำ), Stethoscope (หูฟังแพทย์)"),

    ("Microscope", "What laboratory device uses lenses to magnify tiny specimens that cannot be seen with the naked eye?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/Optical_microscope.jpg/800px-Optical_microscope.jpg (กล้องจุลทรรศน์ส่องเชื้อโรค)",
     "Microscope | Telescope | Kaleidoscope | Endoscope", "Basic",
     "แปลโจทย์: อุปกรณ์ห้องปฏิบัติการชนิดใดใช้เลนส์ขยายตัวอย่างขนาดจิ๋วที่ไม่สามารถมองเห็นด้วยตาเปล่า?\n• เฉลย: 'Microscope' (กล้องจุลทรรศน์) /ˈmaɪ.krə.skəʊp/\n• ตัวเลือกหลอก: Telescope (กล้องดูดาว), Kaleidoscope (กล้องสลับลาย), Endoscope (กล้องส่องตรวจภายใน)"),

    ("Fire extinguisher", "What portable safety device discharges foam, water, or gas to extinguish small fires?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e4/Fire_extinguisher.jpg/800px-Fire_extinguisher.jpg (ถังดับเพลิงสีแดง)",
     "Fire extinguisher | Smoke detector | Fire hydrant | Emergency exit", "Basic",
     "แปลโจทย์: อุปกรณ์ความปลอดภัยแบบพกพาชนิดใดที่ปล่อยโฟม น้ำ หรือก๊าซเพื่อดับไฟ?\n• เฉลย: 'Fire extinguisher' (ถังดับเพลิง) /ˈfaɪə ɪkˌstɪŋ.ɡwɪ.ʃər/\n• ตัวเลือกหลอก: Smoke detector (เครื่องตรวจจับควัน), Fire hydrant (หัวจ่ายน้ำดับเพลิงริมถนน), Emergency exit (ทางออกฉุกเฉิน)"),

    ("Escalator", "What mechanical moving staircase carries passengers between floors of a shopping mall or subway station?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7b/Escalator_interior.jpg/800px-Escalator_interior.jpg (บันไดเลื่อนในห้าง)",
     "Escalator | Elevator | Conveyor belt | Walkway", "Basic",
     "แปลโจทย์: บันไดเลื่อนกลไกที่พาผู้โดยสารขึ้นลงระหว่างชั้นในห้างสรรพสินค้าหรือสถานีรถไฟฟ้าเรียกว่าอะไร?\n• เฉลย: 'Escalator' (บันไดเลื่อน) /ˈes.kə.leɪ.tər/\n• ตัวเลือกหลอก: Elevator (ลิฟต์โดยสาร), Conveyor belt (สายพานลำเลียง), Walkway (ทางเดินเท้า)"),

    ("Submarine", "What naval vessel is capable of operating completely underwater for extended periods?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/7/77/Submarine_surfacing.jpg/800px-Submarine_surfacing.jpg (เรือดำน้ำกำลังโผล่พ้นน้ำ)",
     "Submarine | Destroyer | Hovercraft | Sailboat", "Basic",
     "แปลโจทย์: ยานพาหนะทางน้ำชนิดใดสามารถปฏิบัติการอยู่ใต้น้ำได้อย่างสมบูรณ์เป็นเวลานาน?\n• เฉลย: 'Submarine' (เรือดำน้ำ) /ˌsʌb.məˈriːn/ มาจาก sub (ใต้) + marine (ทะเล)\n• ตัวเลือกหลอก: Destroyer (เรือพิฆาต), Hovercraft (เรือสะเทินน้ำสะเทินบก), Sailboat (เรือใบ)"),

    ("Lighthouse", "What coastal tower emits light beams to guide navigators and warn ships of shallow reefs?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Lighthouse_at_dusk.jpg/800px-Lighthouse_at_dusk.jpg (ประภาคารริมทะเล)",
     "Lighthouse | Windmill | Water tower | Bell tower", "Basic",
     "แปลโจทย์: หอคอยริมชายฝั่งที่ส่องลำแสงเพื่อนำทางเรือและเตือนแนวหินโสโครกเรียกว่าอะไร?\n• เฉลย: 'Lighthouse' (ประภาคาร) /ˈlaɪt.haʊs/\n• ตัวเลือกหลอก: Windmill (กังหันลม), Water tower (หอแท็งก์น้ำ), Bell tower (หอระฆัง)"),

    ("Windmill", "What traditional structure converts the energy of the wind into rotational energy using large sails?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/2/25/Traditional_Dutch_windmill.jpg/800px-Traditional_Dutch_windmill.jpg (กังหันลมโบราณ)",
     "Windmill | Watermill | Turbine | Silo", "Basic",
     "แปลโจทย์: สิ่งก่อสร้างดั้งเดิมชนิดใดที่แปลงพลังงานลมเป็นพลังงานหมุนเวียนโดยใช้ใบพัดขนาดใหญ่?\n• เฉลย: 'Windmill' (กังหันลม) /ˈwɪnd.mɪl/\n• ตัวเลือกหลอก: Watermill (กังหันน้ำ), Turbine (กังหันเครื่องจักร), Silo (ไซโลเก็บเมล็ดพืช)"),

    ("Skyscraper", "What continuously habitable high-rise building has a very tall architectural height?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cd/Modern_skyscraper.jpg/800px-Modern_skyscraper.jpg (ตึกสูงระฟ้าใจกลางเมือง)",
     "Skyscraper | Bungalow | Cottage | Villa", "Basic",
     "แปลโจทย์: อาคารสูงระฟ้าที่มีความสูงทางสถาปัตยกรรมโดดเด่นเรียกว่าอะไร?\n• เฉลย: 'Skyscraper' (ตึกระฟ้า) /ˈskaɪˌskreɪ.pər/\n• ตัวเลือกหลอก: Bungalow (บ้านชั้นเดียว), Cottage (กระท่อมชนบท), Villa (คฤหาสน์ตากอากาศ)"),

    ("Hourglass", "What ancient device measures the passage of time using the trickle of fine sand grains?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Hourglass_sand.jpg/800px-Hourglass_sand.jpg (นาฬิกาทรายจับเวลา)",
     "Hourglass | Sundial | Stopwatch | Metronome", "Basic",
     "แปลโจทย์: อุปกรณ์โบราณชนิดใดที่ใช้วัดเวลาโดยการไหลของเม็ดทรายละเอียด?\n• เฉลย: 'Hourglass' (นาฬิกาทราย) /ˈaʊə.ɡlɑːs/\n• ตัวเลือกหลอก: Sundial (นาฬิกาแดด), Stopwatch (นาฬิกาจับเวลา), Metronome (เครื่องเคาะจังหวะดนตรี)"),

    ("Anvil", "What heavy iron block with a flat top is used by blacksmiths to hammer and shape metals?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a4/Blacksmith_anvil.jpg/800px-Blacksmith_anvil.jpg (ทั่งตีเหล็กช่างฝีมือ)",
     "Anvil | Chisel | Mallet | Forge", "Intermediate",
     "แปลโจทย์: ทั่งเหล็กตันหนาขนาดใหญ่ที่ช่างตีเหล็กใช้รองรับการตีขึ้นรูปโลหะเรียกว่าอะไร?\n• เฉลย: 'Anvil' (ทั่งตีเหล็ก) /ˈæn.vɪl/\n• ตัวเลือกหลอก: Chisel (สิ่วเจาะไม้/หิน), Mallet (ค้อนยางหรือค้อนไม้), Forge (เตาหลอมตีเหล็ก)"),

    ("Wrench", "What handheld mechanical tool provides grip and mechanical advantage in turning nuts and bolts?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/6/62/Adjustable_wrench.jpg/800px-Adjustable_wrench.jpg (ประแจเลื่อนขันน็อต)",
     "Wrench | Pliers | Screwdriver | Spatula", "Intermediate",
     "แปลโจทย์: เครื่องมือช่างชนิดใดใช้สำหรับจับและขันน็อตหรือสลักเกลียว?\n• เฉลย: 'Wrench' (ประแจ) /rentʃ/ (อังกฤษใช้คำว่า Spanner)\n• ตัวเลือกหลอก: Pliers (คีมหนีบ/ตัด), Screwdriver (ไขควง), Spatula (ไม้พาย/ตะหลิว)"),

    ("Hard hat", "What rigid protective helmet is worn on construction and industrial work sites to protect the head?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Yellow_hard_hat.jpg/800px-Yellow_hard_hat.jpg (หมวกนิรภัยสีเหลือง)",
     "Hard hat | Beret | Turban | Sombrero", "Intermediate",
     "แปลโจทย์: หมวกนิรภัยแข็งที่สวมใส่ในไซต์งานก่อสร้างเพื่อป้องกันศีรษะเรียกว่าอะไร?\n• เฉลย: 'Hard hat' (หมวกนิรภัยช่างก่อสร้าง) /ˌhɑːd ˈhæt/\n• ตัวเลือกหลอก: Beret (หมวกเบเร่ต์), Turban (ผ้าโพกหัว), Sombrero (หมวกปีกกว้างเม็กซิกัน)"),

    ("Turnstile", "What mechanical gate consists of revolving horizontal arms that allow only one person to pass at a time?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e0/Subway_turnstile.jpg/800px-Subway_turnstile.jpg (ประตูกลหมุนสถานีรถไฟฟ้า)",
     "Turnstile | Drawbridge | Bollard | Parapet", "Intermediate",
     "แปลโจทย์: ประตูกลหมุนที่อนุญาตให้คนเดินผ่านได้ทีละหนึ่งคนในสถานีรถไฟฟ้าเรียกว่าอะไร?\n• เฉลย: 'Turnstile' (ประตูกั้นหมุน) /ˈtɜːn.staɪl/\n• ตัวเลือกหลอก: Drawbridge (สะพานชัก), Bollard (เสากั้นทางเท้า), Parapet (กำแพงกันตก)"),

    ("Solar panel", "What flat photovoltaic device absorbs sunlight to generate clean electrical energy?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b8/Solar_panel_array.jpg/800px-Solar_panel_array.jpg (แผงโซลาร์เซลล์พลังงานแสงอาทิตย์)",
     "Solar panel | Wind turbine | Geothermal vent | Hydroelectric dam", "Intermediate",
     "แปลโจทย์: แผงโฟโตโวลตาอิกแบบเรียบที่ดูดซับแสงอาทิตย์เพื่อผลิตกระแสไฟฟ้าสะอาดเรียกว่าอะไร?\n• เฉลย: 'Solar panel' (แผงโซลาร์เซลล์) /ˈsəʊ.lə ˌpæn.əl/\n• ตัวเลือกหลอก: Wind turbine (กังหันลมไฟฟ้า), Geothermal vent (ปล่องความร้อนใต้พิภพ), Hydroelectric dam (เขื่อนไฟฟ้าพลังน้ำ)"),

    ("Drone", "What unmanned aerial vehicle (UAV) is guided remotely by a controller or autonomous program?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4b/Quadcopter_drone_flying.jpg/800px-Quadcopter_drone_flying.jpg (โดรนสี่ใบพัดบินกลางอากาศ)",
     "Drone | Glider | Blimp | Zeppelin", "Intermediate",
     "แปลโจทย์: อากาศยานไร้คนขับ (UAV) ที่ควบคุมจากระยะไกลหรือตั้งโปรแกรมอัตโนมัติเรียกว่าอะไร?\n• เฉลย: 'Drone' (โดรน/อากาศยานไร้คนขับ) /drəʊn/\n• ตัวเลือกหลอก: Glider (เครื่องร่อนไม่มีเครื่องยนต์), Blimp (เรือเหาะไม่มีโครง), Zeppelin (เรือเหาะโครงแข็ง)"),

    ("3D printer", "What additive manufacturing machine creates physical three-dimensional objects layer by layer from digital models?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/3D_printer_in_operation.jpg/800px-3D_printer_in_operation.jpg (เครื่องพิมพ์สามมิติกำลังขึ้นรูป)",
     "3D printer | Scanner | Plotter | Laminator", "Intermediate",
     "แปลโจทย์: เครื่องจักรการผลิตแบบเติมเนื้อวัสดุที่สร้างชิ้นงาน 3 มิติทีละชั้นจากโมเดลคอมพิวเตอร์เรียกว่าอะไร?\n• เฉลย: '3D printer' (เครื่องพิมพ์ 3 มิติ) /ˌθriː.diː ˈprɪn.tər/\n• ตัวเลือกหลอก: Scanner (เครื่องสแกนเนอร์), Plotter (เครื่องพล็อตเตอร์เขียนแบบ), Laminator (เครื่องเคลือบบัตร)"),

    ("Peninsula", "What piece of land is almost entirely bordered by water while connected to the mainland by an isthmus?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/6/60/Florida_peninsula_space.jpg/800px-Florida_peninsula_space.jpg (ภาพถ่ายดาวเทียมคาบสมุทร)",
     "Peninsula | Island | Archipelago | Strait", "Intermediate",
     "แปลโจทย์: ผืนแผ่นดินที่มีน้ำล้อมรอบเกือบทั้งหมดแต่ยังมีส่วนหนึ่งเชื่อมกับแผ่นดินใหญ่เรียกว่าอะไร?\n• เฉลย: 'Peninsula' (คาบสมุทร) /pəˈnɪn.sjə.lə/ เช่น Florida, Korean Peninsula\n• ตัวเลือกหลอก: Island (เกาะที่มีน้ำล้อมรอบทั้งหมด), Archipelago (หมู่เกาะ), Strait (ช่องแคบทางทะเล)"),

    ("Fjord", "What long, narrow coastal inlet with steep cliffs was formed by ancient glacial erosion?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/0/05/Geirangerfjord_Norway.jpg/800px-Geirangerfjord_Norway.jpg (ฟยอร์ดผาชันในนอร์เวย์)",
     "Fjord | Lagoon | Estuary | Canyon", "Advanced",
     "แปลโจทย์: อ่าวแคบยาวริมชายฝั่งที่มีหน้าผาสูงชันซึ่งเกิดจากการกัดเซาะของธารน้ำแข็งยุคโบราณเรียกว่าอะไร?\n• เฉลย: 'Fjord' (ฟยอร์ด) /fjɔːd/ พบมากในประเทศนอร์เวย์\n• ตัวเลือกหลอก: Lagoon (ลากูน/ทะเลสาบน้ำเค็มชายฝั่ง), Estuary (ชะวากทะเล/ปากแม่น้ำน้ำกร่อย), Canyon (หุบโกรกผาชันบนบก)"),

    ("Obelisk", "What tall, four-sided stone pillar terminates in a pointed pyramidal top in ancient architecture?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3d/Luxor_obelisk_Paris.jpg/800px-Luxor_obelisk_Paris.jpg (เสาหินโอเบลิสก์โบราณ)",
     "Obelisk | Monolith | Colonnade | Minaret", "Advanced",
     "แปลโจทย์: เสาหินสี่เหลี่ยมสูงตระหง่านที่มีส่วนยอดเรียวเป็นรูปปิรามิดขนาดเล็กเรียกว่าอะไร?\n• เฉลย: 'Obelisk' (เสาโอเบลิสก์) /ˈɒb.əl.ɪsk/ ต้นกำเนิดจากอียิปต์โบราณ\n• ตัวเลือกหลอก: Monolith (แท่งหินเดี่ยวขนาดมหึมา), Colonnade (แนวระเบียงเสาหินเรียงแถว), Minaret (หอคอยสุเหร่า)"),

    ("Parachute", "What fabric canopy fills with air to slow down the descent of a person dropping from an aircraft?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/8/82/Skydiving_parachute.jpg/800px-Skydiving_parachute.jpg (ร่มชูชีพกางกลางเวหา)",
     "Parachute | Hang glider | Trampoline | Catapult", "Basic",
     "แปลโจทย์: ผืนผ้าใบกางรับลมที่ช่วยชะลอความเร็วของผู้กระโดดลงมาจากเครื่องบินเรียกว่าอะไร?\n• เฉลย: 'Parachute' (ร่มชูชีพ) /ˈpær.ə.ʃuːt/\n• ตัวเลือกหลอก: Hang glider (แฮงไกลเดอร์), Trampoline (แทรมโพลีนกระโดดเด้ง), Catapult (เครื่องดีดหินโบราณ)"),

    ("Life jacket", "What buoyant vest is worn by boat passengers to keep them floating safely in water?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/1/18/Orange_life_jacket.jpg/800px-Orange_life_jacket.jpg (เสื้อชูชีพสีส้มสะท้อนแสง)",
     "Life jacket | Wetsuit | Raincoat | Trench coat", "Basic",
     "แปลโจทย์: เสื้อกั๊กพยุงตัวที่ผู้โดยสารเรือสวมใส่เพื่อให้ลอยตัวเหนือน้ำได้อย่างปลอดภัยเรียกว่าอะไร?\n• เฉลย: 'Life jacket' (เสื้อชูชีพ) /ˈlaɪf ˌdʒæk.ɪt/\n• ตัวเลือกหลอก: Wetsuit (ชุดดำน้ำแนบเนื้อ), Raincoat (เสื้อกันฝน), Trench coat (เสื้อโค้ตกันหนาวทรงยาว)"),

    ("Microphone", "What acoustic-to-electric transducer converts sound waves into an electrical audio signal?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/4/41/Studio_microphone.jpg/800px-Studio_microphone.jpg (ไมโครโฟนบันทึกเสียงในห้องอัด)",
     "Microphone | Speaker | Amplifier | Headphones", "Basic",
     "แปลโจทย์: อุปกรณ์ที่แปลงคลื่นเสียงในอากาศให้กลายเป็นสัญญาณไฟฟ้าเรียกว่าอะไร?\n• เฉลย: 'Microphone' (ไมโครโฟน) /ˈmaɪ.krə.fəʊn/\n• ตัวเลือกหลอก: Speaker (ลำโพงกระจายเสียง), Amplifier (เครื่องขยายเสียง), Headphones (หูฟังครอบศีรษะ)"),

    ("Projector", "What optical device projects video images onto a large presentation screen or wall?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/0/01/Digital_video_projector.jpg/800px-Digital_video_projector.jpg (เครื่องฉายโปรเจกเตอร์ในห้องประชุม)",
     "Projector | Monitor | Camera | Flashlight", "Basic",
     "แปลโจทย์: อุปกรณ์ทางแสงชนิดใดที่ฉายภาพวิดีโอขึ้นบนจอผ้าหรือผนังขนาดใหญ่?\n• เฉลย: 'Projector' (เครื่องโปรเจกเตอร์) /prəˈdʒek.tər/\n• ตัวเลือกหลอก: Monitor (หน้าจอคอมพิวเตอร์), Camera (กล้องถ่ายรูป), Flashlight (ไฟฉายพกพา)"),

    ("Barcode scanner", "What optical device captures and reads printed parallel black lines to retrieve product information?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/7/77/Handheld_barcode_scanner.jpg/800px-Handheld_barcode_scanner.jpg (เครื่องสแกนบาร์โค้ดแบบมือจับ)",
     "Barcode scanner | Credit card | Cash register | Thermal printer", "Basic",
     "แปลโจทย์: อุปกรณ์ทางแสงชนิดใดที่อ่านแถบรหัสเส้นสีดำขนานกันเพื่อดึงข้อมูลสินค้า?\n• เฉลย: 'Barcode scanner' (เครื่องสแกนบาร์โค้ด) /ˈbɑːˌkəʊd ˌskæn.ər/\n• ตัวเลือกหลอก: Credit card (บัตรเครดิต), Cash register (เครื่องคิดเงินแคชเชียร์), Thermal printer (เครื่องพิมพ์ใบเสร็จความร้อน)"),

    ("Conveyor belt", "What continuous moving band of rubber or fabric transports luggage or products across a facility?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/Conveyor_belt_system.jpg/800px-Conveyor_belt_system.jpg (สายพานลำเลียงสินค้าในโรงงาน)",
     "Conveyor belt | Escalator | Pulley | Treadmill", "Intermediate",
     "แปลโจทย์: สายพานยางหรือผ้าที่เคลื่อนที่อย่างต่อเนื่องเพื่อลำเลียงสัมภาระหรือสิ่งของในโรงงานเรียกว่าอะไร?\n• เฉลย: 'Conveyor belt' (สายพานลำเลียง) /kənˈveɪ.ə ˌbelt/\n• ตัวเลือกหลอก: Escalator (บันไดเลื่อนคนเดิน), Pulley (รอกชักของ), Treadmill (ลู่วิ่งออกกำลังกาย)"),

    ("Satellite dish", "What parabolic antenna is shaped like a bowl to transmit and receive satellite microwave signals?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8c/Parabolic_satellite_dish.jpg/800px-Parabolic_satellite_dish.jpg (จานรับสัญญาณดาวเทียมทรงพาราโบลา)",
     "Satellite dish | Solar panel | Weather vane | Lightning rod", "Intermediate",
     "แปลโจทย์: สายอากาศรูปทรงชามพาราโบลาที่ใช้ส่งและรับสัญญาณไมโครเวฟจากดาวเทียมเรียกว่าอะไร?\n• เฉลย: 'Satellite dish' (จานดาวเทียม) /ˈsæt.əl.aɪt ˌdɪʃ/\n• ตัวเลือกหลอก: Solar panel (แผงโซลาร์เซลล์), Weather vane (ศรชี้ทิศทางลม), Lightning rod (สายล่อฟ้า)"),

    ("Wind turbine", "What modern tall structure uses giant rotating blades to harness wind power and produce electricity?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/0/05/Wind_turbine_generator.jpg/800px-Wind_turbine_generator.jpg (กังหันลมผลิตไฟฟ้าขนาดใหญ่)",
     "Wind turbine | Windmill | Waterwheel | Steam engine", "Intermediate",
     "แปลโจทย์: สิ่งก่อสร้างสูงทรงเสาขนาดใหญ่ที่มีใบพัดหมุนเพื่อผลิตกระแสไฟฟ้าจากพลังงานลมเรียกว่าอะไร?\n• เฉลย: 'Wind turbine' (กังหันลมผลิตไฟฟ้า) /ˈwɪnd ˌtɜː.baɪn/\n• ตัวเลือกหลอก: Windmill (กังหันลมโม่แป้งโบราณ), Waterwheel (กังหันน้ำโบราณ), Steam engine (เครื่องจักรไอน้ำ)"),

    ("Typewriter", "What mechanical writing machine prints characters on paper when corresponding letter keys are pressed?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/4/41/Vintage_manual_typewriter.jpg/800px-Vintage_manual_typewriter.jpg (เครื่องพิมพ์ดีดโบราณ)",
     "Typewriter | Keyboard | Printing press | Calculator", "Intermediate",
     "แปลโจทย์: เครื่องจักรกลสำหรับการพิมพ์ข้อความลงบนกระดาษเมื่อกดปุ่มตัวอักษรเรียกว่าอะไร?\n• เฉลย: 'Typewriter' (เครื่องพิมพ์ดีด) /ˈtaɪpˌraɪ.tər/\n• ตัวเลือกหลอก: Keyboard (คีย์บอร์ดคอมพิวเตอร์), Printing press (แท่นพิมพ์หนังสือพิมพ์), Calculator (เครื่องคิดเลข)"),

    ("Abacus", "What ancient counting frame consists of sliding beads along rods to perform arithmetic calculations?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b3/Wooden_abacus.jpg/800px-Wooden_abacus.jpg (ลูกคิดไม้โบราณ)",
     "Abacus | Calculator | Ruler | Compass", "Intermediate",
     "แปลโจทย์: โครงนับเลขโบราณที่ประกอบด้วยลูกปัดเลื่อนไปมาบนแท่งลวดเพื่อคำนวณเลขคณิตเรียกว่าอะไร?\n• เฉลย: 'Abacus' (ลูกคิด) /ˈæb.ə.kəs/ ใช้กันแพร่หลายในเอเชียโบราณ\n• ตัวเลือกหลอก: Calculator (เครื่องคิดเลขดิจิทัล), Ruler (ไม้บรรทัด), Compass (วงเวียน/เข็มทิศ)"),

    ("Metronome", "What mechanical musical device produces a regular, ticking acoustic sound at adjustable beats per minute?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Pyramidal_metronome.jpg/800px-Pyramidal_metronome.jpg (เครื่องเคาะจังหวะดนตรีทรงพีระมิด)",
     "Metronome | Tuning fork | Chronometer | Odometer", "Intermediate",
     "แปลโจทย์: อุปกรณ์ดนตรีชนิดใดที่ส่งเสียงเคาะจังหวะเป็นจังหวะสม่ำเสมอตามจำนวนครั้งต่อนาทีที่ตั้งไว้?\n• เฉลย: 'Metronome' (เครื่องเคาะจังหวะ) /ˈmet.rə.nəʊm/\n• ตัวเลือกหลอก: Tuning fork (ส้อมเสียงเทียบเสียง), Chronometer (นาฬิกาความเที่ยงตรงสูงของเรือ), Odometer (มาตรวัดระยะทางรถยนต์)"),

    ("Aqueduct", "What ancient Roman bridge-like stone channel was constructed to convey fresh water across valleys?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Pont_du_Gard_aqueduct.jpg/800px-Pont_du_Gard_aqueduct.jpg (สะพานส่งน้ำโรมันโบราณ)",
     "Aqueduct | Viaduct | Suspension bridge | Canal", "Advanced",
     "แปลโจทย์: สิ่งก่อสร้างคล้ายสะพานหินทรงโค้งของโรมันโบราณที่สร้างขึ้นเพื่อส่งน้ำสะอาดข้ามหุบเขาเรียกว่าอะไร?\n• เฉลย: 'Aqueduct' (สะพานส่งน้ำโรมัน) /ˈæk.wɪ.dʌkt/ มาจากละติน aqua (น้ำ) + ducere (นำพา)\n• ตัวเลือกหลอก: Viaduct (สะพานรถไฟข้ามหุบเขา), Suspension bridge (สะพานแขวน), Canal (คลองขุดส่งน้ำ)"),

    ("Viaduct", "What series of arched spans carries a multi-track railway or elevated road over a wide valley or gorge?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cd/Glenfinnan_Viaduct.jpg/800px-Glenfinnan_Viaduct.jpg (สะพานทางรถไฟโค้งข้ามหุบเขา)",
     "Viaduct | Aqueduct | Causeaway | Overpass", "Advanced",
     "แปลโจทย์: โครงสร้างสะพานซุ้มโค้งยาวที่รองรับทางรถไฟหรือถนนยกระดับข้ามหุบเขากว้างเรียกว่าอะไร?\n• เฉลย: 'Viaduct' (สะพานรถไฟยกระดับข้ามหุบเขา) /ˈvaɪə.dʌkt/\n• ตัวเลือกหลอก: Aqueduct (สะพานส่งน้ำ), Causeway (ถนนยกสูงข้ามพื้นที่ชุ่มน้ำ), Overpass (สะพานลอยข้ามแยก)"),

    ("Sundial", "What ancient outdoor timepiece indicates the solar hour of the day by the shadow cast by a gnomon?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/2/22/Horizontal_sundial.jpg/800px-Horizontal_sundial.jpg (นาฬิกาแดดกลางแจ้ง)",
     "Sundial | Hourglass | Pendulum clock | Astrolabe", "Intermediate",
     "แปลโจทย์: อุปกรณ์บอกเวลาโบราณที่อาศัยเงาของเข็มแดดที่ทอดลงบนแผ่นระบุเวลาเรียกว่าอะไร?\n• เฉลย: 'Sundial' (นาฬิกาแดด) /ˈsʌn.daɪəl/\n• ตัวเลือกหลอก: Hourglass (นาฬิกาทราย), Pendulum clock (นาฬิกาลูกตุ้ม), Astrolabe (แอสโตรแลบคำนวณตำแหน่งดาว)"),

    ("Astrolabe", "What ancient astronomical inclinometer was used by medieval astronomers to navigate and tell time?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e0/Brass_astrolabe.jpg/800px-Brass_astrolabe.jpg (แผ่นดาราศาสตร์แอสโตรแลบทองเหลือง)",
     "Astrolabe | Sextant | Compass | Barometer", "Advanced",
     "แปลโจทย์: เครื่องมือดาราศาสตร์โบราณที่นักดาราศาสตร์ยุคกลางใช้คำนวณตำแหน่งดวงดาวและบอกเวลาเรียกว่าอะไร?\n• เฉลย: 'Astrolabe' (แอสโตรแลบ) /ˈæs.trə.leɪb/\n• ตัวเลือกหลอก: Sextant (เซ็กซ์แทนต์วัดมุมดาว), Compass (เข็มทิศ), Barometer (บารอมิเตอร์)"),

    ("Sextant", "What marine navigation instrument measures the angle between an astronomical object and the horizon?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/2/23/Nautical_sextant.jpg/800px-Nautical_sextant.jpg (เซ็กซ์แทนต์เดินเรือวัดมุมขอบฟ้า)",
     "Sextant | Astrolabe | Chronometer | Compass", "Advanced",
     "แปลโจทย์: อุปกรณ์การเดินเรือทางทะเลที่ใช้วัดมุมองศาระหว่างวัตถุท้องฟ้ากับเส้นขอบฟ้าเพื่อหาพิกัดละติจูดเรียกว่าอะไร?\n• เฉลย: 'Sextant' (เซ็กซ์แทนต์) /ˈsek.stənt/\n• ตัวเลือกหลอก: Astrolabe (แอสโตรแลบ), Chronometer (นาฬิกาเทียบเวลาเดินเรือ), Compass (เข็มทิศ)"),

    ("Amphitheater", "What open-air semicircular venue with tiered seating was used for theatrical performances in ancient Greece?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/4/41/Epidaurus_theater.jpg/800px-Epidaurus_theater.jpg (โรงละครกลางแจ้งครึ่งวงกลมโบราณ)",
     "Amphitheater | Colosseum | Catacomb | Forum", "Advanced",
     "แปลโจทย์: ลานแสดงละครกลางแจ้งทรงครึ่งวงกลมที่มีที่นั่งลดหลั่นเป็นชั้นๆ ในกรีซโบราณเรียกว่าอะไร?\n• เฉลย: 'Amphitheater' (อัฒจันทร์กลางแจ้ง/โรงละครครึ่งวงกลม) /ˈæm.fɪˌθɪə.tər/\n• ตัวเลือกหลอก: Colosseum (อารีน่าโคลอสเซียมวงรี), Catacomb (สุสานใต้ดิน), Forum (จัตุรัสกลางเมืองโรมัน)"),

    ("Catacomb", "What underground subterranean cemetery consists of galleries with recesses for ancestral tombs?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/Paris_catacombs.jpg/800px-Paris_catacombs.jpg (สุสานใต้ดินโครงกระดูก)",
     "Catacomb | Mausoleum | Crypt | Bunker", "Advanced",
     "แปลโจทย์: สุสานใต้ดินโบราณที่มีทางเดินคดเคี้ยวและช่องฝังศพเรียกว่าอะไร?\n• เฉลย: 'Catacomb' (สุสานใต้ดิน) /ˈkæt.ə.kuːm/ เช่น Paris Catacombs\n• ตัวเลือกหลอก: Mausoleum (สุสานขนาดใหญ่เหนือดิน), Crypt (ห้องใต้ถุนโบสถ์), Bunker (บังเกอร์หลบภัยสงคราม)"),

    ("Mausoleum", "What monumental and stately building houses a tomb or the burial chambers of notable figures?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/6/60/Taj_Mahal_mausoleum.jpg/800px-Taj_Mahal_mausoleum.jpg (ทัชมาฮาลอนุสรณ์สถานสุสาน)",
     "Mausoleum | Sanctuary | Monument | Citadel", "Advanced",
     "แปลโจทย์: อาคารอนุสรณ์สถานขนาดใหญ่ที่สร้างขึ้นเพื่อเป็นสุสานบรรจุร่างของบุคคลสำคัญเรียกว่าอะไร?\n• เฉลย: 'Mausoleum' (สุสานอนุสรณ์สถาน) /ˌmɔː.zəˈliː.əm/ เช่น Taj Mahal\n• ตัวเลือกหลอก: Sanctuary (วิหารศักดิ์สิทธิ์), Monument (อนุสาวรีย์), Citadel (ป้อมปราการบนเนินเขา)"),

    ("Citadel", "What heavily fortified fortress is positioned on commanding high ground to defend an ancient city?",
     "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Citadel_fortress_hill.jpg/800px-Citadel_fortress_hill.jpg (ป้อมปราการบนยอดเขาสูงชัน)",
     "Citadel | Bastion | Moat | Drawbridge", "Advanced",
     "แปลโจทย์: ป้อมปราการหินอันแข็งแกร่งที่ตั้งอยู่บนเนินเขาสูงสุดเพื่อปกป้องเมืองโบราณเรียกว่าอะไร?\n• เฉลย: 'Citadel' (ป้อมปราการบนยอดเขา) /ˈsɪt.ə.del/\n• ตัวเลือกหลอก: Bastion (ป้อมยื่นมุมกำแพง), Moat (คูน้ำรอบคูเมือง), Drawbridge (สะพานชัก)")
]

for idx, (ans, q_text, media, choices, diff, expl) in enumerate(VISUAL_SPECS, 1):
    qid = f"ENG_{idx:03d}"
    img_url = VISUAL_URLS.get(qid, [ans, ""])[1]
    match = re.search(r'\((.*?)\)', media)
    hint_th = f"รูป{match.group(1)}" if match else media
    PART1_QUESTIONS.append({
        "question_id": qid,
        "game_mode": "visual_vocab",
        "difficulty_level": diff,
        "question_text": q_text,
        "image_url": img_url,
        "media_hint": hint_th,
        "correct_answer": ans,
        "choices": choices,
        "explanation_th": expl
    })

# --- 2. translate_rush (50 items: ENG_051 to ENG_100) ---
TRANSLATE_SPECS = [
    ("Please submit your application before this Friday.",
     "แปลประโยค: 'กรุณาส่งใบสมัครของคุณก่อนวันศุกร์นี้'",
     "Please submit your application before this Friday. | Please cancel your application after this Friday. | Please review your application on next Friday. | Please delete your application by this Friday.",
     "Basic",
     "เฉลย: 'Please submit your application before this Friday.'\n• submit (ส่งมอบ/ยื่น) เป็นกริยาทางการที่ใช้บ่อยในบริบทการสมัครงาน\n• ตัวเลือกหลอก: cancel (ยกเลิก), review (ตรวจสอบทบทวน), delete (ลบข้อมูล)"),

    ("The meeting has been rescheduled to next Monday at 10 AM.",
     "แปลประโยค: 'การประชุมถูกเลื่อนกำหนดการไปเป็นวันจันทร์หน้าเวลา 10.00 น.'",
     "The meeting has been rescheduled to next Monday at 10 AM. | The meeting has been cancelled until next Monday at 10 AM. | The meeting has been confirmed for last Monday at 10 AM. | The meeting has been finished since next Monday at 10 AM.",
     "Basic",
     "เฉลย: 'The meeting has been rescheduled to next Monday at 10 AM.'\n• reschedule (เปลี่ยนตารางเวลา/เลื่อนกำหนดการ)\n• ตัวเลือกหลอก: cancelled (ยกเลิก), confirmed (ยืนยัน), finished (เสร็จสิ้น)"),

    ("We apologize for any inconvenience caused by the system maintenance.",
     "แปลประโยค: 'เราต้องขออภัยในความไม่สะดวกใดๆ ที่เกิดขึ้นจากการปิดปรับปรุงระบบ'",
     "We apologize for any inconvenience caused by the system maintenance. | We appreciate your patience during the office renovation. | We regret the delay resulting from the weather condition. | We acknowledge the error reported by the customer service.",
     "Basic",
     "เฉลย: 'We apologize for any inconvenience caused by the system maintenance.'\n• inconvenience (ความไม่สะดวก), maintenance (การบำรุงรักษา)\n• ตัวเลือกหลอก: renovation (การปรับปรุงตึก), weather condition (สภาพอากาศ), customer service (ฝ่ายบริการลูกค้า)"),

    ("All employees are strictly prohibited from smoking inside the premises.",
     "แปลประโยค: 'พนักงานทุกคนถูกห้ามสูบบุหรี่ภายในบริเวณอาคารโดยเด็ดขาด'",
     "All employees are strictly prohibited from smoking inside the premises. | All employees are warmly encouraged to smoke outside the premises. | All employees are temporarily allowed to smoke near the premises. | All employees are occasionally permitted to smoke around the premises.",
     "Intermediate",
     "เฉลย: 'All employees are strictly prohibited from smoking inside the premises.'\n• be prohibited from (ถูกสั่งห้ามจาก), premises (สถานที่/บริเวณอาคาร)\n• ตัวเลือกหลอก: encouraged (ได้รับการสนับสนุน), allowed (ได้รับอนุญาต), permitted (ได้รับอนุญาต)"),

    ("The warranty covers all manufacturing defects for up to two years.",
     "แปลประโยค: 'การรับประกันนี้ครอบคลุมข้อบกพร่องจากการผลิตทั้งหมดเป็นระยะเวลาสูงสุดสองปี'",
     "The warranty covers all manufacturing defects for up to two years. | The contract excludes all accidental damages for under two years. | The policy reimburses all shipping expenses after two years. | The insurance terminates all operational errors within two years.",
     "Intermediate",
     "เฉลย: 'The warranty covers all manufacturing defects for up to two years.'\n• warranty (การรับประกันคุณภาพสินค้า), manufacturing defects (ข้อบกพร่องจากการผลิต)\n• ตัวเลือกหลอก: excludes (ไม่ครอบคลุม/ยกเว้น), reimburses (เบิกเงินคืน), terminates (สิ้นสุดลง)"),

    ("His exceptional leadership was pivotal to the merger's success.",
     "แปลประโยค: 'ความเป็นผู้นำที่ยอดเยี่ยมของเขาเป็นปัจจัยสำคัญยิ่งต่อความสำเร็จในการควบรวมกิจการ'",
     "His exceptional leadership was pivotal to the merger's success. | His mediocre performance was detrimental to the company's growth. | His aggressive behavior was vulnerable to the market's decline. | His conservative stance was negligible to the project's completion.",
     "Advanced",
     "เฉลย: 'His exceptional leadership was pivotal to the merger's success.'\n• pivotal (สำคัญยิ่ง/เป็นจุดเปลี่ยน), merger (การควบรวมบริษัท)\n• ตัวเลือกหลอก: detrimental (เป็นอันตราย/ก่อผลเสีย), vulnerable (เปราะบาง), negligible (เล็กน้อยจนไม่สำคัญ)"),

    ("Once in a blue moon", "สำนวน: 'นานๆ ที / แทบจะไม่เคยเกิดขึ้นเลย'",
     "Once in a blue moon | Under the weather | Cost an arm and a leg | Piece of cake", "Basic",
     "เฉลย: 'Once in a blue moon' หมายถึง เกิดขึ้นนานๆ ครั้ง หรือแทบไม่เกิดขึ้นเลย (very rarely)\n• ตัวเลือกหลอก: Under the weather (รู้สึกไม่สบาย), Cost an arm and a leg (แพงมาก), Piece of cake (ง่ายมาก)"),

    ("Bite the bullet", "สำนวน: 'กัดฟันยอมเผชิญหน้ากับความยากลำบากที่หลีกเลี่ยงไม่ได้'",
     "Bite the bullet | Break a leg | Spill the beans | Beat around the bush", "Intermediate",
     "เฉลย: 'Bite the bullet' หมายถึง กัดฟันทำสิ่งที่ยากลำบากหรือยอมรับความจริงที่เลี่ยงไม่ได้\n• ตัวเลือกหลอก: Break a leg (ขอให้โชคดีในการแสดง), Spill the beans (ทำความลับรั่วไหล), Beat around the bush (พูดจาอ้อมค้อม)"),

    ("Burn the midnight oil", "สำนวน: 'ทำงานหรืออ่านหนังสืออย่างหนักจนดึกดื่นค่อนคืน'",
     "Burn the midnight oil | Hit the jackpot | See eye to eye | Call it a day", "Basic",
     "เฉลย: 'Burn the midnight oil' หมายถึง ขยันทำงานหรืออ่านหนังสือจนดึกมาก\n• ตัวเลือกหลอก: Hit the jackpot (ถูกรางวัลใหญ่/โชคดีมหาศาล), See eye to eye (เห็นพ้องต้องกัน), Call it a day (เลิกงาน/ยุติกิจกรรมสำหรับวันนี้)"),

    ("Hit the nail on the head", "สำนวน: 'พูดได้ตรงประเด็น / ชี้เป้าได้ถูกต้องแม่นยำทุกประการ'",
     "Hit the nail on the head | Leave no stone unturned | Miss the boat | Play devil's advocate", "Intermediate",
     "เฉลย: 'Hit the nail on the head' แปลว่า พูดได้ตรงจุดเป๊ะ ถูกต้องอย่างที่สุด\n• ตัวเลือกหลอก: Leave no stone unturned (ทำทุกวิถีทางไม่ละเลยสิ่งใด), Miss the boat (พลาดโอกาสดี), Play devil's advocate (แกล้งโต้แย้งเพื่อทดสอบมุมมอง)")
]

# Add remaining 40 items to reach 50 for translate_rush
MORE_TRANSLATE = [
    ("Break the ice", "สำนวน: 'ละลายพฤติกรรม / เริ่มต้นบทสนทนาเพื่อผ่อนคลายความตึงเครียด'",
     "Break the ice | Break a leg | Throw in the towel | Cut corners", "Basic",
     "เฉลย: 'Break the ice' แปลว่า การละลายพฤติกรรมหรือเปิดบทสนทนาแรกในกลุ่มคนที่ยังไม่คุ้นเคยกัน"),

    ("Piece of cake", "สำนวน: 'ง่ายเหมือนปอกกล้วยเข้าปาก / ง่ายดายมาก'",
     "Piece of cake | Hard nut to crack | Cup of tea | Bed of roses", "Basic",
     "เฉลย: 'Piece of cake' หมายถึง สิ่งที่ง่ายดายมาก สามารถทำได้โดยสะดวก"),

    ("Call it a day", "สำนวน: 'พอแค่นี้สำหรับวันนี้ / ยุติการทำงานหรือกิจกรรมของวัน'",
     "Call it a day | Make my day | Save the day | Day in and day out", "Basic",
     "เฉลย: 'Call it a day' หมายถึง หยุดงานหรือพักกิจกรรมของวันนั้นไว้ก่อน"),

    ("See eye to eye", "สำนวน: 'เห็นพ้องต้องกัน / มีความคิดเห็นตรงกัน'",
     "See eye to eye | Turn a blind eye | Catch someone's eye | Keep an eye on", "Basic",
     "เฉลย: 'See eye to eye' แปลว่า มีมุมมองหรือความคิดเห็นตรงกันอย่างสมบูรณ์"),

    ("Under the weather", "สำนวน: 'รู้สึกไม่ค่อยสบาย / ป่วยเล็กน้อย'",
     "Under the weather | In the clouds | On thin ice | Out of the blue", "Basic",
     "เฉลย: 'Under the weather' หมายถึง ป่วยเล็กน้อย เป็นหวัด หรือไม่ค่อยสดชื่น"),

    ("Cost an arm and a leg", "สำนวน: 'ราคาแพงหูฉี่ / แพงมหาศาล'",
     "Cost an arm and a leg | Worth its weight in gold | For a song | Dirt cheap", "Basic",
     "เฉลย: 'Cost an arm and a leg' แปลว่า แพงมากจนเกินเหตุ"),

    ("Spill the beans", "สำนวน: 'เผยความลับออกมา / ทำเรื่องที่ปกปิดไว้รั่วไหล'",
     "Spill the beans | Keep a secret | Hold your horses | Let sleeping dogs lie", "Basic",
     "เฉลย: 'Spill the beans' แปลว่า เผยความลับโดยไม่เจตนาหรือเปิดโปงความจริง"),

    ("Beat around the bush", "สำนวน: 'พูดจาอ้อมค้อม / ไม่ยอมเข้าประเด็นสำคัญเสียที'",
     "Beat around the bush | Cut to the chase | Get to the point | Face the music", "Basic",
     "เฉลย: 'Beat around the bush' แปลว่า พูดวกวนไปมาเพื่อหลีกเลี่ยงการพูดเรื่องตรงๆ"),

    ("Take it with a grain of salt", "สำนวน: 'ฟังหูไว้หู / อย่าเพิ่งเชื่อทั้งหมดแบบเต็มร้อย'",
     "Take it with a grain of salt | Swallow the bait | Believe hook line and sinker | Jump to conclusion", "Intermediate",
     "เฉลย: 'Take it with a grain of salt' หมายถึง ให้รับฟังข้อมูลด้วยความสงสัยระมัดระวัง"),

    ("Blessing in disguise", "สำนวน: 'เรื่องร้ายที่กลายเป็นดีในภายหลัง'",
     "Blessing in disguise | Bolt from the blue | Double-edged sword | Slippery slope", "Intermediate",
     "เฉลย: 'Blessing in disguise' แปลว่า เหตุการณ์ที่ตอนแรกดูเหมือนโชคร้ายแต่กลับส่งผลดีในที่สุด"),

    ("Through thick and thin", "สำนวน: 'ร่วมทุกข์ร่วมสุข / เคียงข้างกันไม่ว่าจะยากลำบากหรือสุขสบาย'",
     "Through thick and thin | Fair-weather friend | Out of the woods | Down in the dumps", "Intermediate",
     "เฉลย: 'Through thick and thin' หมายถึง ไม่ทอดทิ้งกันไม่ว่าจะเจอช่วงเวลาที่ดีหรือร้าย"),

    ("At the eleventh hour", "สำนวน: 'ในนาทีสุดท้าย / เกือบจะไม่ทันเวลา'",
     "At the eleventh hour | In the nick of time | Early bird | Ahead of schedule", "Intermediate",
     "เฉลย: 'At the eleventh hour' หมายถึง การทำอะไรในวินาทีสุดท้ายก่อนจะหมดเวลา"),

    ("Burn bridges", "สำนวน: 'ตัดความสัมพันธ์แบบไม่เผาผี / ทำลายหนทางที่จะหวนกลับคืนมา'",
     "Burn bridges | Build bridges | Cross bridges | Mend fences", "Intermediate",
     "เฉลย: 'Burn bridges' แปลว่า ตัดขาดความสัมพันธ์กับคนหรือองค์กรจนไม่สามารถกลับไปร่วมงานได้อีก"),

    ("Elephant in the room", "สำนวน: 'ปัญหาใหญ่โตที่ทุกคนรู้ดีแต่แกล้งทำเป็นมองไม่เห็น'",
     "Elephant in the room | White elephant | Skeleton in the closet | Needle in a haystack", "Intermediate",
     "เฉลย: 'Elephant in the room' แปลว่า ปัญหาชัดเจนขนาดใหญ่ที่ไม่มีใครกล้าหยิบยกขึ้นมาพูด"),

    ("Devil's advocate", "สำนวน: 'ผู้แกล้งโต้แย้งในมุมตรงข้ามเพื่อกระตุ้นให้เกิดการคิดรอบด้าน'",
     "Devil's advocate | Good samaritan | Dark horse | Scapegoat", "Intermediate",
     "เฉลย: 'Devil's advocate' หมายถึง คนที่แกล้งคัดค้านมุมมองเสียงส่วนใหญ่เพื่อเปิดประเด็นถกเถียง"),

    ("Back to square one", "สำนวน: 'กลับไปเริ่มต้นนับหนึ่งใหม่'",
     "Back to square one | On the right track | In full swing | At a crossroads", "Intermediate",
     "เฉลย: 'Back to square one' แปลว่า ความพยายามล้มเหลวจนต้องกลับไปจุดเริ่มต้นเดิม"),

    ("The ball is in your court", "สำนวน: 'ถึงคราวคุณต้องเป็นผู้ตัดสินใจแล้ว'",
     "The ball is in your court | On the ball | Drop the ball | Behind the eight ball", "Intermediate",
     "เฉลย: 'The ball is in your court' แปลว่า สิทธิ์และหน้าที่ในการตัดสินใจหรือก้าวต่อไปอยู่ที่คุณ"),

    ("Give someone the cold shoulder", "สำนวน: 'ทำเป็นเย็นชาใส่ / แกล้งทำเป็นไม่สนใจ'",
     "Give someone the cold shoulder | Turn the other cheek | Lend an ear | Rub shoulders", "Intermediate",
     "เฉลย: 'Give someone the cold shoulder' หมายถึง การแสดงท่าทีเย็นชาเพิกเฉยต่ออีกฝ่าย"),

    ("Leave no stone unturned", "สำนวน: 'ทำทุกวิถีทางเพื่อค้นหา / ตรวจสอบอย่างละเอียดถี่ถ้วน'",
     "Leave no stone unturned | Cut corners | Turn a blind eye | Skim the surface", "Intermediate",
     "เฉลย: 'Leave no stone unturned' แปลว่า ทุ่มเทค้นหาหรือตรวจสอบทุกซอกทุกมุมโดยไม่ละเว้น"),

    ("A taste of your own medicine", "สำนวน: 'กรรมตามสนอง / โดนกระทำแบบเดียวกับที่เคยทำไว้กับคนอื่น'",
     "A taste of your own medicine | A bitter pill to swallow | A breath of fresh air | A slap on the wrist", "Intermediate",
     "เฉลย: 'A taste of your own medicine' หมายถึง ได้รับการปฏิบัติแย่ๆ กลับคืนเหมือนที่ตนเคยทำไว้กับผู้อื่น"),

    ("Steal someone's thunder", "สำนวน: 'แย่งซีน / ชิงตัดหน้าเอาความดีความชอบไปก่อน'",
     "Steal someone's thunder | Rain on someone's parade | Weather the storm | Under the table", "Advanced",
     "เฉลย: 'Steal someone's thunder' หมายถึง ชิงนำเสนอผลงานหรือเอาความดีความชอบตัดหน้าคนอื่น"),

    ("Silver lining", "สำนวน: 'แสงสว่างในความมืดมิด / แง่มุมดีๆ ที่ซ่อนอยู่ในสถานการณ์แย่ๆ'",
     "Silver lining | Cloud nine | Storm in a teacup | Dark cloud", "Advanced",
     "เฉลย: 'Silver lining' มาจากภาษิต 'Every cloud has a silver lining' แปลว่า แง่มุมดีงามท่ามกลางเรื่องร้าย"),

    ("Barking up the wrong tree", "สำนวน: 'เข้าใจผิดทิศผิดทาง / โทษหรือตามหาผิดคน'",
     "Barking up the wrong tree | Going out on a limb | Beating the drum | Playing with fire", "Advanced",
     "เฉลย: 'Barking up the wrong tree' แปลว่า กำลังมุ่งเน้นหรือกล่าวหาผิดเป้าหมายอย่างสิ้นเชิง"),

    ("Throw in the towel", "สำนวน: 'ยอมจำนน / ถอดใจยอมแพ้'",
     "Throw in the towel | Hang in there | Stand your ground | Put your foot down", "Intermediate",
     "เฉลย: 'Throw in the towel' มาจากวงการมวย เมื่อพี่เลี้ยงโยนผ้าขนหนูขึ้นเวทีเพื่อขอยอมแพ้"),

    ("Jump on the bandwagon", "สำนวน: 'เกาะกระแสนิยม / แห่ทำตามคนอื่นเพราะกำลังเป็นเทรนด์'",
     "Jump on the bandwagon | Rock the boat | Paddle your own canoe | Miss the train", "Advanced",
     "เฉลย: 'Jump on the bandwagon' หมายถึง การเข้าร่วมทำตามคนหมู่มากเพราะเห็นว่ากำลังได้รับความนิยม"),

    ("Put all your eggs in one basket", "สำนวน: 'ทุ่มหมดหน้าตักในทางเดียวโดยไม่มีแผนสำรอง'",
     "Put all your eggs in one basket | Spread your wings | Hedge your bets | Don't count your chickens", "Intermediate",
     "เฉลย: 'Put all your eggs in one basket' หมายถึง เสี่ยงทุ่มทรัพยากรทั้งหมดไว้ที่จุดเดียว หากล้มเหลวก็เสียหายทั้งหมด"),

    ("Cry over spilled milk", "สำนวน: 'เสียใจกับสิ่งที่ผ่านไปแล้วและแก้ไขไม่ได้'",
     "Cry over spilled milk | Bite off more than you can chew | Add insult to injury | Face the music", "Basic",
     "เฉลย: 'Cry over spilled milk' หมายถึง การมัวแต่คร่ำครวญกับความผิดพลาดในอดีตที่กลับไปแก้ไม่ได้แล้ว"),

    ("Hit the sack", "สำนวน: 'เข้านอน / ไปหลับพักผ่อน'",
     "Hit the sack | Hit the road | Hit the roof | Hit the deck", "Basic",
     "เฉลย: 'Hit the sack' หมายถึง การขึ้นเตียงเข้านอน (go to bed)"),

    ("Cut corners", "สำนวน: 'ลักไก่ / ประหยัดงบหรือเวลาโดยลดทอนมาตรฐานจนงานแย่'",
     "Cut corners | Round the bend | Cross the line | Bend the rules", "Intermediate",
     "เฉลย: 'Cut corners' หมายถึง การทำงานแบบสุกเอาเผากินหรือตัดขั้นตอนเพื่อให้เสร็จเร็วแต่คุณภาพลดลง"),

    ("On cloud nine", "สำนวน: 'มีความสุขล้นพ้น / ปลื้มปิติยินดีอย่างที่สุด'",
     "On cloud nine | Seventh heaven | In the doldrums | Down in the dumps", "Basic",
     "เฉลย: 'On cloud nine' หมายถึง ความสุขอย่างยิ่ง (extremely happy and joyful)"),

    ("Bite off more than you can chew", "สำนวน: 'รับภาระเกินตัว / ทำเกินกำลังความสามารถ'",
     "Bite off more than you can chew | Bite your tongue | Swallow your pride | Chew the fat", "Intermediate",
     "เฉลย: 'Bite off more than you can chew' แปลว่า การรับปากหรือรับทำงานมากเกินกว่าที่ตนเองจะรับมือไหว"),

    ("Burn the candle at both ends", "สำนวน: 'โหมงานหนักจนพักผ่อนไม่เพียงพอ'",
     "Burn the candle at both ends | Light at the end of the tunnel | Hold a candle to | Blow hot and cold", "Advanced",
     "เฉลย: 'Burn the candle at both ends' แปลว่า นอนดึกตื่นเช้าเพื่อทำงานหนักจนเสี่ยงต่อสุขภาพทรุดโทรม"),

    ("Fit as a fiddle", "สำนวน: 'สุขภาพร่างกายแข็งแรงสมบูรณ์ดีเยี่ยม'",
     "Fit as a fiddle | Sick as a dog | Pale as a ghost | Weak at the knees", "Intermediate",
     "เฉลย: 'Fit as a fiddle' หมายถึง มีสุขภาพพลานามัยแข็งแรงกระฉับกระเฉง"),

    ("Kill two birds with one stone", "สำนวน: 'ยิงปืนนัดเดียวได้นกสองตัว / ได้ประโยชน์สองต่อ'",
     "Kill two birds with one stone | Feather your nest | Birds of a feather | A bird in the hand", "Basic",
     "เฉลย: 'Kill two birds with one stone' แปลว่า การกระทำสิ่งเดียวแต่สำเร็จประโยชน์ได้สองอย่างพร้อมกัน"),

    ("Curiosity killed the cat", "สำนวน: 'ความอยากรู้อยากเห็นจนเกินเหตุอาจนำภัยมาสู่ตัว'",
     "Curiosity killed the cat | Let the cat out of the bag | Look what the cat dragged in | Cat got your tongue", "Intermediate",
     "เฉลย: 'Curiosity killed the cat' เป็นคำเตือนว่าอย่าสอดรู้สอดเห็นเรื่องของคนอื่นมากเกินไปเพราะจะเกิดผลเสีย"),

    ("Straight from the horse's mouth", "สำนวน: 'ได้ข้อมูลโดยตรงจากแหล่งข่าวหรือผู้รู้ตัวจริง'",
     "Straight from the horse's mouth | Off the grapevine | Behind closed doors | In the loop", "Advanced",
     "เฉลย: 'Straight from the horse's mouth' แปลว่า ข้อมูลที่ได้รับโดยตรงจากผู้มีอำนาจหรือต้นตอของเรื่อง"),

    ("Take the bull by the horns", "สำนวน: 'เผชิญหน้ากับปัญหาอย่างกล้าหาญเด็ดเดี่ยว'",
     "Take the bull by the horns | Lock horns | Red flag to a bull | Bull in a china shop", "Advanced",
     "เฉลย: 'Take the bull by the horns' แปลว่า การจัดการกับปัญหาที่ยากลำบากอย่างตรงไปตรงมาและเด็ดขาด"),

    ("A dime a dozen", "สำนวน: 'ดาษดื่นทั่วไป / หาได้ง่ายจนไม่มีค่าพิเศษ'",
     "A dime a dozen | One in a million | Rare bird | Hard to come by", "Intermediate",
     "เฉลย: 'A dime a dozen' หมายถึง สิ่งธรรมดาที่มีเกลื่อนกลาด ไม่ได้มีความพิเศษหรือมีค่านัก"),

    ("Play it by ear", "สำนวน: 'ดูตามสถานการณ์ไปก่อน / ค่อยตัดสินใจตามหน้างาน'",
     "Play it by ear | Music to my ears | All ears | Wet behind the ears", "Basic",
     "เฉลย: 'Play it by ear' หมายถึง การไม่วางแผนล่วงหน้าตายตัว แต่พร้อมปรับตัวตามสถานการณ์จริง"),

    ("Rule of thumb", "สำนวน: 'หลักการปฏิบัติคร่าวๆ จากประสบการณ์จริง'",
     "Rule of thumb | Golden rule | Iron fist | Green thumb", "Intermediate",
     "เฉลย: 'Rule of thumb' หมายถึง กฎหรือแนวทางปฏิบัติพื้นฐานที่ใช้ได้ผลในทางปฏิบัติโดยไม่ต้องมีสูตรคำนวณซับซ้อน")
]

ALL_TRANSLATE = TRANSLATE_SPECS + MORE_TRANSLATE
for idx, (ans, q_text, choices, diff, expl) in enumerate(ALL_TRANSLATE, 51):
    PART1_QUESTIONS.append({
        "question_id": f"ENG_{idx:03d}",
        "game_mode": "translate_rush",
        "difficulty_level": diff,
        "question_text": q_text,
        "image_url": None,
        "media_hint": "สำนวนหรือประโยคแปลความหมายภาษาอังกฤษความเร็วสูง",
        "correct_answer": ans,
        "choices": choices,
        "explanation_th": expl
    })

print(f"Part 1 ready! Total questions: {len(PART1_QUESTIONS)} (IDs: ENG_001 to ENG_{len(PART1_QUESTIONS):03d})")
