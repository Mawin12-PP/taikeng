// Second pass: retries K-Pop groups and a few foods/celebs with better queries (Latin names, not Thai transliterations).
import fs from 'node:fs'
const UA = { 'User-Agent': 'LenLearnImageFinder/1.0 (educational trivia project)' }
const sleep = ms => new Promise(r => setTimeout(r, ms))
const BAD = /logo|poster|cover|icon|\bmap\b|flag|signature|diagram|stamp|screenshot|\bcd\b|album|wordmark|banner|\.svg|\.gif|\.tif|\.pdf|\.webm|\.ogv|book|magazine|scan|autograph|box art|boxart|single|ep\b/i

async function search(q, need) {
  const url =
    'https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=20&gsrsearch=' +
    encodeURIComponent(q + ' filetype:bitmap') + '&prop=imageinfo&iiprop=url|size|mime&iiurlwidth=960'
  for (let i = 0; i < 12; i++) {
    try {
      const r = await fetch(url, { headers: UA })
      if (r.status === 429) { const ra = Number(r.headers.get('retry-after') ?? 12); await sleep((ra + 3) * 1000); continue }
      const j = await r.json()
      const pages = Object.values(j.query?.pages ?? {}).sort((a, b) => a.index - b.index)
      for (const p of pages) {
        const ii = p.imageinfo?.[0]
        if (!ii || !/jpe?g|png/.test(ii.mime) || ii.width < 700 || BAD.test(p.title)) continue
        if (!p.title.toLowerCase().replace(/[^a-z0-9]/g, '').includes(need)) continue
        return { url: ii.thumburl || ii.url, title: p.title }
      }
      return null
    } catch { await sleep(1500) }
  }
  return null
}

const root = JSON.parse(fs.readFileSync('../data/Picture_MasterData.json', 'utf8'))
const byAnswer = new Map(root.map(p => [p.answer_name, p]))
const Q = {
  // K-Pop & T-Pop: Latin group name before the Thai transliteration
  'BLACKPINK (แบล็กพิงก์)': ['BLACKPINK', 'blackpink'],
  'BTS (บังทันโซนยอนดัน)': ['BTS band', 'bts'],
  'TWICE (ทไวซ์)': ['Twice girl group', 'twice'],
  'NewJeans (นิวจีนส์)': ['NewJeans', 'newjeans'],
  "Girls' Generation (เกิร์ลส์เจเนอเรชัน)": ['Girls Generation SNSD', 'girlsgeneration'],
  'BIGBANG (บิ๊กแบง)': ['Big Bang kpop', 'bigbang'],
  'BNK48 (บีเอ็นเคโฟร์ตีเอต)': ['BNK48', 'bnk48'],
  'GOT7 (ก็อตเซเว่น)': ['GOT7', 'got7'],
  'EXO (เอ็กโซ)': ['EXO kpop', 'exo'],
  'Super Junior (ซูเปอร์จูเนียร์)': ['Super Junior', 'superjunior'],
  '2NE1 (ทูเอนี่วัน)': ['2NE1', '2ne1'],
  'Red Velvet (เรดเวลเวต)': ['Red Velvet kpop', 'redvelvet'],
  'aespa (เอสปา)': ['aespa', 'aespa'],
  'BABYMONSTER (เบบี้มอนสเตอร์)': ['BABYMONSTER', 'babymonster'],
  'SEVENTEEN (เซเว่นทีน)': ['Seventeen kpop', 'seventeen'],
  'Stray Kids (สเตรย์คิดส์)': ['Stray Kids', 'straykids'],
  'ITZY (อิทจี)': ['ITZY', 'itzy'],
  'NCT (เอ็นซีที)': ['NCT 127', 'nct'],
  'IVE (ไอฟ์)': ['IVE kpop', 'ive'],
  'LE SSERAFIM (เลอเซราฟิม)': ['LE SSERAFIM', 'lesserafim'],
  'Wonder Girls (วันเดอร์เกิร์ลส์)': ['Wonder Girls', 'wondergirls'],
  '2PM (ทูพีเอ็ม)': ['2PM', '2pm'],
  // foods and others
  'ทุเรียน (Durian)': ['Durian fruit', 'durian'],
  "เลย์ (Lay's)": ["Lay's potato chips", 'lays'],
  'ไก่ทอดหาดใหญ่ (Hat Yai Fried Chicken)': ['Hat Yai fried chicken', 'fried'],
  'หมูกระทะ (Moo Kratha)': ['Mu kratha Thai barbecue', 'kratha'],
  'ข้าวมันไก่ (Chicken Rice)': ['Khao man gai', 'mangai'],
  'ชานมไข่มุก (Boba Milk Tea)': ['Bubble tea', 'bubble'],
  'กล้วยแขก (Fried Banana)': ['Kluai khaek fried banana', 'banana'],
  'ข้าวไข่เจียว (Thai Omelette)': ['Khai chiao Thai omelette', 'omelet'],
  'ข้าวซอย (Khao Soi)': ['Khao soi noodles', 'khaosoi'],
  'หมูปิ้ง (Moo Ping)': ['Moo ping grilled pork skewers', 'ping'],
  'มาม่า (Mama)': ['Mama instant noodles Thailand', 'mama'],
  'เบนโตะ (Bento)': ['Bento box', 'bento'],
  'น้ำพริกกะปิ (Nam Prik Kapi)': ['Nam phrik kapi', 'phrik'],
  'ข้าวหลาม (Khao Lam)': ['Khao lam bamboo sticky rice', 'khaolam'],
  'ปาท่องโก๋ (Pa Tong Go)': ['Pa thong ko Thai doughnut', 'thong'],
  'ลิซ่า (Lisa)': ['Lisa Blackpink', 'lisa'],
}
const out = {}
const report = []
for (const [ans, [q, need]] of Object.entries(Q)) {
  const p = byAnswer.get(ans)
  if (!p) { report.push(ans + ' => no such answer'); continue }
  const f = await search(q, need)
  report.push(ans + ' => ' + (f?.title ?? 'NOT FOUND'))
  if (f) out[p.image_id] = f.url
  await sleep(1800)
}
fs.writeFileSync('scripts/image-fixes2.json', JSON.stringify(out, null, 1))
fs.writeFileSync('scripts/image-fixes2-report.txt', report.join('\n'))
console.log('found', Object.keys(out).length, 'of', Object.keys(Q).length)
