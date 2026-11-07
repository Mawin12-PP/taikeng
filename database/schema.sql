-- ==============================================================================
-- TRIVIA GAME DATABASE SCHEMA (SUPABASE / POSTGRESQL) - COMPREHENSIVE EDITION
-- Supports:
--   🌍 GEOGRAPHY:
--     1. Hint & Distance (คำนวณระยะทาง กม. และทิศทาง N, NE, E... หากตอบผิด)
--     2. Border Chain (ตรวจสอบอาณาเขตติดกัน adjacent_to)
--     3. Target Radar (ปักหมุดบนแผนที่เปล่า คำนวณด้วย Haversine)
--     4. World Landmark (ทายสถานที่สำคัญระดับโลกจากรูปภาพ)
--     5. Flag Master (ทายธงชาติ)
--   🚇 TRANSIT (หมวดระบบขนส่งมวลชน / รถไฟฟ้า กรุงเทพฯ และปริมณฑล):
--     1. Next Station (ทายสถานีถัดไป/ก่อนหน้า/เชื่อมต่อ ตามเส้นทางเดินรถจริง)
--     2. Landmark to Station (ทายสถานีรถไฟฟ้าที่ใกล้สถานที่สำคัญ/Lifestyle Landmark ที่สุด)
--     3. Transit Interchange (ทายจุดเชื่อมต่อโครงข่ายรถไฟฟ้า)
--     4. Station Target Radar (ปักหมุดพิกัดสถานีรถไฟฟ้าบนแผนที่)
--   🎵 MUSIC:
--     1. Classic Audio Trivia (เกมทายเพลงธรรมดา: เปิดท่อนเพลงปกติให้ฟัง 15-30s แล้วทายชื่อเพลง/ศิลปิน)
--     2. Music Wordle (Deduction: ระบบแถบสี เขียว/เหลือง/เทา จากศิลปิน, แนวเพลง, ยุค, ภาษา, เพศ/รูปแบบศิลปิน)
--     3. Distorted Playback (สปีด 1.5x, 0.65x, Reverse)
--     4. Karaoke Mode (Instrumental Track ดนตรีล้วนไร้เสียงร้อง)
--     5. Fill in the Blank (เติมคำที่ขาดหายไป 1 คำในท่อนฮุก)
--     6. Deadpan TTS (AI Text-to-Speech อ่านเนื้อฮุคเสียงโมโนโทน)
--     7. Cross-Translate (เนื้อเพลงแปลตรงตัวข้ามภาษา TH <-> EN เท่านั้น ไม่รวมเกาหลี)
--     8. Odd One Out (หาเพลงแกะดำจากแท็กหมวดหมู่/ยุค/แนวเพลง)
--     9. Mashup Chaos (ฟัง 2 เพลงเปิดทับซ้อนกัน แล้วทายให้ถูกทั้งคู่)
-- ==============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ==============================================================================
-- TABLE 1: geo_locations (ภูมิศาสตร์: จังหวัด, ประเทศ, สถานที่สำคัญ)
-- ==============================================================================
CREATE TABLE IF NOT EXISTS public.geo_locations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- ประเภทสถานที่: 'province' (จังหวัด), 'country' (ประเทศ), 'landmark' (สถานที่สำคัญ), 'thai_landmark' (ที่เที่ยวไทย), 'world_landmark' (แลนด์มาร์กโลก), 'transit' (สถานีรถไฟฟ้า - legacy)
    type VARCHAR(50) NOT NULL CHECK (type IN ('province', 'country', 'landmark', 'thai_landmark', 'world_landmark', 'transit')),
    
    -- รหัสอ้างอิงสากล (เช่น 'TH-50', 'THA', 'LM-EIFFEL')
    code VARCHAR(50) UNIQUE,
    
    -- ชื่อภาษาไทยและภาษาอังกฤษ
    name_th VARCHAR(255),
    name_en VARCHAR(255) NOT NULL,
    
    -- ภูมิภาค/ทวีป (เช่น 'ภาคเหนือ', 'ภาคใต้', 'Europe', 'Asia')
    region VARCHAR(100),
    
    -- พิกัดละติจูดและลองจิจูด สำหรับเกม Target Radar & Hint & Distance
    latitude DECIMAL(10, 7),
    longitude DECIMAL(10, 7),
    
    -- อาณาเขต/สถานีที่ติดกัน สำหรับ Border Chain
    adjacent_to TEXT[] DEFAULT '{}'::TEXT[] NOT NULL,
    
    -- สื่อภาพ/ธง/สถานที่/ของดีประจำจังหวัด (JSONB)
    media_urls JSONB DEFAULT '{}'::JSONB NOT NULL,
    
    -- คำใบ้และคำขวัญ (JSONB)
    hints JSONB DEFAULT '{}'::JSONB NOT NULL,
    
    -- Tags สำหรับ Filter หมวดหมู่ (เช่น ['province', 'thailand', 'ภาคเหนือ'])
    tags TEXT[] DEFAULT '{}'::TEXT[] NOT NULL,
    
    created_at TIMESTAMPTZ DEFAULT timezone('utc'::TEXT, NOW()) NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT timezone('utc'::TEXT, NOW()) NOT NULL
);

-- ==============================================================================
-- TABLE 2: transit_stations (ระบบขนส่งมวลชน / รถไฟฟ้า กรุงเทพฯ & ปริมณฑล 10 สาย)
-- ==============================================================================
CREATE TABLE IF NOT EXISTS public.transit_stations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- รหัสสถานีมาตรฐาน (เช่น 'TR_BTS_SKV_15', 'TR_MRT_BLU_19')
    station_id VARCHAR(50) UNIQUE NOT NULL,
    
    -- ชื่อสถานีภาษาไทยและภาษาอังกฤษ
    station_name_th VARCHAR(255) NOT NULL,
    station_name_en VARCHAR(255) NOT NULL,
    raw_name_th VARCHAR(100),
    
    -- ข้อมูลสายรถไฟฟ้า
    line_name VARCHAR(100) NOT NULL,
    line_color VARCHAR(50) NOT NULL,          -- เช่น 'สายสีเขียว', 'สายสีน้ำเงิน', 'สายสีทอง'
    line_color_hex VARCHAR(10) NOT NULL,      -- เช่น '#75B828', '#194F90'
    sequence_order INTEGER NOT NULL,          -- ลำดับสถานีบนสายเพื่อใช้เรียงลำดับ
    
    -- ข้อมูลสถานีเชื่อมต่อสำหรับเกม Next Station
    prev_station VARCHAR(255),                 -- สถานีก่อนหน้า
    next_station VARCHAR(255),                 -- สถานีถัดไป
    interchanges JSONB DEFAULT '[]'::JSONB NOT NULL, -- สายและสถานีที่เชื่อมต่อ
    
    -- พิกัดสถานี
    latitude DECIMAL(10, 7) NOT NULL,
    longitude DECIMAL(10, 7) NOT NULL,
    
    -- สถานที่สำคัญใกล้เคียงสำหรับเกม "Landmark to Station (สถานีไหนใกล้สุด)"
    -- โครงสร้าง Array of Objects:
    -- [
    --   {
    --     "landmark_name": "ตลาดนัดจตุจักร",
    --     "landmark_type": "shopping",
    --     "distance_m": 150,
    --     "image_url": "https://thumb.wikimedia.org/...",
    --     "description": "ตลาดนัดสุดสัปดาห์ที่ใหญ่ที่สุดในโลก",
    --     "clue_hint": "ตลาดนัดกลางแจ้งยอดฮิตที่มีซอยล็อกขายสินค้านับหมื่นร้าน"
    --   }
    -- ]
    nearby_landmarks JSONB DEFAULT '[]'::JSONB NOT NULL,
    landmark_count INTEGER DEFAULT 0 NOT NULL,
    
    -- คำใบ้และข้อมูลเกมเสริม
    game_clues JSONB DEFAULT '{}'::JSONB NOT NULL,
    
    -- Tags (เช่น ['transit', 'bts', 'mode-landmark-to-station', 'terminal-station'])
    tags TEXT[] DEFAULT '{}'::TEXT[] NOT NULL,
    
    created_at TIMESTAMPTZ DEFAULT timezone('utc'::TEXT, NOW()) NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT timezone('utc'::TEXT, NOW()) NOT NULL
);

-- ==============================================================================
-- TABLE 3: music_tracks (คลังเพลงเพื่อเกม Trivia ดนตรี)
-- ==============================================================================
CREATE TABLE IF NOT EXISTS public.music_tracks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    spotify_id VARCHAR(100) UNIQUE,
    artist VARCHAR(255) NOT NULL,
    title_th VARCHAR(255),
    title_en VARCHAR(255) NOT NULL,
    release_year INTEGER,
    popularity_score INTEGER CHECK (popularity_score >= 0 AND popularity_score <= 100),
    
    -- Media URLs: เสียง 30 วินาที, รูปปก 600x600, Stem tracks
    media_urls JSONB DEFAULT '{}'::JSONB NOT NULL,
    
    -- Game Clues & Lyrics (JSONB)
    -- {
    --   "hook_text": "3-5 บรรทัดท่อนฮุกติดหู",
    --   "cross_translated": "เนื้อเพลงแปลตรงตัวอังกฤษ/ไทย",
    --   "fill_in_the_blank": {
    --     "sentence": "ประโยคท่อนฮุกที่เว้นคำ [___]",
    --     "missing": "คำตอบที่ถูกต้อง"
    --   }
    -- }
    lyrics JSONB DEFAULT '{}'::JSONB NOT NULL,
    lyrics_source VARCHAR(64) DEFAULT 'missing' NOT NULL,
    is_verified BOOLEAN DEFAULT FALSE NOT NULL,
    
    -- Tags (เช่น ['music', 'mega-hit', 't-pop', '2020s'])
    tags TEXT[] DEFAULT '{}'::TEXT[] NOT NULL,
    
    created_at TIMESTAMPTZ DEFAULT timezone('utc'::TEXT, NOW()) NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT timezone('utc'::TEXT, NOW()) NOT NULL
);

-- ==============================================================================
-- INDEXES FOR HIGH-PERFORMANCE QUERYING
-- ==============================================================================
CREATE INDEX IF NOT EXISTS idx_geo_tags ON public.geo_locations USING GIN (tags);
CREATE INDEX IF NOT EXISTS idx_geo_media_urls ON public.geo_locations USING GIN (media_urls);
CREATE INDEX IF NOT EXISTS idx_geo_hints ON public.geo_locations USING GIN (hints);
CREATE INDEX IF NOT EXISTS idx_geo_type ON public.geo_locations (type);
CREATE INDEX IF NOT EXISTS idx_geo_region ON public.geo_locations (region);
CREATE INDEX IF NOT EXISTS idx_geo_lat_lng ON public.geo_locations (latitude, longitude);

CREATE INDEX IF NOT EXISTS idx_transit_tags ON public.transit_stations USING GIN (tags);
CREATE INDEX IF NOT EXISTS idx_transit_landmarks ON public.transit_stations USING GIN (nearby_landmarks);
CREATE INDEX IF NOT EXISTS idx_transit_interchanges ON public.transit_stations USING GIN (interchanges);
CREATE INDEX IF NOT EXISTS idx_transit_line ON public.transit_stations (line_name);
CREATE INDEX IF NOT EXISTS idx_transit_line_color ON public.transit_stations (line_color);
CREATE INDEX IF NOT EXISTS idx_transit_lat_lng ON public.transit_stations (latitude, longitude);
CREATE INDEX IF NOT EXISTS idx_transit_sequence ON public.transit_stations (line_name, sequence_order);

CREATE INDEX IF NOT EXISTS idx_music_tags ON public.music_tracks USING GIN (tags);
CREATE INDEX IF NOT EXISTS idx_music_media ON public.music_tracks USING GIN (media_urls);
CREATE INDEX IF NOT EXISTS idx_music_lyrics ON public.music_tracks USING GIN (lyrics);
CREATE INDEX IF NOT EXISTS idx_music_verified ON public.music_tracks (is_verified);
CREATE INDEX IF NOT EXISTS idx_music_source ON public.music_tracks (lyrics_source);
CREATE INDEX IF NOT EXISTS idx_music_artist ON public.music_tracks (artist);
CREATE INDEX IF NOT EXISTS idx_music_popularity ON public.music_tracks (popularity_score);

-- ==============================================================================
-- ROW-LEVEL SECURITY (RLS) POLICIES
-- ==============================================================================
ALTER TABLE public.geo_locations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.transit_stations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.music_tracks ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Public read access for geo_locations"
    ON public.geo_locations FOR SELECT TO anon, authenticated USING (true);

CREATE POLICY "Public read access for transit_stations"
    ON public.transit_stations FOR SELECT TO anon, authenticated USING (true);

CREATE POLICY "Public read access for music_tracks"
    ON public.music_tracks FOR SELECT TO anon, authenticated USING (true);

CREATE POLICY "Service role write access for geo_locations"
    ON public.geo_locations FOR ALL TO service_role USING (true) WITH CHECK (true);

CREATE POLICY "Service role write access for transit_stations"
    ON public.transit_stations FOR ALL TO service_role USING (true) WITH CHECK (true);

CREATE POLICY "Service role write access for music_tracks"
    ON public.music_tracks FOR ALL TO service_role USING (true) WITH CHECK (true);

-- ==============================================================================
-- GAME MECHANICS FUNCTIONS
-- ==============================================================================

-- 1. คำนวณระยะทางเป็นกิโลเมตร (Haversine Formula) สำหรับ Target Radar & Hint & Distance
CREATE OR REPLACE FUNCTION public.calculate_haversine_distance_km(
    lat1 DOUBLE PRECISION, lon1 DOUBLE PRECISION,
    lat2 DOUBLE PRECISION, lon2 DOUBLE PRECISION
)
RETURNS DOUBLE PRECISION AS $$
DECLARE
    r DOUBLE PRECISION := 6371; -- รัศมีโลกในหน่วยกิโลเมตร
    dlat DOUBLE PRECISION;
    dlon DOUBLE PRECISION;
    a DOUBLE PRECISION;
    c DOUBLE PRECISION;
BEGIN
    dlat := radians(lat2 - lat1);
    dlon := radians(lon2 - lon1);
    a := sin(dlat / 2)^2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2)^2;
    c := 2 * atan2(sqrt(a), sqrt(1 - a));
    RETURN ROUND((r * c)::NUMERIC, 1);
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- 2. คำนวณทิศทางเข็มทิศ (Compass Bearing: N, NE, E, SE, S, SW, W, NW) สำหรับ Hint & Distance
-- ใช้เมื่อผู้เล่นทายผิด: ระบบจะบอกว่า "เป้าหมายอยู่ห่างออกไป 320 กม. ทางทิศเหนือ (N)"
CREATE OR REPLACE FUNCTION public.calculate_bearing(
    lat1 DOUBLE PRECISION, lon1 DOUBLE PRECISION,
    lat2 DOUBLE PRECISION, lon2 DOUBLE PRECISION
)
RETURNS TEXT AS $$
DECLARE
    dlon DOUBLE PRECISION;
    y DOUBLE PRECISION;
    x DOUBLE PRECISION;
    bearing_deg DOUBLE PRECISION;
BEGIN
    dlon := radians(lon2 - lon1);
    y := sin(dlon) * cos(radians(lat2));
    x := cos(radians(lat1)) * sin(radians(lat2)) - sin(radians(lat1)) * cos(radians(lat2)) * cos(dlon);
    bearing_deg := degrees(atan2(y, x));
    bearing_deg := (bearing_deg + 360)::NUMERIC % 360;
    
    IF bearing_deg >= 337.5 OR bearing_deg < 22.5 THEN RETURN 'เหนือ (N)';
    ELSIF bearing_deg >= 22.5 AND bearing_deg < 67.5 THEN RETURN 'ตะวันออกเฉียงเหนือ (NE)';
    ELSIF bearing_deg >= 67.5 AND bearing_deg < 112.5 THEN RETURN 'ตะวันออก (E)';
    ELSIF bearing_deg >= 112.5 AND bearing_deg < 157.5 THEN RETURN 'ตะวันออกเฉียงใต้ (SE)';
    ELSIF bearing_deg >= 157.5 AND bearing_deg < 202.5 THEN RETURN 'ใต้ (S)';
    ELSIF bearing_deg >= 202.5 AND bearing_deg < 247.5 THEN RETURN 'ตะวันตกเฉียงใต้ (SW)';
    ELSIF bearing_deg >= 247.5 AND bearing_deg < 292.5 THEN RETURN 'ตะวันตก (W)';
    ELSE RETURN 'ตะวันตกเฉียงเหนือ (NW)';
    END IF;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- 3. ตรวจสอบว่าสถานที่ 2 แห่งติดกันหรือไม่ สำหรับ Border Chain
CREATE OR REPLACE FUNCTION public.check_is_adjacent(
    p_location_name TEXT,
    p_target_name TEXT
)
RETURNS BOOLEAN AS $$
DECLARE
    v_adjacent_list TEXT[];
BEGIN
    SELECT adjacent_to INTO v_adjacent_list
    FROM public.geo_locations
    WHERE name_th = p_location_name OR name_en = p_location_name;

    IF v_adjacent_list IS NULL THEN
        RETURN FALSE;
    END IF;

    RETURN (p_target_name = ANY(v_adjacent_list));
END;
$$ LANGUAGE plpgsql STABLE;

-- 4. คำนวณหาสถานีรถไฟฟ้าที่ใกล้พิกัดเป้าหมายที่สุด (Nearest Station Finder)
-- ใช้สำหรับเกม "Landmark to Station (สถานีไหนใกล้สุด)" และตรวจคำตอบผู้เล่น
CREATE OR REPLACE FUNCTION public.get_nearest_transit_station(
    target_lat DOUBLE PRECISION,
    target_lng DOUBLE PRECISION
)
RETURNS TABLE (
    station_id VARCHAR(50),
    station_name_th VARCHAR(255),
    station_name_en VARCHAR(255),
    line_name VARCHAR(100),
    line_color VARCHAR(50),
    line_color_hex VARCHAR(10),
    distance_meters INTEGER
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        s.station_id,
        s.station_name_th,
        s.station_name_en,
        s.line_name,
        s.line_color,
        s.line_color_hex,
        ROUND((public.calculate_haversine_distance_km(target_lat, target_lng, s.latitude, s.longitude) * 1000))::INTEGER AS distance_meters
    FROM public.transit_stations s
    ORDER BY (public.calculate_haversine_distance_km(target_lat, target_lng, s.latitude, s.longitude)) ASC
    LIMIT 1;
END;
$$ LANGUAGE plpgsql STABLE;

-- 5. ตรวจคำตอบเกม Next Station (ตรวจสอบว่าสถานี B เชื่อมต่อกับสถานี A หรือไม่)
-- ถูกต้องเมื่อ: เป็น prev_station, เป็น next_station หรืออยู่ใน interchanges
CREATE OR REPLACE FUNCTION public.check_transit_next_station(
    p_current_station TEXT,
    p_candidate_station TEXT
)
RETURNS BOOLEAN AS $$
DECLARE
    rec RECORD;
    is_valid BOOLEAN := FALSE;
BEGIN
    SELECT * INTO rec
    FROM public.transit_stations
    WHERE station_name_th = p_current_station 
       OR station_name_en = p_current_station 
       OR raw_name_th = p_current_station;

    IF NOT FOUND THEN
        RETURN FALSE;
    END IF;

    -- ตรวจสอบก่อนหน้า / ถัดไป
    IF rec.prev_station = p_candidate_station OR rec.next_station = p_candidate_station THEN
        RETURN TRUE;
    END IF;

    -- ตรวจสอบ Interchange
    IF rec.interchanges::TEXT LIKE '%' || p_candidate_station || '%' THEN
        RETURN TRUE;
    END IF;

    RETURN FALSE;
END;
$$ LANGUAGE plpgsql STABLE;

-- 6. View สำหรับดึงชุดคำถามเกม "Landmark to Station (สถานีไหนใกล้สุด)"
CREATE OR REPLACE VIEW public.vw_landmark_to_station_quiz AS
SELECT
    elem->>'landmark_name' AS landmark_name,
    elem->>'landmark_type' AS landmark_type,
    elem->>'image_url' AS image_url,
    (elem->>'distance_m')::INTEGER AS distance_m,
    elem->>'description' AS description,
    elem->>'clue_hint' AS clue_hint,
    s.station_name_th AS closest_station_th,
    s.station_name_en AS closest_station_en,
    s.line_name,
    s.line_color,
    s.line_color_hex,
    s.station_id
FROM public.transit_stations s,
     jsonb_array_elements(s.nearby_landmarks) AS elem
WHERE s.landmark_count > 0;

-- ==============================================================================
-- 7. ตารางชุดคำศัพท์เกม "Phonetic Decoder" (624 คำศัพท์ 52 ประเทศทั่วโลก)
-- ==============================================================================
CREATE TABLE IF NOT EXISTS public.phonetic_vocabulary (
    id VARCHAR(32) PRIMARY KEY, -- e.g. 'PHON_0001'
    region VARCHAR(64) NOT NULL, -- e.g. 'Asia East & Southeast'
    country VARCHAR(64) NOT NULL, -- e.g. 'Japan', 'France'
    language VARCHAR(64) NOT NULL, -- e.g. 'Japanese', 'French'
    lang_code VARCHAR(16) NOT NULL, -- e.g. 'ja', 'fr', 'zh-CN'
    script VARCHAR(64) NOT NULL, -- e.g. 'Hiragana / Kanji', 'Latin Alphabet'
    category VARCHAR(64) NOT NULL, -- e.g. 'washoku_culture', 'patisserie_bakery'
    original_text TEXT NOT NULL, -- e.g. 'いただきます', 'Croissant'
    romanized_answer TEXT NOT NULL, -- strictly lowercase ASCII: 'itadakimasu', 'croissant'
    letter_count INTEGER NOT NULL,
    word_count INTEGER NOT NULL,
    hangman_pattern TEXT NOT NULL, -- e.g. '_ _ _ _   _ _ _ _ _'
    meaning_th TEXT NOT NULL,
    pronunciation_guide_th TEXT,
    fun_fact_context TEXT,
    audio_url TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_phonetic_country ON public.phonetic_vocabulary (country);
CREATE INDEX IF NOT EXISTS idx_phonetic_language ON public.phonetic_vocabulary (language);
CREATE INDEX IF NOT EXISTS idx_phonetic_region ON public.phonetic_vocabulary (region);
CREATE INDEX IF NOT EXISTS idx_phonetic_category ON public.phonetic_vocabulary (category);

-- ==============================================================================
-- 8. ตารางมินิเกมทายแบรนด์ดัง "Logo Trivia" (100 แบรนด์ระดับโลก & แบรนด์ไทยยอดฮิต)
-- ==============================================================================
CREATE TABLE IF NOT EXISTS public.logo_trivia (
    id VARCHAR(32) PRIMARY KEY, -- e.g. 'LOGO_001'
    brand_name VARCHAR(255) NOT NULL, -- e.g. 'Apple', 'กสิกรไทย', 'เซเว่น อีเลฟเว่น'
    category VARCHAR(64) NOT NULL, -- e.g. 'Tech', 'F&B', 'Bank', 'Retail'
    logo_url TEXT NOT NULL, -- Wikimedia Commons SVG/PNG vector link
    color_palette TEXT NOT NULL, -- Official CI Hex Codes e.g. '#FF0000, #FFCC00'
    is_color_playable BOOLEAN NOT NULL DEFAULT TRUE, -- TRUE if brand CI has distinct recognizable color
    zoom_config JSONB, -- Zoom config coordinates / bounding box for partial crop trivia
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_logo_category ON public.logo_trivia (category);
CREATE INDEX IF NOT EXISTS idx_logo_brand_name ON public.logo_trivia (brand_name);
CREATE INDEX IF NOT EXISTS idx_logo_color_playable ON public.logo_trivia (is_color_playable);

-- ==============================================================================
-- 9. ตารางมินิเกมเปิดภาพทายคำ "Picture Reveal Trivia" (140 ข้อ 7 หมวดหมู่ยอดฮิต)
-- ==============================================================================
CREATE TABLE IF NOT EXISTS public.picture_reveal (
    image_id VARCHAR(32) PRIMARY KEY, -- e.g. 'pic_anime_001', 'pic_food_020'
    category VARCHAR(64) NOT NULL, -- 'Anime & Manga', 'Food & Snacks', etc.
    answer_name VARCHAR(255) NOT NULL, -- Official primary answer
    accept_aliases TEXT NOT NULL, -- Comma-separated alternative aliases
    image_url TEXT NOT NULL, -- High-res image URL
    hint TEXT NOT NULL, -- 1-sentence hint for players
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_picture_category ON public.picture_reveal (category);
CREATE INDEX IF NOT EXISTS idx_picture_answer_name ON public.picture_reveal (answer_name);

-- ==============================================================================
-- 10. ตารางเกมฝึกภาษาอังกฤษ "English Proficiency Master" (400 ข้อ 8 โหมด CEFR A1-C2)
-- ==============================================================================
CREATE TABLE IF NOT EXISTS public.english_proficiency (
    question_id VARCHAR(32) PRIMARY KEY, -- e.g. 'ENG_001'
    game_mode VARCHAR(64) NOT NULL, -- 'visual_vocab', 'translate_rush', 'synonym_strike', 'grammar_fill', 'error_hunter', 'echo_dictation', 'audio_scramble', 'fill_in_the_sound'
    difficulty_level VARCHAR(32) NOT NULL, -- 'Basic', 'Intermediate', 'Advanced'
    question_text TEXT NOT NULL, -- Question prompt (contains '_____' for blanks)
    image_url TEXT, -- Real verified Wikimedia Commons 500px image URL for visual_vocab mode
    media_hint TEXT NOT NULL, -- Hint for media asset generation (image prompt / audio voice actor prompt)
    correct_answer TEXT NOT NULL, -- Accurate correct answer
    choices TEXT NOT NULL, -- 4 choices separated by ' | ' or 'NULL' for echo_dictation typing mode
    explanation_th TEXT NOT NULL, -- Detailed Thai pedagogical explanation, grammar breakdown, and distractor analysis
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_english_mode ON public.english_proficiency (game_mode);
CREATE INDEX IF NOT EXISTS idx_english_difficulty ON public.english_proficiency (difficulty_level);

-- ==============================================================================
-- 11. ตารางคำศัพท์มินิเกมคำศัพท์ "WordGame Vocabulary" (530 คำ Hangman, Spelling Bee, Anagram)
-- ==============================================================================
CREATE TABLE IF NOT EXISTS public.wordgame_vocabulary (
    word VARCHAR(32) PRIMARY KEY, -- English word in UPPERCASE (4-10 letters)
    length INTEGER NOT NULL, -- Number of characters (4 to 10)
    category VARCHAR(64) NOT NULL, -- Category (e.g., 'Animals', 'Food & Drinks', etc.)
    difficulty VARCHAR(32) NOT NULL, -- 'Basic' or 'Intermediate'
    translation_th VARCHAR(255) NOT NULL, -- Concise Thai translation
    hint_en TEXT NOT NULL, -- Short English 1-sentence hint
    hint_th TEXT NOT NULL, -- Short Thai 1-sentence hint (does not contain translation_th)
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_wordgame_length ON public.wordgame_vocabulary (length);
CREATE INDEX IF NOT EXISTS idx_wordgame_category ON public.wordgame_vocabulary (category);
CREATE INDEX IF NOT EXISTS idx_wordgame_difficulty ON public.wordgame_vocabulary (difficulty);





