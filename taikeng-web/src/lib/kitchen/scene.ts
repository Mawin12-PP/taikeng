'use client'
// Three.js view of the kitchen sim. It only reads the Game state, never changes it.
// Everything is built from boxes/spheres in code: no model files to download or license.
import * as THREE from 'three'
import { MAP, W, H, progress, DISH_NAME, type Game, type Item } from './sim'

const SOLID_COLOR: Record<string, number> = { '#': 0x7a7f76, C: 0xc9a977, B: 0xb8865a, F: 0x4a4f55, S: 0x7fb4c8, X: 0x3b3f3a, T: 0xd9c2a0, E: 0xf2e6a0, K: 0xe8a0a0, R: 0xf5f5f0, P: 0xe0e0e0 }
const LABEL: Record<string, string> = { C: 'เคาน์เตอร์', E: 'ไข่', K: 'ไก่', R: 'ข้าว', P: 'จาน', B: 'เขียง', F: 'เตา', S: 'อ่างล้าง', X: 'ถังขยะ', T: 'โต๊ะ' }
const TOP = 0.9 // counter height
const SKIN = 0xf0c9a0

const mats = new Map<number, THREE.MeshLambertMaterial>()
const mat = (c: number) => { let m = mats.get(c); if (!m) mats.set(c, (m = new THREE.MeshLambertMaterial({ color: c }))); return m }
const box = (w: number, h: number, d: number) => new THREE.BoxGeometry(w, h, d)
const G = {
  tile: box(1, 0.1, 1), plate: new THREE.CylinderGeometry(0.24, 0.2, 0.04, 20), disc: new THREE.CylinderGeometry(0.15, 0.15, 0.02, 16),
  ball: new THREE.SphereGeometry(1, 14, 10), cube: box(0.12, 0.08, 0.1), meat: box(0.24, 0.12, 0.16),
  body: new THREE.CapsuleGeometry(0.2, 0.28, 4, 10), bar: new THREE.PlaneGeometry(1, 1), ring: new THREE.PlaneGeometry(0.94, 0.94),
}
const mesh = (g: THREE.BufferGeometry, c: number, s: [number, number, number] = [1, 1, 1], p: [number, number, number] = [0, 0, 0]) => {
  const m = new THREE.Mesh(g, mat(c)); m.scale.set(...s); m.position.set(...p); return m
}

function textSprite(text: string, w = 128, h = 48, bg = 'rgba(0,0,0,.6)') {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h
  const x = cv.getContext('2d')!
  x.fillStyle = bg; x.beginPath(); x.roundRect(0, 0, w, h, 10); x.fill()
  x.fillStyle = '#fff'; x.font = 'bold 26px sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(text, w / 2, h / 2 + 1)
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(cv), depthTest: false }))
  s.scale.set(w / h * 0.32, 0.32, 1); s.renderOrder = 10
  return s
}

/* ---------- food ---------- */
function food(it: Item): THREE.Group {
  const g = new THREE.Group()
  const burnt = it.s === 3
  if (it.k === 'plate') {
    g.add(mesh(G.plate, it.dirty ? 0xb9a98c : 0xffffff))
    if (it.dirty) g.add(mesh(G.disc, 0x8a6f4a, [0.5, 1, 0.5], [0.06, 0.03, 0.02]))
    it.c.forEach((x, i) => { const f = food(x); f.scale.setScalar(0.75); f.position.set(i ? 0.08 : -0.07, 0.03, 0); g.add(f) })
  } else if (it.k === 'rice') {
    g.add(mesh(G.ball, 0xfafaf5, [0.16, 0.1, 0.16], [0, 0.04, 0]))
  } else if (it.k === 'egg') {
    if (it.s < 2) g.add(mesh(G.ball, 0xf6f0e0, [0.1, 0.13, 0.1], [0, 0.1, 0]))
    else { g.add(mesh(G.disc, burnt ? 0x222222 : 0xffffff)); if (!burnt) g.add(mesh(G.ball, 0xffc21a, [0.06, 0.04, 0.06], [0, 0.03, 0])) }
  } else {
    const c = burnt ? 0x222222 : it.s === 2 ? 0x8a5a2a : 0xf0a0a8
    if (it.s === 0) g.add(mesh(G.meat, c, [1, 1, 1], [0, 0.06, 0]))
    else for (let i = 0; i < 3; i++) g.add(mesh(G.cube, c, [1, 1, 1], [(i - 1) * 0.1, 0.05, (i % 2) * 0.06 - 0.03]))
  }
  return g
}
// a slot shows one item and only rebuilds when it changes (geometry and materials are shared, nothing to dispose)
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
  g = new THREE.Group(); fill = new THREE.Mesh(G.bar, new THREE.MeshBasicMaterial({ color: 0x6fd08c, depthTest: false }))
  constructor(w = 0.8) {
    const back = new THREE.Mesh(G.bar, new THREE.MeshBasicMaterial({ color: 0x000000, depthTest: false }))
    back.scale.set(w + 0.06, 0.16, 1); this.fill.scale.set(w, 0.1, 1); this.fill.position.z = 0.001
    back.renderOrder = this.fill.renderOrder = 11
    this.g.add(back, this.fill); this.g.visible = false
    this.fill.userData.w = w
  }
  set(v: number | null, color = 0x6fd08c) {
    this.g.visible = v !== null
    if (v === null) return
    const w = this.fill.userData.w as number, k = Math.max(0.001, Math.min(1, v))
    this.fill.scale.x = w * k; this.fill.position.x = -(w * (1 - k)) / 2
    ;(this.fill.material as THREE.MeshBasicMaterial).color.setHex(color)
  }
}

/* ---------- people ---------- */
class Person {
  g = new THREE.Group(); body: THREE.Mesh; head: THREE.Mesh; hl: THREE.Mesh; hr: THREE.Mesh; phase = Math.random() * 6
  constructor(color: number) {
    this.body = mesh(G.body, color, [1, 1, 1], [0, 0.45, 0])
    this.head = mesh(G.ball, SKIN, [0.16, 0.16, 0.16], [0, 0.92, 0])
    this.hl = mesh(G.ball, SKIN, [0.075, 0.075, 0.075], [-0.27, 0.5, 0.05])
    this.hr = mesh(G.ball, SKIN, [0.075, 0.075, 0.075], [0.27, 0.5, 0.05])
    this.g.add(this.body, this.head, this.hl, this.hr)
  }
  turn(fx: number, fy: number, dt: number) {
    const a = Math.atan2(fx, fy)
    const d = ((a - this.g.rotation.y + Math.PI) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) - Math.PI // shortest way round
    this.g.rotation.y += d * Math.min(1, dt / 0.1)
  }
}
class PlayerView extends Person {
  hold = new Slot(); ring: THREE.Mesh
  constructor(color: number, scene: THREE.Scene) {
    super(color)
    this.hold.g.position.set(0, 0.55, 0.45); this.g.add(this.hold.g)
    this.ring = new THREE.Mesh(G.ring, new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.4, depthWrite: false }))
    this.ring.rotation.x = -Math.PI / 2
    scene.add(this.g, this.ring)
  }
}
class CustomerView extends Person {
  bar = new Bar(0.7); order: THREE.Sprite
  constructor(dish: keyof typeof DISH_NAME, color: number, scene: THREE.Scene) {
    super(color)
    this.order = textSprite(DISH_NAME[dish], 160, 48); this.order.position.set(0, 1.55, 0)
    this.g.add(this.order); scene.add(this.g, this.bar.g) // the bar sits outside the turning body so it can face the camera
  }
}

export function createScene(el: HTMLElement, g: Game) {
  const renderer = new THREE.WebGLRenderer({ antialias: true })
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
  el.appendChild(renderer.domElement)
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x2a2c28)
  scene.add(new THREE.AmbientLight(0xffffff, 1.1))
  const sun = new THREE.DirectionalLight(0xffffff, 1.4); sun.position.set(6, 14, 8); scene.add(sun)
  const cam = new THREE.PerspectiveCamera(40, 16 / 9, 0.1, 100)

  // static world
  const slots: (Slot | null)[] = [], bars: (Bar | null)[] = []
  MAP.forEach((row, y) => [...row].forEach((ch, x) => {
    const i = y * W + x, solid = ch !== '.' && ch !== ','
    const floor = mesh(G.tile, ch === ',' ? 0xd8c8a8 : 0xe9e4d6, [1, 1, 1], [x + 0.5, -0.05, y + 0.5])
    scene.add(floor)
    slots[i] = bars[i] = null
    if (!solid) return
    const h = ch === '#' ? 1.4 : TOP
    scene.add(mesh(box(1, h, 1), SOLID_COLOR[ch], [0.98, 1, 0.98], [x + 0.5, h / 2, y + 0.5]))
    if (ch === '#') return
    const t = textSprite(LABEL[ch], 112, 40); t.position.set(x + 0.5, h + 0.28, y + 0.5); scene.add(t)
    if ('CBFST'.includes(ch)) {
      const s = new Slot(); s.g.position.set(x + 0.5, h, y + 0.5); scene.add(s.g); slots[i] = s
      const b = new Bar(); b.g.position.set(x + 0.5, h + 0.75, y + 0.5); scene.add(b.g); bars[i] = b
    }
  }))
  const players = new Map<string, PlayerView>(), custs = new Map<number, CustomerView>()
  const PASTEL = [0xf4b6c2, 0xb5d6f0, 0xc5e3b0, 0xf5dd9b, 0xd7c0ee]

  const fit = () => {
    const w = el.clientWidth || 800, h = el.clientHeight || 450, a = w / h
    renderer.setSize(w, h); cam.aspect = a; cam.updateProjectionMatrix()
    const k = Math.max(1, 1.78 / a) // narrow windows: step back so the whole map still fits
    cam.position.set(W / 2, 14 * k, H / 2 + 8.5 * k); cam.lookAt(W / 2, 0, H / 2 - 0.2)
  }
  const ro = new ResizeObserver(fit); ro.observe(el); fit()

  let time = 0
  function render(dt: number) {
    time += dt
    g.cells.forEach((c, i) => {
      slots[i]?.set(c.item)
      const b = bars[i]; if (!b) return
      const p = progress(c)
      b.set(p ? p.v : null, p?.burn ? 0xe5533d : 0x6fd08c)
      if (p) b.g.quaternion.copy(cam.quaternion)
    })

    for (const id of [...players.keys()]) if (!g.players.has(id)) { const v = players.get(id)!; scene.remove(v.g, v.ring); players.delete(id) }
    g.players.forEach(p => {
      let v = players.get(p.id)
      if (!v) { v = new PlayerView(parseInt(p.color.slice(1), 16), scene); players.set(p.id, v) }
      v.g.position.set(p.x, 0, p.y)
      v.turn(p.fx, p.fy, dt)
      v.hold.set(p.hold)
      // walk cycle by code: bob, waddle, swinging hands; hands lift when carrying, chop when working
      v.phase += dt * (p.moving ? 12 : 0)
      const s = Math.sin(v.phase)
      v.body.position.y = 0.45 + (p.moving ? Math.abs(s) * 0.05 : 0)
      v.body.rotation.z = p.moving ? s * 0.1 : 0
      v.head.position.y = v.body.position.y + 0.47
      const carry = !!p.hold, chop = p.working ? Math.sin(time * 28) * 0.1 : 0
      v.hl.position.set(-0.27 + (carry ? 0.1 : 0), 0.5 + chop, carry ? 0.3 : 0.05 + (p.moving ? s * 0.15 : 0))
      v.hr.position.set(0.27 - (carry ? 0.1 : 0), 0.5 - chop, carry ? 0.3 : 0.05 - (p.moving ? s * 0.15 : 0))
      // highlight the cell a button press would act on
      v.ring.visible = p.target >= 0
      if (p.target >= 0) v.ring.position.set((p.target % W) + 0.5, TOP + 0.02, Math.floor(p.target / W) + 0.5)
    })

    const live = new Set(g.customers.map(k => k.id))
    for (const [id, v] of custs) if (!live.has(id)) { scene.remove(v.g, v.bar.g); custs.delete(id) }
    for (const k of g.customers) {
      let v = custs.get(k.id)
      if (!v) { v = new CustomerView(k.dish, PASTEL[k.id % PASTEL.length], scene); custs.set(k.id, v) }
      v.g.position.set(k.x, 0, k.y)
      v.turn(k.st === 'leave' ? 1 : -1, 0, dt)
      v.phase += dt * (k.st === 'walk' || k.st === 'leave' ? 10 : 0)
      v.body.position.y = 0.45 + (k.st === 'eat' ? Math.abs(Math.sin(time * 8)) * 0.04 : Math.abs(Math.sin(v.phase)) * 0.04)
      v.head.position.y = v.body.position.y + 0.47
      v.order.visible = k.st === 'wait'
      v.bar.set(k.st === 'wait' ? k.patience / k.max : null, k.patience / k.max < 0.3 ? 0xe5533d : 0x6fd08c)
      v.bar.g.position.set(k.x, 1.25, k.y); v.bar.g.quaternion.copy(cam.quaternion)
    }
    renderer.render(scene, cam)
  }
  return { render, dispose: () => { ro.disconnect(); renderer.dispose(); renderer.domElement.remove() } }
}
