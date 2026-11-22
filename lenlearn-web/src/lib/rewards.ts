export type Reward = {
  id: string
  title: string
  desc: string
  cost: number
  emoji: string
  color: string
  shade: string
}

export const REWARDS: Reward[] = [
  {
    id: 'drink',
    title: 'ชานม / กาแฟเย็น 1 แก้ว',
    desc: 'เดินลงมาซื้อน้ำด้วยกันแป๊บเดียว ห้ามฝากซื้อ',
    cost: 50,
    emoji: '🧋',
    color: '#1E9C9C',
    shade: '#137070',
  },
  {
    id: 'dummy',
    title: 'Dummy',
    desc: 'นัดเปิดวงไพ่ดัมมี่ เลิกหมกตัวอยู่ในห้องได้แล้ว',
    cost: 100,
    emoji: '🃏',
    color: '#1F4ED8',
    shade: '#12339A',
  },
  {
    id: 'cafe',
    title: 'นั่งคาเฟ่ / เดินเล่น',
    desc: 'เปลี่ยนบรรยากาศ ออกมาสูดอากาศข้างนอกด้วยกัน',
    cost: 120,
    emoji: '☕',
    color: '#3FA34D',
    shade: '#2B7A36',
  },
  {
    id: 'movie',
    title: 'ดูหนังด้วยกัน 1 เรื่อง',
    desc: 'บัตรชวนดูหนังในโรง ห้ามเบี้ยวเด็ดขาด',
    cost: 150,
    emoji: '🎬',
    color: '#8E5BB8',
    shade: '#673D8C',
  },
  {
    id: 'shabu',
    title: 'ชาบู',
    desc: 'ออกจากห้องมากินชาบูด้วยกัน จัดเต็มให้หายเหนื่อย',
    cost: 200,
    emoji: '🍲',
    color: '#F25C2A',
    shade: '#C2401A',
  },
  {
    id: 'karaoke',
    title: 'บอร์ดเกม / คาราโอเกะ',
    desc: 'ออกมาขำให้สุดเสียง พักหน้าจอสักวัน',
    cost: 250,
    emoji: '🎤',
    color: '#EE6A9B',
    shade: '#C2477A',
  },
  {
    id: 'daytrip',
    title: 'ทริปเที่ยว 1 วัน',
    desc: 'ตั๋วชวนออกนอกเมือง 1 วันเต็ม ปฏิเสธไม่ได้แล้ว!',
    cost: 350,
    emoji: '🚗',
    color: '#F5B700',
    shade: '#9A7400',
  },
]

export const rewardById = (id: string) => REWARDS.find(r => r.id === id)
