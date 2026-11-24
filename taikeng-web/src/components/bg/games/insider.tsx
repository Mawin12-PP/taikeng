'use client'
// คนวงใน (Insider): find the secret word with yes/no questions, then find the insider who already knew it.
import { HOST, nameOf, pickOne, shuffled, topVoted, type GameLogic } from '@/lib/bg/types'
import { Banner, Chip, Countdown, Hold, Log, PickPlayer, Section, useName, useUi, type PhoneProps, type ScreenProps } from '../ui'
import type { GameMod } from '../registry'

type Ans = 'yes' | 'no' | 'idk'
type S = {
  master: string
  insider: string
  word: string
  phase: 'ask' | 'talk' | 'vote1' | 'vote2' | 'tie' | 'end'
  askStart: number
  until: number
  last: { a: Ans; n: number } | null
  guesser: string | null
  v1: Record<string, boolean>
  v2: Record<string, string>
  tied: string[]
  accused: string | null
  result: '' | 'lost' | 'commons' | 'insider'
  why: string
  log: string[]
}

function finish(s: S, who: S['result'], why: string) { s.phase = 'end'; s.result = who; s.why = why; s.until = 0 }

function closeVote1(s: S, ctx: { players: { id: string }[] }) {
  const voters = ctx.players.map(p => p.id).filter(id => id !== s.guesser)
  const yes = voters.filter(id => s.v1[id]).length
  const major = yes > voters.length / 2
  const isIns = s.guesser === s.insider
  s.log.push(`โหวตคนทายถูก: ใช่ ${yes} / ${voters.length}`)
  if (major && isIns) return finish(s, 'commons', 'จับคนวงในได้ คือคนที่ทายถูก')
  if (major && !isIns) return finish(s, 'insider', 'กล่าวหาคนทายถูกผิดคน')
  if (!major && isIns) return finish(s, 'insider', 'ปล่อยคนวงในที่ทายถูกไป')
  s.phase = 'vote2'
}

function closeVote2(s: S) {
  const { top } = topVoted(s.v2)
  if (top.length > 1) { s.phase = 'tie'; s.tied = top; return }
  accuse(s, top[0])
}
function accuse(s: S, id: string) {
  s.accused = id
  if (id === s.insider) finish(s, 'commons', 'ชี้ถูกตัว คนวงในถูกจับได้')
  else finish(s, 'insider', 'ชี้ผิดตัว คนวงในรอด')
}

const logic: GameLogic<S> = {
  id: 'insider', title: 'จอมบงการเงาซ่อนเงื่อน', icon: 'search', min: 4, max: 10,
  blurb: 'ถามพิธีกรแบบ ใช่/ไม่ใช่ จนได้คำลับในเวลา แต่ในกลุ่มมีคนวงในที่รู้คำอยู่แล้วแอบพาไป ต้องจับให้ได้',
  options: [{ key: 'mins', label: 'เวลาถาม (นาที)', type: 'num', def: 5, min: 2, max: 10 }],
  setup(players, o, data, ctx) {
    const ids = shuffled(players.map(p => p.id), ctx.rnd)
    const word = data.words.length ? pickOne(data.words, ctx.rnd) : 'ช้าง'
    return {
      master: ids[0], insider: ids[1], word, phase: 'ask', askStart: ctx.now, until: ctx.now + (o.mins ?? 5) * 60e3,
      last: null, guesser: null, v1: {}, v2: {}, tied: [], accused: null, result: '', why: '', log: [],
    }
  },
  tick(s, ctx) {
    if (!s.until || ctx.now < s.until) return false
    if (s.phase === 'ask') { finish(s, 'lost', 'หมดเวลา ไม่มีใครทายคำได้ ทุกคนแพ้'); return true }
    if (s.phase === 'talk') { s.phase = 'vote1'; s.until = 0; return true }
    return false
  },
  act(s, by, a, ctx) {
    const isM = by === s.master || by === HOST
    if (a.t === 'guessed' && isM && s.phase === 'ask') {
      if (!ctx.players.some(p => p.id === a.id) || a.id === s.master) return 'เลือกคนที่ทายถูก'
      s.guesser = a.id
      const used = ctx.now - s.askStart
      s.phase = 'talk'; s.until = ctx.now + Math.max(15e3, used)
      s.log.push(`${nameOf(ctx, a.id)} ทายถูก ใช้เวลา ${Math.round(used / 1000)} วินาที`); return
    }
    if (a.t === 'skipTalk' && isM && s.phase === 'talk') { s.phase = 'vote1'; s.until = 0; return }
    if (a.t === 'v1' && s.phase === 'vote1') {
      if (by === s.guesser) return 'คนที่ถูกโหวตไม่ต้องโหวต'
      s.v1[by] = !!a.v
      const voters = ctx.players.filter(p => p.id !== s.guesser)
      if (voters.every(p => p.id in s.v1)) closeVote1(s, ctx)
      return
    }
    if (a.t === 'v2' && s.phase === 'vote2') {
      if (a.id === by) return 'ชี้ตัวเองไม่ได้'
      if (!ctx.players.some(p => p.id === a.id)) return 'เลือกผู้เล่น'
      s.v2[by] = a.id
      if (ctx.players.every(p => p.id in s.v2)) closeVote2(s)
      return
    }
    if (a.t === 'tie' && s.phase === 'tie' && (by === s.guesser || by === HOST)) {
      if (!s.tied.includes(a.id)) return 'เลือกจากคนที่คะแนนเท่ากัน'
      accuse(s, a.id); return
    }
    return 'ทำแบบนี้ไม่ได้'
  },
  pub(s, ctx) {
    const end = s.phase === 'end'
    return {
      master: s.master, phase: s.phase, until: s.until, last: s.last, guesser: s.guesser,
      v1n: Object.keys(s.v1).length, v1need: ctx.players.length - 1, v2n: Object.keys(s.v2).length,
      v1: end ? s.v1 : null, v2: end ? s.v2 : null, counts: s.phase === 'tie' || end ? topVoted(s.v2).counts : null,
      tied: s.tied, accused: s.accused, result: s.result, why: s.why, log: s.log,
      word: end ? s.word : null, insider: end ? s.insider : null,
      voted1: Object.keys(s.v1), voted2: Object.keys(s.v2),
    }
  },
  priv: (s, pid) => ({
    role: pid === s.master ? 'master' : pid === s.insider ? 'insider' : 'common',
    word: pid === s.master || pid === s.insider ? s.word : null,
  }),
}

const RT: Record<string, string> = { master: 'Master', insider: 'Insider', common: 'Commoner' }

function Result({ g }: { g: any }) {
  const name = useName()
  return (
    <div className="bg-stage center">
      <Banner tone={g.result === 'insider' ? 'bad' : g.result === 'commons' ? 'ok' : 'ink'} kicker="จบเกม" title={g.result === 'lost' ? 'ทุกคนแพ้' : g.result === 'commons' ? 'พิธีกรกับชาวบ้านชนะ' : 'คนวงในชนะ'} sub={g.why} />
      <p>คำลับคือ <b className="h2">{g.word}</b></p>
      <p>คนวงในคือ <b>{name(g.insider)}</b> · พิธีกร {name(g.master)}</p>
      <Log lines={g.log} />
    </div>
  )
}

function Screen({ g, host }: ScreenProps) {
  const name = useName()
  const { players } = useUi()
  if (g.phase === 'end') return <Result g={g} />
  return (
    <div className="bg-stage center">
      {g.phase === 'ask' && <>
        <Banner tone="accent" kicker={<>พิธีกร {name(g.master)}</>} title="ถามหาคำลับ" sub="ถามพิธีกรได้เฉพาะคำถามที่ตอบ ใช่ / ไม่ใช่ / ไม่รู้ ทายได้แล้วพิธีกรแตะชื่อคนทายถูกบนมือถือ" />
        <Countdown until={g.until} big />
      </>}
      {g.phase === 'talk' && <>
        <Banner tone="ink" kicker={<>{name(g.guesser)} ทายถูก</>} title="ใครคือคนวงใน" sub="คุยกันในวง เวลาเท่ากับที่ใช้ทายคำ" right={<button className="btn btn-lg bg-banner-btn" onClick={() => host({ t: 'skipTalk' })}>ไปโหวตเลย</button>} />
        <Countdown until={g.until} big />
      </>}
      {g.phase === 'vote1' && <>
        <Banner tone="gold" kicker="โหวตรอบแรก บนมือถือ" title={<>{name(g.guesser)} คือคนวงในหรือไม่</>} sub={`โหวตแล้ว ${g.v1n}/${g.v1need}`} />
        <div className="bg-chips big">{players.filter(p => p.id !== g.guesser).map(p => <Chip key={p.id} id={p.id} tone={g.voted1.includes(p.id) ? 'ok' : 'dim'} />)}</div>
      </>}
      {g.phase === 'vote2' && <>
        <Banner tone="bad" kicker="โหวตรอบสอง บนมือถือ" title="ชี้ตัวคนวงใน" sub={`เลือกแล้ว ${g.v2n}/${players.length}`} />
        <div className="bg-chips big">{players.map(p => <Chip key={p.id} id={p.id} tone={g.voted2.includes(p.id) ? 'ok' : 'dim'} />)}</div>
      </>}
      {g.phase === 'tie' && <Banner tone="ink" kicker="คะแนนเท่ากัน" title={<>{name(g.guesser)} เป็นคนตัดสิน</>} sub={g.tied.map(name).join(', ')} />}
    </div>
  )
}

function Phone({ g, me, act }: PhoneProps) {
  const { myId, players } = useUi()
  const name = useName()
  if (g.phase === 'end') return <Section title="จบเกม"><p><b>{g.why}</b></p><p>คำลับ: {g.word} · คนวงใน: {name(g.insider)}</p></Section>
  const isM = me.role === 'master'
  return (
    <div className="bg-stack">
      <Hold label="กดค้างเพื่อดูบทบาท">
        <b className="h1">{RT[me.role]}</b>
        {me.word ? <p>คำลับ: <b className="h1">{me.word}</b></p> : <p className="muted">คุณไม่รู้คำลับ</p>}
      </Hold>
      {isM && g.phase === 'ask' && (
        <Section title={<>คุณเป็นพิธีกร <Countdown until={g.until} /></>}>
          <p>ตอบคำถามด้วยปากเปล่า ใช่ / ไม่ใช่ / ไม่รู้</p>
          <p className="small muted">มีคนพูดคำลับถูก แตะชื่อคนนั้น</p>
          <PickPlayer ids={players.filter(p => p.id !== myId).map(p => p.id)} onPick={id => act({ t: 'guessed', id })} />
        </Section>
      )}
      {!isM && g.phase === 'ask' && <Section title={<>ถามพิธีกร <Countdown until={g.until} /></>}><p className="muted">ถามได้แค่คำถามที่ตอบ ใช่ / ไม่ใช่ / ไม่รู้</p></Section>}
      {g.phase === 'talk' && <Section title={<>คุยหาคนวงใน <Countdown until={g.until} /></>}><p>{name(g.guesser)} ทายถูก</p>{isM && <button className="btn btn-sec" onClick={() => act({ t: 'skipTalk' })}>ไปโหวตเลย</button>}</Section>}
      {g.phase === 'vote1' && (g.guesser === myId ? <Section title="คนอื่นกำลังโหวตว่าคุณเป็นคนวงในหรือไม่"><p className="muted">รอผล</p></Section> : (
        <Section title={name(g.guesser) + ' คือคนวงในหรือไม่'}>
          {g.voted1.includes(myId) ? <p className="muted">โหวตแล้ว รอคนอื่น</p> : (
            <div className="bg-row"><button className="btn btn-sec btn-lg grow" onClick={() => act({ t: 'v1', v: true })}>ใช่</button><button className="btn btn-sec btn-lg grow" onClick={() => act({ t: 'v1', v: false })}>ไม่ใช่</button></div>
          )}
        </Section>
      ))}
      {g.phase === 'vote2' && (
        <Section title="ใครคือคนวงใน">
          {g.voted2.includes(myId) ? <p className="muted">เลือกแล้ว รอคนอื่น</p> : <PickPlayer ids={players.filter(p => p.id !== myId).map(p => p.id)} onPick={id => act({ t: 'v2', id })} />}
        </Section>
      )}
      {g.phase === 'tie' && (g.guesser === myId ? (
        <Section title="คะแนนเท่ากัน คุณเป็นคนตัดสิน"><PickPlayer ids={g.tied} onPick={id => act({ t: 'tie', id })} /></Section>
      ) : <Section title="คะแนนเท่ากัน"><p className="muted">{name(g.guesser)} กำลังตัดสิน</p></Section>)}
    </div>
  )
}

const mod: GameMod = {
  logic, Screen, Phone, needsWords: true,
  howto: [
    'พิธีกรรู้คำลับ คนวงใน 1 คนก็รู้แต่ต้องเนียน ที่เหลือเป็นชาวบ้าน',
    'ถามพิธีกรด้วยปากเปล่า พิธีกรตอบได้แค่ ใช่ / ไม่ใช่ / ไม่รู้ ทายไม่ได้ในเวลา ทุกคนแพ้',
    'ทายได้แล้ว คุยหาคนวงในเท่ากับเวลาที่ใช้ทาย แล้วโหวตว่าคนทายถูกเป็นคนวงในไหม',
    'ถ้าไม่ใช่ ทุกคนชี้พร้อมกัน เสมอให้คนทายถูกตัดสิน',
  ],
}
export default mod
