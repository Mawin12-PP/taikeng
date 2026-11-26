'use client'
// Three.js view of the kitchen sim. It only reads the Game state, never changes it.
// No model or image files: every shape is built here and every texture is painted on a canvas at start-up,
// so there is nothing to download or license.
import * as THREE from 'three'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import { MAP, W, H, progress, DISH_NAME, type Game, type Item } from './sim'

const LABEL: Record<string, string> = { C: 'เคาน์เตอร์', E: 'ไข่', K: 'ไก่', R: 'ข้าว', P: 'จาน', B: 'เขียง', F: 'เตา', S: 'อ่างล้าง', X: 'ถังขยะ', T: 'โต๊ะ' }
const TOP = 0.9 // counter height
const CRATE_TOP = TOP + 0.2
const TABLE_TOP = 0.74
const topOf = (ch: string) => ('EKR'.includes(ch) ? CRATE_TOP : ch === 'T' ? TABLE_TOP : ch === 'X' ? 0.8 : TOP)
// where an item rests on each station
const slotY = (ch: string) => (ch === 'F' ? TOP + 0.08 : ch === 'S' ? TOP - 0.12 : ch === 'B' ? TOP + 0.05 : ch === 'T' ? TABLE_TOP + 0.01 : TOP)

/* ---------- shared geometry and materials ---------- */
const geos = new Map<string, THREE.BufferGeometry>()
const geo = <T extends THREE.BufferGeometry>(key: string, make: () => T) => { let g = geos.get(key); if (!g) geos.set(key, (g = make())); return g as T }
// every box gets soft rounded edges (toy-like look); Flat is for floor and wall slabs that must join seamlessly
const B = (w: number, h: number, d: number) => geo(`b${w},${h},${d}`, () => new RoundedBoxGeometry(w, h, d, 4, Math.min(0.06, w * 0.35, h * 0.35, d * 0.35)))
const Flat = (w: number, h: number, d: number) => geo(`f${w},${h},${d}`, () => new THREE.BoxGeometry(w, h, d))
const Cy = (rt: number, rb: number, h: number, s = 20) => geo(`c${rt},${rb},${h},${s}`, () => new THREE.CylinderGeometry(rt, rb, h, Math.max(s, 32)))
const Sp = (r: number) => geo(`s${r}`, () => new THREE.SphereGeometry(r, 32, 24))
const To = (r: number, t: number) => geo(`t${r},${t}`, () => new THREE.TorusGeometry(r, t, 12, 40))

const mats = new Map<string, THREE.MeshStandardMaterial>()
const mat = (color: number, rough = 0.75, metal = 0) => {
  const k = color + '/' + rough + '/' + metal
  let m = mats.get(k)
  if (!m) mats.set(k, (m = new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal })))
  return m
}
const STEEL = () => mat(0xc4c9ce, 0.35, 0.8)

type V3 = [number, number, number]
function add(parent: THREE.Object3D, g: THREE.BufferGeometry, m: THREE.Material, p: V3 = [0, 0, 0], s: V3 = [1, 1, 1], r: V3 = [0, 0, 0]) {
  const o = new THREE.Mesh(g, m)
  o.position.set(...p); o.scale.set(...s); o.rotation.set(...r)
  o.castShadow = o.receiveShadow = true
  parent.add(o)
  return o
}

/* ---------- canvas textures (built once per scene, needs the DOM) ---------- */
let seed = 7
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647
function paint(size: number, draw: (x: CanvasRenderingContext2D, s: number) => void) {
  const cv = document.createElement('canvas'); cv.width = cv.height = size
  draw(cv.getContext('2d')!, size)
  const t = new THREE.CanvasTexture(cv)
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4
  return t
}
function speckle(x: CanvasRenderingContext2D, s: number, n: number, a: number) {
  for (let i = 0; i < n; i++) { x.fillStyle = `rgba(${rnd() < 0.5 ? '0,0,0' : '255,255,255'},${a * rnd()})`; x.fillRect(rnd() * s, rnd() * s, 1 + rnd() * 2, 1 + rnd() * 2) }
}
function grain(x: CanvasRenderingContext2D, s: number, base: string, vertical: boolean, lines = 40) {
  x.fillStyle = base; x.fillRect(0, 0, s, s)
  for (let i = 0; i < lines; i++) {
    x.strokeStyle = `rgba(60,35,15,${0.08 + rnd() * 0.15})`; x.lineWidth = 0.5 + rnd() * 1.5
    const o = rnd() * s; x.beginPath()
    for (let t = 0; t <= s; t += 8) { const w = Math.sin(t / 30 + o) * 3; if (vertical) x.lineTo(o + w, t); else x.lineTo(t, o + w) }
    x.stroke()
  }
  speckle(x, s, 300, 0.08)
}
function textures() {
  return {
    tile: paint(128, (x, s) => {
      x.fillStyle = '#cfc6b4'; x.fillRect(0, 0, s, s)
      for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { x.fillStyle = (i + j) % 2 ? '#efe9dc' : '#e2dac9'; x.fillRect(i * 64 + 2, j * 64 + 2, 60, 60) }
      speckle(x, s, 500, 0.06)
    }),
    plank: paint(128, (x, s) => {
      for (let i = 0; i < 4; i++) {
        x.save(); x.beginPath(); x.rect(0, i * 32, s, 32); x.clip()
        grain(x, s, ['#9c6b40', '#a8784b', '#93623a', '#a27145'][i], false, 10)
        x.restore()
        x.fillStyle = 'rgba(40,20,5,.55)'; x.fillRect(0, i * 32, s, 2)
        x.fillRect((i * 47) % s, i * 32, 2, 32)
      }
    }),
    wood: paint(128, (x, s) => grain(x, s, '#c39463', true)),
    darkWood: paint(128, (x, s) => grain(x, s, '#7a5233', true)),
    crate: paint(128, (x, s) => {
      grain(x, s, '#c9a26a', false, 25)
      x.fillStyle = 'rgba(50,30,10,.6)'; for (let i = 1; i < 4; i++) x.fillRect(0, i * 32 - 2, s, 4)
    }),
    stone: paint(128, (x, s) => { x.fillStyle = '#ece8e0'; x.fillRect(0, 0, s, s); speckle(x, s, 900, 0.18) }),
    plaster: paint(128, (x, s) => { x.fillStyle = '#efe6d6'; x.fillRect(0, 0, s, s); speckle(x, s, 1200, 0.05) }),
    outline: paint(128, (x, s) => { x.strokeStyle = '#fff'; x.lineWidth = 10; x.beginPath(); x.roundRect(8, 8, s - 16, s - 16, 14); x.stroke() }),
  }
}
type Tex = ReturnType<typeof textures>
const texMat = (map: THREE.Texture, rough = 0.8, color = 0xffffff) => new THREE.MeshStandardMaterial({ map, roughness: rough, color })

function textSprite(text: string, w = 128, h = 48) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h
  const x = cv.getContext('2d')!
  x.fillStyle = 'rgba(0,0,0,.6)'; x.beginPath(); x.roundRect(0, 0, w, h, 10); x.fill()
  x.fillStyle = '#fff'; x.font = 'bold 26px sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(text, w / 2, h / 2 + 1)
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(cv), depthTest: false }))
  s.scale.set(w / h * 0.3, 0.3, 1); s.renderOrder = 10
  return s
}

/* ---------- stations ---------- */
const floorAt = (x: number, y: number) => y >= 0 && y < H && x >= 0 && x < W && (MAP[y][x] === '.' || MAP[y][x] === ',')
// the side a cook stands on: the station's front faces it
function front(x: number, y: number): [number, number] {
  for (const [dx, dy] of [[0, -1], [0, 1], [-1, 0], [1, 0]] as const) if (floorAt(x + dx, y + dy)) return [dx, dy]
  return [0, 1]
}

type Live = { burner?: THREE.MeshStandardMaterial; steam?: THREE.Group; water?: THREE.Group; plates?: THREE.Group }

function cabinet(g: THREE.Group, T: Tex, top: THREE.Material) {
  const h = TOP - 0.05
  add(g, B(0.94, h - 0.06, 0.88), mat(0xf1e6cc, 0.85), [0, (h - 0.06) / 2 + 0.06, -0.02])
  add(g, B(0.86, 0.08, 0.8), mat(0x6b4a2e), [0, 0.04, -0.04]) // toe kick
  for (const sx of [-0.215, 0.215]) { // two rounded door panels with knobs
    add(g, B(0.4, h - 0.22, 0.04), mat(0xe6d6b4, 0.85), [sx, h / 2 + 0.03, 0.43])
    add(g, Sp(0.028), mat(0xc58b3c, 0.4, 0.5), [sx * 0.25, h - 0.18, 0.46])
  }
  add(g, B(1, 0.09, 1), top, [0, TOP - 0.045, 0])
}

function station(ch: string, x: number, y: number, T: Tex, scene: THREE.Scene): Live {
  const g = new THREE.Group(); g.position.set(x + 0.5, 0, y + 0.5)
  const [fx, fy] = front(x, y); g.rotation.y = Math.atan2(fx, fy)
  scene.add(g)
  const live: Live = {}
  const stone = texMat(T.wood, 0.55, 0xf0d2a8)

  if (ch === '#') {
    add(g, Flat(1, 1.3, 1), texMat(T.plaster, 0.95), [0, 0.65, 0])
    add(g, Flat(1.01, 0.12, 1.01), texMat(T.darkWood, 0.7), [0, 0.06, 0]) // baseboard
    add(g, Flat(1.02, 0.05, 1.02), mat(0xd9cfbd), [0, 1.32, 0]) // cap
    if (y === 0 && x % 3 === 1) { // windows along the back wall
      add(g, B(0.7, 0.5, 0.02), new THREE.MeshStandardMaterial({ color: 0xbfe3ff, emissive: 0x9fd2ff, emissiveIntensity: 0.6 }), [0, 0.85, 0.5])
      add(g, B(0.78, 0.04, 0.06), mat(0xffffff), [0, 0.58, 0.51])
      add(g, B(0.03, 0.5, 0.03), mat(0xffffff), [0, 0.85, 0.515])
    }
  } else if (ch === 'C') {
    cabinet(g, T, stone)
  } else if (ch === 'B') {
    cabinet(g, T, stone)
    add(g, B(0.62, 0.035, 0.44), texMat(T.wood, 0.6, 0xe8c9a0), [0, TOP + 0.018, 0.02])
    add(g, B(0.04, 0.012, 0.22), STEEL(), [0.38, TOP + 0.01, 0.05]) // knife blade
    add(g, B(0.045, 0.03, 0.1), mat(0x222222), [0.38, TOP + 0.02, -0.11])
  } else if (ch === 'F') {
    add(g, B(0.96, TOP - 0.06, 0.92), mat(0xf4f3ee, 0.35, 0.1), [0, (TOP - 0.06) / 2, -0.02])
    add(g, B(0.66, 0.3, 0.02), mat(0x111214, 0.2, 0.3), [0, 0.42, 0.45]) // oven window
    add(g, B(0.6, 0.03, 0.04), STEEL(), [0, 0.64, 0.47]) // oven handle
    for (let i = 0; i < 4; i++) add(g, Sp(0.04), mat(0x2b2b2e, 0.4), [-0.3 + i * 0.2, TOP - 0.14, 0.45], [1, 1, 0.7])
    add(g, B(0.98, 0.07, 0.98), mat(0xe9e8e2, 0.3, 0.1), [0, TOP - 0.035, 0])
    live.burner = new THREE.MeshStandardMaterial({ color: 0x2a2a2a, emissive: 0xff5a10, emissiveIntensity: 0 })
    for (const [bx, bz] of [[-0.24, -0.22], [0.24, -0.22], [-0.24, 0.2], [0.24, 0.2]]) {
      add(g, To(0.11, 0.022), mat(0x2b2b2e, 0.5, 0.4), [bx, TOP + 0.01, bz], [1, 1, 1], [Math.PI / 2, 0, 0])
      add(g, Cy(0.08, 0.08, 0.01), live.burner, [bx, TOP + 0.005, bz])
    }
    // the pan every cooked item sits in, so the stove reads as a stove even when empty
    add(g, Cy(0.23, 0.2, 0.06, 24), mat(0x2b2b2e, 0.4, 0.5), [0, TOP + 0.04, 0.02])
    add(g, To(0.225, 0.014), STEEL(), [0, TOP + 0.07, 0.02], [1, 1, 1], [Math.PI / 2, 0, 0]) // bright rim so the pan stands out on the black top
    add(g, B(0.05, 0.03, 0.3), mat(0x1a1a1a), [0, TOP + 0.06, 0.38])
    live.steam = new THREE.Group(); g.add(live.steam)
    for (let i = 0; i < 5; i++) { const s = add(live.steam, Sp(0.06), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.45, depthWrite: false })); s.castShadow = false }
  } else if (ch === 'S') {
    add(g, B(0.96, TOP - 0.11, 0.9), texMat(T.wood, 0.7), [0, (TOP - 0.11) / 2, -0.02])
    for (const sx of [-0.06, 0.06]) add(g, B(0.03, 0.14, 0.03), STEEL(), [sx, TOP - 0.2, 0.44])
    // steel top with a basin cut into it
    add(g, B(1, 0.05, 0.18), STEEL(), [0, TOP - 0.025, -0.41])
    add(g, B(1, 0.05, 0.14), STEEL(), [0, TOP - 0.025, 0.43])
    add(g, B(0.16, 0.05, 0.68), STEEL(), [-0.42, TOP - 0.025, 0.01])
    add(g, B(0.16, 0.05, 0.68), STEEL(), [0.42, TOP - 0.025, 0.01])
    add(g, B(0.68, 0.2, 0.68), mat(0x8d9399, 0.3, 0.8), [0, TOP - 0.15, 0.01])
    add(g, Cy(0.025, 0.025, 0.32, 10), STEEL(), [0, TOP + 0.16, -0.38]) // faucet
    add(g, Cy(0.02, 0.02, 0.22, 10), STEEL(), [0, TOP + 0.31, -0.28], [1, 1, 1], [Math.PI / 2, 0, 0])
    for (const sx of [-0.13, 0.13]) add(g, Cy(0.035, 0.035, 0.04, 10), mat(sx < 0 ? 0xc0392b : 0x2471a3), [sx, TOP + 0.02, -0.4])
    live.water = new THREE.Group(); live.water.visible = false; g.add(live.water)
    add(live.water, B(0.64, 0.01, 0.64), new THREE.MeshStandardMaterial({ color: 0x9fd3f0, transparent: true, opacity: 0.6, roughness: 0.1 }), [0, TOP - 0.1, 0.01])
    for (let i = 0; i < 6; i++) add(live.water, Sp(0.035), mat(0xffffff, 0.2), [(rnd() - 0.5) * 0.5, TOP - 0.09, (rnd() - 0.5) * 0.5])
  } else if (ch === 'X') {
    add(g, Cy(0.3, 0.26, 0.74, 24), mat(0x5d6d5f, 0.6, 0.3), [0, 0.37, 0])
    add(g, Cy(0.32, 0.32, 0.05, 24), mat(0x46524a, 0.5, 0.3), [0, 0.77, 0])
    add(g, B(0.16, 0.03, 0.12), mat(0x222222), [0, 0.03, 0.32]) // pedal
  } else if ('EKRP'.includes(ch)) {
    cabinet(g, T, stone)
    if (ch === 'P') {
      live.plates = new THREE.Group(); g.add(live.plates)
      for (let i = 0; i < 8; i++) add(live.plates, Cy(0.22, 0.18, 0.035, 24), mat(0xfbfbf8, 0.3), [0, TOP + 0.02 + i * 0.04, 0])
    } else {
      const crate = texMat(T.crate, 0.85)
      add(g, B(0.84, 0.04, 0.74), crate, [0, TOP + 0.02, 0])
      add(g, B(0.84, 0.18, 0.04), crate, [0, TOP + 0.11, 0.35]); add(g, B(0.84, 0.18, 0.04), crate, [0, TOP + 0.11, -0.35])
      add(g, B(0.04, 0.18, 0.74), crate, [0.4, TOP + 0.11, 0]); add(g, B(0.04, 0.18, 0.74), crate, [-0.4, TOP + 0.11, 0])
      if (ch === 'E') {
        add(g, B(0.6, 0.06, 0.4), mat(0xd8d0c0, 0.95), [0, TOP + 0.08, 0])
        for (let i = 0; i < 6; i++) add(g, Sp(0.06), mat(i % 3 ? 0xf3e3c8 : 0xfaf4ea, 0.6), [-0.2 + (i % 3) * 0.2, TOP + 0.15, i < 3 ? -0.1 : 0.1], [1, 1.3, 1])
      } else if (ch === 'K') {
        add(g, B(0.66, 0.03, 0.5), mat(0xf4f4f4, 0.3), [0, TOP + 0.06, 0])
        const tray = new THREE.Group(); tray.position.y = TOP + 0.07; g.add(tray)
        for (let i = 0; i < 4; i++) drumstick(tray, -0.2 + i * 0.13, (i % 2) * 0.12 - 0.06, i % 2 ? 2.8 : 0.4)
      } else {
        add(g, Sp(0.3), mat(0xf2ede0, 0.95), [0, TOP + 0.16, 0], [1.2, 0.55, 0.9]) // rice sack
        add(g, B(0.3, 0.12, 0.01), mat(0x3d7a4a), [0, TOP + 0.18, 0.27])
        add(g, Sp(0.12), mat(0xffffff, 0.9), [0.18, TOP + 0.31, 0], [1, 0.6, 1])
      }
    }
  } else if (ch === 'T') {
    const wood = texMat(T.wood, 0.6)
    add(g, Cy(0.46, 0.46, 0.05, 28), wood, [0, TABLE_TOP - 0.025, 0])
    add(g, Cy(0.05, 0.07, TABLE_TOP - 0.05, 12), mat(0x3b2a1c), [0, (TABLE_TOP - 0.05) / 2, 0])
    add(g, Cy(0.25, 0.25, 0.03, 20), mat(0x3b2a1c), [0, 0.015, 0])
    add(g, Cy(0.04, 0.05, 0.12, 10), mat(0x6f9bd1, 0.3), [-0.2, TABLE_TOP + 0.06, -0.2]) // little vase
    add(g, Sp(0.05), mat(0xe86f6f), [-0.2, TABLE_TOP + 0.15, -0.2])
    // the customer's chair, on the table's east side
    const c = new THREE.Group(); c.position.set(x + 1.6, 0, y + 0.5); scene.add(c)
    const dw = texMat(T.darkWood, 0.7)
    add(c, B(0.42, 0.05, 0.42), dw, [0, 0.45, 0])
    for (const [lx, lz] of [[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]]) add(c, B(0.04, 0.45, 0.04), dw, [lx, 0.225, lz])
    add(c, B(0.05, 0.45, 0.42), dw, [0.2, 0.7, 0])
  }
  return live
}

/* ---------- food ---------- */
function food(it: Item): THREE.Group {
  const g = new THREE.Group()
  const burnt = it.s === 3
  if (it.k === 'plate') {
    add(g, Cy(0.24, 0.19, 0.035, 28), mat(it.dirty ? 0xc9bba0 : 0xffffff, 0.25), [0, 0.018, 0])
    add(g, To(0.215, 0.015), mat(it.dirty ? 0xb8a888 : 0xf2f2f2, 0.25), [0, 0.035, 0], [1, 1, 1], [Math.PI / 2, 0, 0])
    if (it.dirty) for (let i = 0; i < 3; i++) add(g, Sp(0.04), mat(0x7a5a30, 0.9), [(i - 1) * 0.08, 0.04, (i % 2) * 0.06 - 0.03], [1, 0.25, 1])
    it.c.forEach((x, i) => { const f = food(x); f.scale.setScalar(0.8); f.position.set(i ? 0.08 : -0.06, 0.035, 0); g.add(f) })
  } else if (it.k === 'rice') {
    add(g, Sp(0.15), foodMat('rice'), [0, 0.03, 0], [1, 0.6, 1])
  } else if (it.k === 'egg') {
    if (it.s < 2) add(g, Sp(0.07), foodMat('shell'), [0, 0.09, 0], [1, 1.3, 1])
    else if (burnt) {
      add(g, Sp(0.15), mat(0x241a12, 0.9), [0, 0.01, 0], [1, 0.12, 0.85])
    } else {
      // fried egg: a wobbly white made of overlapping blobs, crispy brown edge, glossy yolk
      for (const [bx, bz, r] of [[0, 0, 0.12], [0.06, 0.05, 0.08], [-0.07, 0.04, 0.08], [0.04, -0.07, 0.08], [-0.05, -0.06, 0.07]]) {
        add(g, Sp(r), mat(0xc9894a, 0.8), [bx, 0.006, bz], [1.08, 0.08, 1.08])
        add(g, Sp(r), mat(0xfffdf6, 0.45), [bx, 0.012, bz], [1, 0.1, 1])
      }
      add(g, Sp(0.05), mat(0xffa80a, 0.2), [0.01, 0.025, 0], [1, 0.6, 1])
    }
  } else {
    if (it.s === 0) { drumstick(g, 0, 0, 0.3); drumstick(g, 0.02, 0.07, -2.6) }
    else if (it.s === 1) { // bite-size raw pieces, pink with a pale fatty side
      for (let i = 0; i < 6; i++) {
        const px = ((i % 3) - 1) * 0.075, pz = (i < 3 ? -0.04 : 0.04), r = 0.035 + (i % 2) * 0.008
        add(g, Sp(r), foodMat('raw'), [px, r * 0.8, pz], [1.3, 0.8, 1], [0, i * 1.1, 0])
        add(g, Sp(r * 0.6), mat(0xfbe6d8, 0.7), [px + 0.015, r * 0.9, pz], [1, 0.6, 1])
      }
    } else if (it.s === 2) { // กะเพรา: seared minced chicken, basil leaves, red chilli
      for (let i = 0; i < 9; i++) add(g, Sp(0.03 + (i % 3) * 0.006), foodMat('seared'), [Math.cos(i * 2.4) * 0.07 * (i % 4) / 3, 0.025 + (i % 2) * 0.015, Math.sin(i * 2.4) * 0.07 * (i % 4) / 3], [1.2, 0.8, 1])
      for (let i = 0; i < 4; i++) add(g, Sp(0.035), mat(0x2e7d32, 0.5), [Math.cos(i * 1.6) * 0.08, 0.055, Math.sin(i * 1.6) * 0.06], [1, 0.15, 0.5], [0, i * 1.6, 0])
      for (let i = 0; i < 3; i++) add(g, Cy(0.012, 0.012, 0.02, 8), mat(0xd32f2f, 0.4), [-0.05 + i * 0.05, 0.06, 0.03 - i * 0.02], [1, 1, 1], [Math.PI / 2, 0, i])
    } else {
      for (let i = 0; i < 6; i++) add(g, Sp(0.035), mat(0x1e1712, 0.95), [((i % 3) - 1) * 0.07, 0.03, i < 3 ? -0.04 : 0.04], [1.2, 0.8, 1])
    }
  }
  return g
}

// raw chicken drumstick: meaty bulb with skin, then a bone with a knuckle at the end
function drumstick(g: THREE.Object3D, x: number, z: number, rot: number) {
  const d = new THREE.Group(); d.position.set(x, 0.055, z); d.rotation.y = rot; g.add(d)
  add(d, Sp(0.07), foodMat('raw'), [0, 0, 0], [1.45, 0.85, 1])
  add(d, Cy(0.02, 0.028, 0.12, 10), mat(0xf6efe2, 0.5), [0.14, 0, 0], [1, 1, 1], [0, 0, Math.PI / 2])
  add(d, Sp(0.03), mat(0xf6efe2, 0.5), [0.205, 0, 0.012]); add(d, Sp(0.03), mat(0xf6efe2, 0.5), [0.205, 0, -0.012])
}

// food surface textures, painted once on first use (food is only built in the browser)
const foodMats = new Map<string, THREE.MeshStandardMaterial>()
function foodMat(kind: 'rice' | 'shell' | 'raw' | 'seared') {
  let m = foodMats.get(kind)
  if (m) return m
  const t = paint(64, (x, s) => {
    if (kind === 'rice') {
      x.fillStyle = '#f4f1e8'; x.fillRect(0, 0, s, s)
      for (let i = 0; i < 160; i++) { x.fillStyle = rnd() < 0.5 ? '#ffffff' : '#e6e1d2'; x.beginPath(); x.ellipse(rnd() * s, rnd() * s, 3, 1.4, rnd() * 3, 0, 7); x.fill() }
    } else if (kind === 'shell') {
      x.fillStyle = '#e9c9a0'; x.fillRect(0, 0, s, s); speckle(x, s, 200, 0.25)
    } else if (kind === 'raw') { // pink meat with pale skin patches
      x.fillStyle = '#f0a19a'; x.fillRect(0, 0, s, s)
      for (let i = 0; i < 18; i++) { x.fillStyle = `rgba(250,${215 + rnd() * 30},${200 + rnd() * 30},.55)`; x.beginPath(); x.arc(rnd() * s, rnd() * s, 3 + rnd() * 7, 0, 7); x.fill() }
      speckle(x, s, 120, 0.1)
    } else { // golden-brown with darker sear spots
      x.fillStyle = '#9a5f2c'; x.fillRect(0, 0, s, s)
      for (let i = 0; i < 25; i++) { x.fillStyle = `rgba(${60 + rnd() * 40},30,10,.5)`; x.beginPath(); x.arc(rnd() * s, rnd() * s, 2 + rnd() * 5, 0, 7); x.fill() }
    }
  })
  foodMats.set(kind, (m = new THREE.MeshStandardMaterial({ map: t, roughness: kind === 'raw' ? 0.45 : 0.7 })))
  return m
}
// a slot shows one item and only rebuilds when it changes (geometry and materials are shared)
class Slot {
  g = new THREE.Group(); sig = ''
  set(it: Item | null) {
    const s = it ? JSON.stringify(it) : ''
    if (s === this.sig) return
    this.sig = s; this.g.clear()
    if (it) this.g.add(food(it))
  }
}

class Bar {
  g = new THREE.Group(); fill: THREE.Mesh; w: number
  constructor(w = 0.8) {
    this.w = w
    const back = new THREE.Mesh(geo('plane', () => new THREE.PlaneGeometry(1, 1)), new THREE.MeshBasicMaterial({ color: 0x000000, depthTest: false }))
    this.fill = new THREE.Mesh(back.geometry, new THREE.MeshBasicMaterial({ color: 0x6fd08c, depthTest: false }))
    back.scale.set(w + 0.06, 0.16, 1); this.fill.scale.set(w, 0.1, 1); this.fill.position.z = 0.001
    back.renderOrder = this.fill.renderOrder = 11
    this.g.add(back, this.fill); this.g.visible = false
  }
  set(v: number | null, color = 0x6fd08c) {
    this.g.visible = v !== null
    if (v === null) return
    const k = Math.max(0.001, Math.min(1, v))
    this.fill.scale.x = this.w * k; this.fill.position.x = -(this.w * (1 - k)) / 2
    ;(this.fill.material as THREE.MeshBasicMaterial).color.setHex(color)
  }
}

/* ---------- people: vinyl-figure style (tall rounded head, no neck, stubby legs, tube arms), posed by code ---------- */
type Look = { color: number; chef?: boolean }
// a cylinder with rounded top and bottom edges (radius r, height h, corner rr), spun from its side profile
function roundCyl(r: number, h: number, rr: number, rTop = r) {
  return geo(`rc${r},${h},${rr},${rTop}`, () => {
    const pts: THREE.Vector2[] = [new THREE.Vector2(0, 0)]
    for (let i = 0; i <= 8; i++) { const t = (i / 8) * Math.PI / 2; pts.push(new THREE.Vector2(r - rr + Math.sin(t) * rr, rr - Math.cos(t) * rr)) }
    for (let i = 0; i <= 8; i++) { const t = (i / 8) * Math.PI / 2; pts.push(new THREE.Vector2(rTop - rr + Math.cos(t) * rr, h - rr + Math.sin(t) * rr)) }
    pts.push(new THREE.Vector2(0, h))
    return new THREE.LatheGeometry(pts, 40)
  })
}
class Person {
  g = new THREE.Group(); body = new THREE.Group()
  legL = new THREE.Group(); legR = new THREE.Group(); armL = new THREE.Group(); armR = new THREE.Group()
  phase = rnd() * 6
  constructor(look: Look) {
    const m = mat(look.color, 0.6)
    const white = mat(0xfafafa, 0.7)
    this.g.add(this.body)
    for (const [leg, sx] of [[this.legL, -0.085], [this.legR, 0.085]] as const) {
      // joints sit inside the torso and a ball caps each one, so limbs stay attached however they swing
      leg.position.set(sx, 0.26, 0); this.body.add(leg)
      add(leg, roundCyl(0.078, 0.28, 0.05), m, [0, -0.26, 0])
      add(leg, Sp(0.076), m)
    }
    add(this.body, roundCyl(0.17, 0.32, 0.07, 0.19), look.chef ? white : m, [0, 0.18, 0]) // torso, a little wider at the shoulders
    if (look.chef) for (let i = 0; i < 2; i++) add(this.body, Sp(0.022), mat(0x1a1a1a, 0.3), [0.05, 0.27 + i * 0.1, 0.17]) // jacket buttons
    add(this.body, roundCyl(0.18, 0.34, 0.11, 0.17), m, [0, 0.49, 0]) // big rounded head, no neck
    if (look.chef) { // tall chef hat
      add(this.body, roundCyl(0.12, 0.16, 0.03, 0.13), white, [0, 0.81, 0])
      add(this.body, Sp(0.15), white, [0, 0.99, 0], [1, 0.6, 1])
    }
    for (const [arm, sx] of [[this.armL, -0.175], [this.armR, 0.175]] as const) {
      arm.position.set(sx, 0.43, 0); this.body.add(arm)
      add(arm, Sp(0.062), look.chef ? white : m) // shoulder
      add(arm, roundCyl(0.056, 0.25, 0.045), look.chef ? white : m, [0, -0.24, 0]) // sleeve
      add(arm, Sp(0.064), m, [0, -0.27, 0]) // hand
    }
  }
  turn(fx: number, fy: number, dt: number) {
    const a = Math.atan2(fx, fy)
    const d = ((a - this.g.rotation.y + Math.PI) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) - Math.PI // shortest way round
    this.g.rotation.y += d * Math.min(1, dt / 0.1)
  }
  pose(dt: number, time: number, s: { moving: boolean; carry: boolean; work: boolean; sit?: boolean; eat?: boolean }) {
    this.phase += dt * (s.moving ? 11 : 0)
    const sw = s.moving ? Math.sin(this.phase) : 0
    this.body.position.y = s.sit ? 0.27 : Math.abs(sw) * 0.035
    this.body.rotation.z = sw * 0.06
    const leg = s.sit ? -1.4 : sw * 0.7
    this.legL.rotation.x = leg; this.legR.rotation.x = s.sit ? leg : -leg
    if (s.carry) { // both hands forward under the held item, chopping or scrubbing when working
      const c = s.work ? Math.sin(time * 26) * 0.35 : 0
      this.armL.rotation.set(-1.35 + c, 0, -0.25); this.armR.rotation.set(-1.35 - c, 0, 0.25)
    } else if (s.eat) {
      const c = Math.sin(time * 6)
      this.armL.rotation.set(-1 + Math.max(0, c) * 0.6, 0, -0.1); this.armR.rotation.set(-1 + Math.max(0, -c) * 0.6, 0, 0.1)
    } else {
      this.armL.rotation.set(-sw * 0.6, 0, -0.1); this.armR.rotation.set(sw * 0.6, 0, 0.1)
    }
  }
}
class PlayerView extends Person {
  hold = new Slot(); ring: THREE.Mesh
  constructor(color: number, scene: THREE.Scene, outline: THREE.Texture) {
    super({ color, chef: true })
    this.hold.g.position.set(0, 0.42, 0.4); this.g.add(this.hold.g)
    this.ring = new THREE.Mesh(geo('plane', () => new THREE.PlaneGeometry(1, 1)), new THREE.MeshBasicMaterial({ color, map: outline, transparent: true, depthWrite: false }))
    this.ring.rotation.x = -Math.PI / 2; this.ring.renderOrder = 5
    scene.add(this.g, this.ring)
  }
}
const CUSTOMER = 0xf5a33b // every customer the same warm orange, so cooks (own colours + hat) stand out
class CustomerView extends Person {
  bar = new Bar(0.7); order: THREE.Sprite
  constructor(dish: keyof typeof DISH_NAME, scene: THREE.Scene) {
    super({ color: CUSTOMER })
    this.order = textSprite(DISH_NAME[dish], 160, 48); this.order.position.set(0, 1.55, 0)
    this.g.add(this.order); scene.add(this.g, this.bar.g) // the bar sits outside the turning body so it can face the camera
  }
}

/* ---------- scene ---------- */
export function createScene(el: HTMLElement, g: Game) {
  const renderer = new THREE.WebGLRenderer({ antialias: true })
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05
  el.appendChild(renderer.domElement)
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x24262a)
  scene.add(new THREE.HemisphereLight(0xfff4e0, 0x6b5a48, 1.6))
  const sun = new THREE.DirectionalLight(0xfff1dc, 2.2)
  sun.position.set(W / 2 - 4, 16, H / 2 + 7); sun.target.position.set(W / 2, 0, H / 2)
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0005
  Object.assign(sun.shadow.camera, { left: -12, right: 12, top: 10, bottom: -10, near: 1, far: 40 })
  scene.add(sun, sun.target)
  const cam = new THREE.PerspectiveCamera(38, 16 / 9, 0.1, 100)
  const T = textures()

  // floor: tiles in the kitchen, planks in the dining room
  const tileM = texMat(T.tile, 0.6), plankM = texMat(T.plank, 0.75)
  const labels: THREE.Sprite[] = []
  const slots: (Slot | null)[] = [], bars: (Bar | null)[] = [], lives: (Live | null)[] = []
  MAP.forEach((row, y) => [...row].forEach((ch, x) => {
    const i = y * W + x
    const f = new THREE.Mesh(Flat(1, 0.1, 1), ch === ',' || ch === 'T' ? plankM : tileM); f.position.set(x + 0.5, -0.05, y + 0.5); f.receiveShadow = true; scene.add(f)
    slots[i] = bars[i] = lives[i] = null
    if (ch === '.' || ch === ',') return
    lives[i] = station(ch, x, y, T, scene)
    if (ch === '#') return
    const t = textSprite(LABEL[ch], 132, 40); t.position.set(x + 0.5, topOf(ch) + 0.45, y + 0.5); scene.add(t); labels.push(t)
    if ('CBFST'.includes(ch)) {
      const s = new Slot(); s.g.position.set(x + 0.5, slotY(ch), y + 0.5); scene.add(s.g); slots[i] = s
      const b = new Bar(); b.g.position.set(x + 0.5, topOf(ch) + 0.75, y + 0.5); scene.add(b.g); bars[i] = b
    }
  }))
  // a few plants in the dining room corners
  for (const [px, py] of [[16.5, 1.5], [16.5, 7.4], [10.4, 1.4]]) {
    const p = new THREE.Group(); p.position.set(px, 0, py); scene.add(p)
    add(p, Cy(0.16, 0.12, 0.3, 16), mat(0xb5653a, 0.8), [0, 0.15, 0])
    for (let i = 0; i < 5; i++) add(p, Sp(0.14), mat(0x3f8a4a, 0.8), [Math.cos(i * 1.3) * 0.1, 0.4 + (i % 3) * 0.12, Math.sin(i * 1.3) * 0.1], [1, 1.3, 1])
  }

  const players = new Map<string, PlayerView>(), custs = new Map<number, CustomerView>()

  const fit = () => {
    const w = el.clientWidth || 800, h = el.clientHeight || 450, a = w / h
    renderer.setSize(w, h); cam.aspect = a; cam.updateProjectionMatrix()
    const k = Math.max(1, 1.78 / a) // narrow windows: step back so the whole map still fits
    cam.position.set(W / 2, 13.5 * k, H / 2 + 8.5 * k); cam.lookAt(W / 2, 0, H / 2 - 0.3)
  }
  const ro = new ResizeObserver(fit); ro.observe(el); fit()

  let time = 0
  function render(dt: number) {
    time += dt
    labels.forEach(l => (l.visible = g.phase === 'lobby')) // names help on the first look, then get out of the way
    g.cells.forEach((c, i) => {
      slots[i]?.set(c.item)
      const live = lives[i]
      if (live?.burner) {
        const on = !!c.item && c.item.s < 3
        live.burner.emissiveIntensity = on ? 1.4 + Math.sin(time * 9) * 0.3 : 0
        live.steam!.visible = !!c.item
        live.steam!.children.forEach((s, k) => {
          const t = (time * 0.6 + k / 5) % 1
          s.position.set(Math.sin(k * 2.1 + time) * 0.08, TOP + 0.12 + t * 0.6, Math.cos(k * 1.7) * 0.08)
          s.scale.setScalar(0.6 + t)
          const m = (s as THREE.Mesh).material as THREE.MeshStandardMaterial
          m.opacity = (1 - t) * 0.5; m.color.setHex(c.item?.s === 3 ? 0x333333 : 0xffffff)
        })
      }
      if (live?.water) {
        const washing = c.t > 0 && !!c.item
        live.water.visible = washing
        if (washing) live.water.children.forEach((s, k) => { if (k) s.position.y = TOP - 0.09 + Math.abs(Math.sin(time * 5 + k)) * 0.05 })
      }
      if (live?.plates) live.plates.children.forEach((p, k) => (p.visible = k < g.plates))
      const b = bars[i]; if (!b) return
      const p = progress(c)
      b.set(p ? p.v : null, p?.burn ? 0xe5533d : 0x6fd08c)
      if (p) b.g.quaternion.copy(cam.quaternion)
    })

    for (const id of [...players.keys()]) if (!g.players.has(id)) { const v = players.get(id)!; scene.remove(v.g, v.ring); players.delete(id) }
    g.players.forEach(p => {
      let v = players.get(p.id)
      if (!v) { v = new PlayerView(parseInt(p.color.slice(1), 16), scene, T.outline); players.set(p.id, v) }
      v.g.position.set(p.x, 0, p.y)
      v.turn(p.fx, p.fy, dt)
      v.hold.set(p.hold)
      v.pose(dt, time, { moving: p.moving, carry: !!p.hold || p.working, work: p.working })
      // highlight the cell a button press would act on
      v.ring.visible = p.target >= 0
      if (p.target >= 0) {
        const tx = p.target % W, ty = Math.floor(p.target / W)
        v.ring.position.set(tx + 0.5, topOf(g.cells[p.target].ch) + 0.03, ty + 0.5)
        const s = 1 + Math.sin(time * 6) * 0.03; v.ring.scale.set(s, s, 1)
      }
    })

    const live = new Set(g.customers.map(k => k.id))
    for (const [id, v] of custs) if (!live.has(id)) { scene.remove(v.g, v.bar.g); custs.delete(id) }
    for (const k of g.customers) {
      let v = custs.get(k.id)
      if (!v) { v = new CustomerView(k.dish, scene); custs.set(k.id, v) }
      const seated = k.st === 'wait' || k.st === 'eat'
      v.g.position.set(seated ? k.sx + 0.1 : k.x, 0, k.y)
      v.turn(k.st === 'leave' ? 1 : -1, 0, dt)
      v.pose(dt, time, { moving: k.st === 'walk' || k.st === 'leave', carry: false, work: false, sit: seated, eat: k.st === 'eat' })
      v.order.visible = k.st === 'wait'
      v.bar.set(k.st === 'wait' ? k.patience / k.max : null, k.patience / k.max < 0.3 ? 0xe5533d : 0x6fd08c)
      v.bar.g.position.set(k.x, 1.58, k.y); v.bar.g.quaternion.copy(cam.quaternion)
    }
    renderer.render(scene, cam)
  }
  return { render, dispose: () => { ro.disconnect(); renderer.dispose(); renderer.domElement.remove() } }
}
