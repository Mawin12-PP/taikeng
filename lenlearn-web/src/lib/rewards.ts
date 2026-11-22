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
    id: 'dummy',
    title: 'Dummy',
    desc: 'นัดเปิดวงไพ่ดัมมี่ เลิกหมกตัวอยู่ในห้องได้แล้ว',
    cost: 10,
    emoji: '🃏',
    color: '#1F4ED8',
    shade: '#12339A',
  },
  {
    id: 'dessert',
    title: 'ของหวานเพิ่มพลัง',
    desc: 'เดินออกมาเติมความหวานด้วยกันสักหน่อย ห้ามฝากซื้อ',
    cost: 50,
    emoji: '🧋',
    color: '#1E9C9C',
    shade: '#137070',
  },
  {
    id: 'shabu',
    title: 'ชาบู',
    desc: 'ออกจากห้องมากินชาบูด้วยกัน จัดเต็มให้หายเหนื่อย',
    cost: 100,
    emoji: '🍲',
    color: '#F25C2A',
    shade: '#C2401A',
  },
  {
    id: 'boardgame',
    title: 'บอร์ดเกม',
    desc: 'ชวนออกมาเปิดโต๊ะเล่นบอร์ดเกม พักหน้าจอสักวัน',
    cost: 150,
    emoji: '🎲',
    color: '#8E5BB8',
    shade: '#673D8C',
  },
  {
    id: 'trip',
    title: 'เที่ยว',
    desc: 'ตั๋วชวนออกไปเที่ยวด้วยกัน ปฏิเสธไม่ได้แล้ว!',
    cost: 350,
    emoji: '🚗',
    color: '#F5B700',
    shade: '#9A7400',
  },
]

export const rewardById = (id: string) => REWARDS.find(r => r.id === id)
