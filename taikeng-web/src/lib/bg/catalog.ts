// Static list of board games for the party home page (server side, no game code).
// Keep ids in sync with components/bg/registry.ts.
export type BgInfo = { id: string; title: string; icon: string; players: string; tagline: string; soon?: boolean }

export const BG_CATALOG: BgInfo[] = [
  { id: 'codenames', title: 'รหัสลับแห่งยุทธภพ', icon: 'grid', players: '2 ทีม', tagline: 'ใช้ 2 จอ: จอกลางให้ผู้เล่นแตะคำ และจอหัวหน้าทีม 1 เครื่อง ใบ้ด้วยปากเปล่า' },
  { id: 'hues', title: 'ปริศนาเฉดสีสวรรค์', icon: 'palette', players: '3–10 คน', tagline: 'คนใบ้เลือกสีลับแล้วใบ้ด้วยคำ ทุกคนผลัดกันจิ้มสีบนมือถือตัวเอง' },
  { id: 'insider', title: 'จอมบงการเงาซ่อนเงื่อน', icon: 'search', players: '4–10 คน', tagline: 'ถามพิธีกรหาคำลับ แล้วจับคนวงในที่แอบรู้คำอยู่แล้ว' },
  { id: 'coup', title: 'ศึกชิงอำนาจวังหลวง', icon: 'crown', players: '2–6 คน', tagline: 'บลัฟบทบาทลับ เก็บเหรียญ ล้มคนอื่นจนเหลือคนสุดท้าย' },
  { id: 'onenight', title: 'ราตรีเดียวล่าอสูรหมาป่า', icon: 'flame', players: '3–10 คน', tagline: 'คืนเดียวจบ สลับการ์ดกันมั่ว แล้วโหวตหาหมาป่า' },
  { id: 'werewolf', title: 'อาถรรพ์หมู่บ้านหมาป่าโลหิต', icon: 'paw', players: '4–10 คน', tagline: 'กลางคืนหมาป่าล่า กลางวันโหวตแขวนคอ' },
  { id: 'avalon', title: 'ตำนานอัศวินพิชิตไส้ศึก', icon: 'swords', players: '5–10 คน', tagline: 'ฝ่ายดีทำภารกิจ ฝ่ายร้ายแฝงตัวทำลาย' },
  { id: 'blades', title: 'ศึกบุปผาซ่อนคมดาบ', icon: 'heart', players: '5–10 คน', tagline: 'ปกป้องกุหลาบขาวจากฝ่ายดาบ' },
  { id: 'poker', title: 'ยุทธจักรเซียนพนัน', icon: 'coins', players: '2–10 คน', tagline: 'โป๊กเกอร์ไพ่จริง + ชิปดิจิทัล: จอกลางคุม Pot เทิร์น ที่นั่ง และสรุปโอนเงิน · มือถือกด Bet / Call / Raise' },
]
