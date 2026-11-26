// Headless playthrough of the kitchen sim: cook both dishes, serve one, wash the plate, lose a day.
// Run: node scripts/kitchen-check.mjs   (Node strips the TS types itself)
import assert from 'node:assert/strict'
import { newGame, addPlayer, setInput, padEvent, startDay, step, W, goalFor } from '../src/lib/kitchen/sim.ts'

const g = newGame()
const p = addPlayer(g, 'a', '#f00')
startDay(g)
g.spawnIn = 1e9

const wait = s => { for (let t = 0; t < s; t += 0.05) { setInput(g, 'a', 0, 0); step(g, 0.05) } }
// stand at (x,y), face (dx,dy), press grab
const grab = (x, y, dx, dy) => { p.x = x; p.y = y; setInput(g, 'a', dx, dy); step(g, 0.02); setInput(g, 'a', 0, 0); padEvent(g, 'a', { t: 'grab' }); step(g, 0.02) }
const N = [0, -1], S = [0, 1], E = [1, 0]
const label = () => p.hold && JSON.stringify([p.hold.k, p.hold.s, p.hold.c.map(x => x.k + x.s)])

// fried egg: crate -> stove -> 4 s -> cooked
grab(1.5, 2.5, ...N); assert.equal(p.hold.k, 'egg')
grab(3.5, 7.5, ...S); assert.equal(p.hold, null); wait(4.2)
assert.equal(g.cells[8 * W + 3].item.s, 2, 'egg cooked')
// plate on counter, rice onto it, cooked egg onto it, pick the plate up
grab(4.5, 2.5, ...N); assert.equal(p.hold.k, 'plate'); assert.equal(g.plates, 3)
grab(4.5, 3.5, ...S); assert.equal(p.hold, null) // counter (4,4)
grab(3.5, 2.5, ...N); assert.equal(p.hold.k, 'rice')
grab(4.5, 3.5, ...S); assert.equal(p.hold, null, 'rice went onto the plate')
grab(3.5, 7.5, ...S); assert.equal(p.hold.k, 'egg')
grab(4.5, 3.5, ...S); assert.equal(p.hold, null, 'egg went onto the plate')
grab(4.5, 3.5, ...S); assert.equal(label(), '["plate",0,["rice2","egg2"]]')

// serve: a waiting customer at the table (11,2) takes it
g.customers.push({ id: 1, table: 2 * W + 11, x: 12.5, y: 2.5, sx: 12.5, sy: 2.5, st: 'wait', dish: 'egg', patience: 40, max: 50, t: 0, angry: false })
grab(10.5, 2.5, ...E); assert.equal(p.hold, null)
wait(0.1)
assert.equal(g.customers[0].st, 'eat'); assert.ok(g.earned >= 10, 'got paid')
// dirty plate back to the sink, hold act 3 s, plate returns to the stack
grab(10.5, 2.5, ...E); assert.ok(p.hold.dirty)
grab(5.5, 7.5, ...S); assert.equal(p.hold, null)
padEvent(g, 'a', { t: 'act', down: true }); wait(3.2); padEvent(g, 'a', { t: 'act', down: false })
assert.equal(g.plates, 4, 'plate washed')

// chicken: crate -> board, chop 2 s, stove 4 s
grab(2.5, 2.5, ...N); assert.equal(p.hold.k, 'chicken')
grab(2.5, 7.5, ...S) // board (2,8)
padEvent(g, 'a', { t: 'act', down: true }); wait(2.2); padEvent(g, 'a', { t: 'act', down: false })
grab(2.5, 7.5, ...S); assert.equal(p.hold.s, 1, 'chopped')
grab(4.5, 7.5, ...S); wait(4.2); assert.equal(g.cells[8 * W + 4].item.s, 2, 'chicken cooked')
wait(4.2); assert.equal(g.cells[8 * W + 4].item.s, 3, 'left on the stove it burns')

// a player with a dead link stops by itself
p.x = 6.5; p.y = 5.5; setInput(g, 'a', 1, 0); step(g, 0.1); const x0 = p.x; g.clock += 1; step(g, 0.1)
assert.equal(p.x, x0, 'no input for 500 ms means standing still')

// the bottom row has floor cells with no wall below: the map edge must still stop players
for (const x of [1.5, 8.5, 13.5]) {
  p.x = x; p.y = 7.5
  for (let i = 0; i < 120; i++) { setInput(g, 'a', 0, 1); step(g, 1 / 60) }
  assert.ok(p.y <= 9 - 0.29, `walked off the map at x ${x}: y ${p.y}`)
}

// nobody served: customers go angry, 3 strikes end the run
const g2 = newGame(); addPlayer(g2, 'a', '#f00'); startDay(g2)
for (let t = 0; t < 400 && g2.phase === 'day'; t += 0.1) step(g2, 0.1)
assert.notEqual(g2.phase, 'day'); assert.ok(g2.earned < goalFor(1))
console.log('kitchen sim ok, run ended:', g2.reason)
