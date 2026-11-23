// Curates the Commons search results into scripts/image-final.json.
// Each accepted/rejected decision below comes from reading the "answer => file title" report by eye.
import fs from 'node:fs'

const f1 = JSON.parse(fs.readFileSync('scripts/image-fixes.json', 'utf8'))
const f2 = JSON.parse(fs.readFileSync('scripts/image-fixes2.json', 'utf8'))
const pics = JSON.parse(fs.readFileSync('../data/Picture_MasterData.json', 'utf8'))
const tr = JSON.parse(fs.readFileSync('../data/Transit_MasterData.json', 'utf8'))

const key = a => (a.match(/\(([^)]*)\)/)?.[1] ?? a).split('/')[0].trim()

// first pass results are only trusted for these (the rest were fan photos, cosplay of other things, or wrong subjects)
const ACCEPT1 = new Set([
  // anime
  'Doraemon', 'Dragon Ball', 'Sailor Moon', 'Death Note', 'Tokyo Ghoul', 'Fullmetal Alchemist', 'Yu-Gi-Oh!', 'Inuyasha', 'Beyblade',
  // movies
  'Titanic', 'Godzilla', 'Kung Fu Panda', 'Batman', 'Transformers', 'Squid Game', 'Harry Potter', 'Stranger Things',
  // thai celebs
  'Nadech', 'Yaya', 'Bella Ranee', 'Bird Thongchai', 'Mum Jokmok', 'Toon Bodyslam', 'Udom Taepanich', 'Chompoo', 'Win', 'Nont Tanont',
  'Jeff Satur', 'Billkin', 'PP Krit', 'Kong Huayrai', 'MILLI', 'Peck Palitchoke', 'Jintara Poonlarp',
  // food
  'Som Tum', 'Tom Yum Goong', 'Pad Thai', 'Mango Sticky Rice', 'Pad Krapow', 'Thai Tea', 'Pork Leg Rice', 'Boat Noodles', 'Khanom Krok',
  'Khanom Tokyo', 'Roti Sai Mai', 'Pocky', 'Crispy Fish Balls', 'Hanami',
])
const animals = new Set(pics.filter(p => p.category.startsWith('Animals')).map(p => key(p.answer_name)))
const items = new Set(pics.filter(p => p.category.startsWith('Everyday')).map(p => key(p.answer_name)))
const REJECT = new Set(['Flamingo', 'Sloth', 'Mirror', 'Slippers / Flip-flops', 'Slippers', 'Eyeglasses', 'Umbrella', 'Tumbler'])
// second pass: K-Pop groups and a few foods; these were reviewed too
const REJECT2 = new Set(['Khao Soi', 'Boba Milk Tea', 'Thai Omelette', 'Hat Yai Fried Chicken'])

const pictures = {}
for (const p of pics) {
  const k = key(p.answer_name)
  const f = f1.pictures[p.image_id]
  const g = f2[p.image_id]
  if (g && !REJECT2.has(k)) pictures[p.image_id] = g
  else if (f && (ACCEPT1.has(k) || ((animals.has(k) || items.has(k)) && !REJECT.has(k)))) pictures[p.image_id] = f
}

// landmarks near stations: rejected where the match was clearly a different place or a pet/bird/eclipse photo
const REJECT_LM = ['ตึกแดง', 'ย่านคาเฟ่และไลฟ์สไตล์อารีย์', 'อนุสาวรีย์ชัยสมรภูมิ', 'ท้องฟ้าจำลอง', 'วัน อุดมสุข', 'ไอคอนสยาม', 'วัดพระเชตุพน', 'ศาลพระพิฆเนศ', 'วัดหัวลำโพง', 'สวนวชิรเบญจทัศ']
const landmarks = {}
for (const s of tr)
  for (let i = 0; i < (s.nearby_landmarks ?? []).length; i++) {
    const l = s.nearby_landmarks[i]
    const id = s.station_id + '_' + i
    if (f1.landmarks[id] && !REJECT_LM.some(r => l.landmark_name.includes(r))) landmarks[id] = f1.landmarks[id]
  }

fs.writeFileSync('scripts/image-final.json', JSON.stringify({ pictures, landmarks }, null, 1))
const byCat = {}
for (const p of pics) if (pictures[p.image_id]) byCat[p.category] = (byCat[p.category] ?? 0) + 1
console.log('pictures', Object.keys(pictures).length, byCat, 'landmarks', Object.keys(landmarks).length)

// ---- third pass (reviewed): only these were kept
{
  const f3 = JSON.parse(fs.readFileSync('scripts/image-fixes3.json', 'utf8'))
  const ACCEPT3 = new Set([
    'Demon Slayer', 'Slam Dunk', 'Jujutsu Kaisen', 'Spy x Family', 'Digimon', 'Bleach', 'My Hero Academia', 'Chainsaw Man', 'Hunter x Hunter',
    'Haikyu!!', 'Saint Seiya', 'Gintama', 'One Punch Man', 'The Avengers', 'Spider-Man', 'Minions', 'Inception', 'Dae Jang Geum', 'Fried Banana',
  ])
  const cur = JSON.parse(fs.readFileSync('scripts/image-final.json', 'utf8'))
  let addP = 0, addL = 0
  for (const p of pics) {
    const k = key(p.answer_name)
    if (f3.pictures[p.image_id] && ACCEPT3.has(k) && !cur.pictures[p.image_id]) { cur.pictures[p.image_id] = f3.pictures[p.image_id]; addP++ }
  }
  const ACCEPT_LM = ['Central Ladprao', 'Siam Square', 'Bangkok Planetarium', 'Victory Monument', 'IMPACT Muang Thong Thani']
  for (const s of tr)
    for (let i = 0; i < (s.nearby_landmarks ?? []).length; i++) {
      const l = s.nearby_landmarks[i]
      const id = s.station_id + '_' + i
      const en = l.landmark_name.match(/\(([^)]*)\)/)?.[1]?.replace(/\s*\/.*$/, '').replace(/&/g, ' ')
      if (f3.landmarks[id] && en && ACCEPT_LM.includes(en) && !cur.landmarks[id]) { cur.landmarks[id] = f3.landmarks[id]; addL++ }
    }
  fs.writeFileSync('scripts/image-final.json', JSON.stringify(cur, null, 1))
  console.log('third pass added pictures', addP, 'landmarks', addL)
}
