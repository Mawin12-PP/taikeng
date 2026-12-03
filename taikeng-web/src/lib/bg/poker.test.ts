import { test } from 'node:test'
import assert from 'node:assert/strict'
import { HOST, type Ctx, type P } from './types.ts'
import { pokerLogic, totalPotOf, settlementOf, simplifyTransfers, type PokerState } from './poker.ts'

const mkPlayers = (names: string[]): P[] => names.map((name, i) => ({ id: 'p' + (i + 1), name }))
const mkCtx = (players: P[], now = 1_000_000): Ctx => ({ now, players, rnd: Math.random })

function setupPoker(names = ['แอน', 'บอส', 'ชมพู่'], opts: Record<string, any> = {}) {
  const players = mkPlayers(names)
  const ctx = mkCtx(players)
  const s = pokerLogic.setup(players, { stack: 1000, sb: 10, bb: 20, ante: 0, blindMin: 0, ...opts }, { words: [] }, ctx)
  return { s, ctx, players }
}

const act = (s: PokerState, by: string, a: any, ctx: Ctx) => pokerLogic.act(s, by, a, ctx)

test('3-player full hand through showdown and chip conservation', () => {
  const { s, ctx } = setupPoker(['A', 'B', 'C'])
  assert.equal(s.phase, 'preflop')
  assert.equal(s.dealerId, 'p1')
  assert.equal(s.sbId, 'p2')
  assert.equal(s.bbId, 'p3')
  assert.equal(s.turnId, 'p1') // UTG/Dealer acts first preflop in 3-handed
  assert.equal(totalPotOf(s), 30)

  // Preflop: p1 calls 20, p2 calls +10, p3 checks
  assert.equal(act(s, 'p1', { t: 'call' }, ctx), undefined)
  assert.equal(s.turnId, 'p2')
  assert.equal(act(s, 'p2', { t: 'call' }, ctx), undefined)
  assert.equal(s.turnId, 'p3')
  assert.equal(act(s, 'p3', { t: 'check' }, ctx), undefined)

  // Flop: first active after dealer (p1) is p2
  assert.equal(s.phase, 'flop')
  assert.equal(s.turnId, 'p2')
  assert.equal(totalPotOf(s), 60)

  // p2 bets 40, p3 raises to 100, p1 folds, p2 calls
  assert.equal(act(s, 'p2', { t: 'bet', to: 40 }, ctx), undefined)
  assert.equal(act(s, 'p3', { t: 'bet', to: 80 }, ctx), undefined) // min raise 40+40=80
  assert.equal(act(s, 'p1', { t: 'fold' }, ctx), undefined)
  assert.equal(act(s, 'p2', { t: 'call' }, ctx), undefined)

  // Turn & River check-check
  assert.equal(s.phase, 'turn')
  assert.equal(s.turnId, 'p2')
  assert.equal(act(s, 'p2', { t: 'check' }, ctx), undefined)
  assert.equal(act(s, 'p3', { t: 'check' }, ctx), undefined)

  assert.equal(s.phase, 'river')
  assert.equal(act(s, 'p2', { t: 'check' }, ctx), undefined)
  assert.equal(act(s, 'p3', { t: 'check' }, ctx), undefined)

  assert.equal(s.phase, 'showdown')
  assert.equal(s.pots.length, 1)
  assert.equal(s.pots[0].amount, 220)
  assert.deepEqual(s.pots[0].eligible, ['p2', 'p3'])

  assert.equal(act(s, HOST, { t: 'pickWinner', pot: 0, id: 'p3' }, ctx), undefined)
  assert.equal(act(s, HOST, { t: 'confirmShowdown' }, ctx), undefined)
  assert.equal(s.phase, 'between')

  const totalChips = s.seats.reduce((sum, x) => sum + x.stack, 0)
  assert.equal(totalChips, 3000)
  assert.equal(s.seats.find(x => x.id === 'p3')!.stack, 1120)
})

test('Heads-up: Dealer is SB, acts first preflop and last postflop', () => {
  const { s, ctx } = setupPoker(['A', 'B'])
  assert.equal(s.dealerId, 'p1')
  assert.equal(s.sbId, 'p1')
  assert.equal(s.bbId, 'p2')
  assert.equal(s.turnId, 'p1')

  assert.equal(act(s, 'p1', { t: 'call' }, ctx), undefined)
  assert.equal(s.turnId, 'p2')
  assert.equal(act(s, 'p2', { t: 'check' }, ctx), undefined)

  assert.equal(s.phase, 'flop')
  assert.equal(s.turnId, 'p2') // BB acts first postflop
})

test('Side pots, uncalled overbet return, and split pot odd chip clockwise from dealer', () => {
  const { s, ctx } = setupPoker(['A', 'B', 'C'])
  // Adjust stacks before hand 2
  // Let's finish hand 1 quickly by folding
  act(s, 'p1', { t: 'fold' }, ctx)
  act(s, 'p2', { t: 'fold' }, ctx)
  assert.equal(s.phase, 'between')

  // Set custom odd stacks for a clean side-pot test
  s.seats[0].stack = 101 // A
  s.seats[1].stack = 300 // B (will be D in hand 2)
  s.seats[2].stack = 500 // C
  act(s, HOST, { t: 'startHand' }, ctx)
  // Hand 2: D=p2(B), SB=p3(C,10), BB=p1(A,20)
  assert.equal(s.dealerId, 'p2')
  assert.equal(s.turnId, 'p2')

  // B raises to 300 (All-in)
  assert.equal(act(s, 'p2', { t: 'bet', to: 300 }, ctx), undefined)
  // C raises to 500 (All-in, 200 uncalled if A has 101)
  assert.equal(act(s, 'p3', { t: 'bet', to: 500 }, ctx), undefined)
  // A calls All-in (101)
  assert.equal(act(s, 'p1', { t: 'call' }, ctx), undefined)

  assert.equal(s.phase, 'showdown')
  // Uncalled 200 should be returned to C (p3), leaving Main Pot (101*3=303) and Side Pot (199*2=398)
  assert.equal(s.seats.find(x => x.id === 'p3')!.stack, 200)
  assert.equal(s.pots.length, 2)
  assert.equal(s.pots[0].amount, 303)
  assert.deepEqual(s.pots[0].eligible.sort(), ['p1', 'p2', 'p3'])
  assert.equal(s.pots[1].amount, 398)
  assert.deepEqual(s.pots[1].eligible.sort(), ['p2', 'p3'])

  // Split Main Pot between p1 and p3: odd chip (303 / 2 = 151 rem 1) goes clockwise from D(p2) -> p3 gets 152, p1 gets 151!
  act(s, HOST, { t: 'pickWinner', pot: 0, id: 'p1' }, ctx)
  act(s, HOST, { t: 'pickWinner', pot: 0, id: 'p3' }, ctx)
  act(s, HOST, { t: 'pickWinner', pot: 1, id: 'p2' }, ctx)
  act(s, HOST, { t: 'confirmShowdown' }, ctx)

  assert.equal(s.seats.find(x => x.id === 'p1')!.stack, 151)
  assert.equal(s.seats.find(x => x.id === 'p2')!.stack, 398)
  assert.equal(s.seats.find(x => x.id === 'p3')!.stack, 200 + 152)
})

test('Min-raise rejection and Undo restoration', () => {
  const { s, ctx } = setupPoker(['A', 'B', 'C'])
  // p1 tries to raise to 30 (min is 40)
  assert.match(String(act(s, 'p1', { t: 'bet', to: 30 }, ctx)), /อย่างน้อย/)
  assert.equal(act(s, 'p1', { t: 'bet', to: 60 }, ctx), undefined)
  assert.equal(s.currentBet, 60)
  assert.equal(s.turnId, 'p2')

  // Undo restores p1's turn and chips
  assert.equal(act(s, HOST, { t: 'undo' }, ctx), undefined)
  assert.equal(s.turnId, 'p1')
  assert.equal(s.currentBet, 20)
  assert.equal(s.seats[0].stack, 1000)
})

test('Dynamic seat swapping mid-hand, late join, sitout, rebuy, cashOut, and settlement', () => {
  const { s, ctx, players } = setupPoker(['A', 'B', 'C'])
  // Swap B(p2) and C(p3) mid-hand -> seats become [A, C, B]
  assert.equal(act(s, HOST, { t: 'swapSeats', id1: 'p2', id2: 'p3' }, ctx), undefined)
  assert.deepEqual(s.seats.map(x => x.id), ['p1', 'p3', 'p2'])
  // p1 calls -> next clockwise after p1 is now p3!
  assert.equal(act(s, 'p1', { t: 'call' }, ctx), undefined)
  assert.equal(s.turnId, 'p3')

  // Late joiner D(p4) enters room mid-hand
  players.push({ id: 'p4', name: 'D' })
  assert.equal(act(s, HOST, { t: 'admit', id: 'p4', stack: 500, idx: 1 }, ctx), undefined)
  assert.deepEqual(s.seats.map(x => x.id), ['p1', 'p4', 'p3', 'p2'])
  const p4 = s.seats.find(x => x.id === 'p4')!
  assert.equal(p4.status, 'sitout')
  assert.equal(p4.waitNextHand, true)

  // p3 sits out mid-hand -> auto-folds and advances to p2
  assert.equal(act(s, HOST, { t: 'toggleSitout', id: 'p3' }, ctx), undefined)
  assert.equal(s.turnId, 'p2')

  // p2 folds -> p1 wins on fold -> between phase
  assert.equal(act(s, 'p2', { t: 'fold' }, ctx), undefined)
  assert.equal(s.phase, 'between')

  // p2 cashes out
  assert.equal(act(s, HOST, { t: 'cashOut', id: 'p2' }, ctx), undefined)
  assert.equal(s.seats.some(x => x.id === 'p2'), false)

  // p1 rebuys +500
  assert.equal(act(s, HOST, { t: 'rebuy', id: 'p1', amount: 500 }, ctx), undefined)

  // Start next hand -> p4 (waitNextHand) becomes active automatically!
  assert.equal(act(s, HOST, { t: 'startHand' }, ctx), undefined)
  assert.equal(s.seats.find(x => x.id === 'p4')!.status, 'active')
  assert.equal(s.seats.find(x => x.id === 'p3')!.status, 'sitout')

  // Settlement sums buyIn and current chips accurately
  const set = settlementOf(s, ctx)
  const netSum = set.reduce((sum, r) => sum + r.net, 0)
  assert.equal(netSum, 0) // closed chip conservation!
})

test('Blind timer doubles blinds for next hand via tick()', () => {
  const { s, ctx } = setupPoker(['A', 'B'], { blindMin: 10, sb: 10, bb: 20, ante: 5 })
  assert.equal(pokerLogic.tick!(s, { ...ctx, now: ctx.now + 5 * 60_000 }), false)
  assert.equal(pokerLogic.tick!(s, { ...ctx, now: ctx.now + 10 * 60_000 }), true)
  // Current hand stays 10/20, next hand becomes 20/40 + ante 10
  assert.equal(s.sb, 10)
  assert.equal(s.nextSb, 20)
  assert.equal(s.nextBb, 40)
  assert.equal(s.nextAnte, 10)
})

test('simplifyTransfers minimizes number of transfers and preserves exact net balances', () => {
  // Exact 2-group partition: {+200, -200} and {+100, -100} -> 2 transfers (not 3)
  const tx1 = simplifyTransfers([
    { id: '1', name: 'A', net: 200 },
    { id: '2', name: 'B', net: 100 },
    { id: '3', name: 'C', net: -200 },
    { id: '4', name: 'D', net: -100 },
  ])
  assert.equal(tx1.length, 2)
  assert.deepEqual(tx1, [
    { fromId: '3', fromName: 'C', toId: '1', toName: 'A', amount: 200 },
    { fromId: '4', fromName: 'D', toId: '2', toName: 'B', amount: 100 },
  ])

  // 5-player partition: {+100, -100} and {+300, -150, -150} -> 3 transfers (not 4)
  const rows2 = [
    { id: '1', name: 'A', net: 300 },
    { id: '2', name: 'B', net: 100 },
    { id: '3', name: 'C', net: -150 },
    { id: '4', name: 'D', net: -150 },
    { id: '5', name: 'E', net: -100 },
  ]
  const tx2 = simplifyTransfers(rows2)
  assert.equal(tx2.length, 3)

  // Verify net effect matches every player's net
  const applied = new Map<string, number>()
  for (const t of tx2) {
    assert.ok(t.amount > 0)
    applied.set(t.fromId, (applied.get(t.fromId) ?? 0) - t.amount)
    applied.set(t.toId, (applied.get(t.toId) ?? 0) + t.amount)
  }
  for (const r of rows2) {
    assert.equal(applied.get(r.id) ?? 0, r.net)
  }

  // All zero -> 0 transfers
  assert.deepEqual(simplifyTransfers([{ id: '1', name: 'A', net: 0 }, { id: '2', name: 'B', net: 0 }]), [])
})

test('cashOut mid-hand preserves pot chips via deadBets and non-turn sitout/cashOut preserves turnId', () => {
  const { s, ctx } = setupPoker(['A', 'B', 'C', 'D'])
  // Hand 1: D=p1(A), SB=p2(B,10), BB=p3(C,20), UTG=p4(D)
  assert.equal(s.turnId, 'p4')
  // p4 calls 20 -> turn moves to p1(A)
  assert.equal(act(s, 'p4', { t: 'call' }, ctx), undefined)
  assert.equal(s.turnId, 'p1')

  // Host puts non-turn player p2(B) on sitout -> turnId MUST stay on p1(A)!
  assert.equal(act(s, HOST, { t: 'toggleSitout', id: 'p2' }, ctx), undefined)
  assert.equal(s.turnId, 'p1')

  // p1 calls 20 -> turn moves to p3(C, BB)
  assert.equal(act(s, 'p1', { t: 'call' }, ctx), undefined)
  assert.equal(s.turnId, 'p3')

  // Host cashes out p4(D) who already put 20 in pot while it is p3(C)'s turn -> turnId stays p3(C), pot still 70!
  assert.equal(act(s, HOST, { t: 'cashOut', id: 'p4' }, ctx), undefined)
  assert.equal(s.turnId, 'p3')
  assert.equal(totalPotOf(s), 70) // p2(10) + p3(20) + p1(20) + deadBets(p4:20) = 70

  // Check Flop -> first clockwise after Dealer(p1) is p3!
  assert.equal(act(s, 'p3', { t: 'check' }, ctx), undefined)
  assert.equal(s.phase, 'flop')
  assert.equal(s.turnId, 'p3')
  assert.equal(act(s, 'p3', { t: 'bet', to: 30 }, ctx), undefined)
  assert.equal(act(s, 'p1', { t: 'fold' }, ctx), undefined)
  assert.equal(s.phase, 'between')
  assert.equal(totalPotOf(s), 0)
  assert.equal(s.seats.find(x => x.id === 'p3')!.stack, 1000 - 20 + 70)

  // Exact chip conservation across all 4 players (net sum = 0)
  const set = settlementOf(s, ctx)
  assert.equal(set.reduce((sum, r) => sum + r.net, 0), 0)
})

test('Single remaining active player already covering all-in goes straight to showdown', () => {
  const { s, ctx } = setupPoker(['A', 'B'])
  // Finish hand 1
  act(s, 'p1', { t: 'fold' }, ctx)
  assert.equal(s.phase, 'between')

  // Hand 2: p2 is Dealer/SB (10) with short stack 5, p1 is BB (20) with 1990
  s.seats[1].stack = 5
  s.seats[0].stack = 1995
  act(s, HOST, { t: 'startHand' }, ctx)

  // p2 posted 5 All-in, p1 posted 20 (covers 5) -> immediately goes to showdown returning 15 uncalled to p1!
  assert.equal(s.phase, 'showdown')
  assert.equal(s.pots.length, 1)
  assert.equal(s.pots[0].amount, 10)
  assert.equal(s.seats[0].stack, 1990) // 1995 - 20 + 15 uncalled returned
})
