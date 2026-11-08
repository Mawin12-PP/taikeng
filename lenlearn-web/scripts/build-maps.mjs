// Builds compact SVG map data: Thailand provinces (with Thai names) and a world basemap.
import fs from 'node:fs'
import { feature } from 'topojson-client'

const get = async u => (await fetch(u)).json()

function simplify(pts, tol) {
  if (pts.length < 4) return pts
  const keep = new Array(pts.length).fill(false)
  keep[0] = keep[pts.length - 1] = true
  const stack = [[0, pts.length - 1]]
  while (stack.length) {
    const [a, b] = stack.pop()
    let max = 0, idx = -1
    const [ax, ay] = pts[a], [bx, by] = pts[b]
    const dx = bx - ax, dy = by - ay, len = Math.hypot(dx, dy) || 1e-9
    for (let i = a + 1; i < b; i++) {
      const d = Math.abs(dy * pts[i][0] - dx * pts[i][1] + bx * ay - by * ax) / len
      if (d > max) { max = d; idx = i }
    }
    if (max > tol && idx > 0) { keep[idx] = true; stack.push([a, idx], [idx, b]) }
  }
  return pts.filter((_, i) => keep[i])
}

function ringsOf(geom) {
  if (geom.type === 'Polygon') return geom.coordinates
  if (geom.type === 'MultiPolygon') return geom.coordinates.flat()
  return []
}
// rings that wrap the antimeridian (Fiji, far-east Russia) would draw a line across the whole map
const ringsWorld = geom => ringsOf(geom).filter(r => { const xs = r.map(p => p[0]); const lat = r.reduce((a, p) => a + p[1], 0) / r.length; return Math.max(...xs) - Math.min(...xs) < 180 || lat < -60 })
const toPath = (rings, proj, tol) => rings.map(r => {
  let far = 0, fd = 0
  for (let i = 1; i < r.length; i++) { const dd = Math.hypot(r[i][0] - r[0][0], r[i][1] - r[0][1]); if (dd > fd) { fd = dd; far = i } }
  const s = far < 2 ? r : [...simplify(r.slice(0, far + 1), tol), ...simplify(r.slice(far), tol).slice(1)]
  if (s.length < 3) return ''
  return 'M' + s.map(p => { const [x, y] = proj(p); return x.toFixed(1) + ' ' + y.toFixed(1) }).join('L') + 'Z'
}).join('')

// Thailand
const th = await get('https://raw.githubusercontent.com/chingchai/OpenGISData-Thailand/master/provinces.geojson')
const K = Math.cos((13 * Math.PI) / 180)
const thProj = ([lon, lat]) => [(lon - 97.2) * 100 * K, (20.6 - lat) * 100]
const provs = th.features.map(f => {
  const rings = ringsOf(f.geometry)
  let sx = 0, sy = 0, n = 0
  for (const r of rings) for (const p of r) { const [x, y] = thProj(p); sx += x; sy += y; n++ }
  return { id: f.properties.pro_th, d: toPath(rings, thProj, 0.012), cx: +(sx / n).toFixed(1), cy: +(sy / n).toFixed(1) }
})
fs.writeFileSync('public/data/th-map.json', JSON.stringify({ w: Math.round((105.7 - 97.2) * 100 * K), h: Math.round((20.6 - 5.5) * 100), provinces: provs }))

// World
const topo = await get('https://cdn.jsdelivr.net/npm/world-atlas@2/countries-110m.json')
const world = feature(topo, topo.objects.countries)
const wProj = ([lon, lat]) => [(lon + 180) * 10, (90 - lat) * 10]
const d = world.features.map(f => toPath(ringsWorld(f.geometry), wProj, 0.08)).join('')
fs.writeFileSync('public/data/world-map.json', JSON.stringify({ w: 3600, h: 1800, d }))

const pj = JSON.parse(fs.readFileSync('public/data/provinces.json', 'utf8'))
const names = new Set(provs.map(p => p.id))
console.log('th provinces in map', provs.length, 'missing from map:', pj.filter(p => !names.has(p.th)).map(p => p.th))
console.log('sizes', fs.statSync('public/data/th-map.json').size, fs.statSync('public/data/world-map.json').size)

// World countries with ISO3 codes, matched to our country data by English name (the atlas has numeric ids only)
const ours = JSON.parse(fs.readFileSync('public/data/countries.json', 'utf8'))
const nrm = s => s.toLowerCase().replace(/&/g, 'and').replace(/[^a-z0-9]/g, '')
const ALIAS = {
  'united states of america': 'United States', 'dem. rep. congo': 'DR Congo', 'turkey': 'Türkiye', 'congo': 'Congo',
  'central african rep.': 'Central African Republic', 'dominican rep.': 'Dominican Republic', 'eq. guinea': 'Equatorial Guinea',
  'bosnia and herz.': 'Bosnia and Herzegovina', 'czechia': 'Czech Republic', 's. sudan': 'South Sudan', 'w. sahara': 'Western Sahara',
  'côte d\'ivoire': 'Ivory Coast', 'myanmar': 'Myanmar', 'n. cyprus': 'Cyprus', 'macedonia': 'North Macedonia', 'eswatini': 'Eswatini',
  'timor-leste': 'Timor-Leste', 'lao pdr': 'Laos', 'russia': 'Russia', 'south korea': 'South Korea', 'north korea': 'North Korea',
}
const byName = new Map(ours.map(c => [nrm(c.en), c]))
const countries = []
const unmatched = []
for (const f of world.features) {
  const nm = f.properties.name
  const c = byName.get(nrm(ALIAS[nm.toLowerCase()] ?? nm)) ?? ours.find(x => nrm(x.en).startsWith(nrm(nm)) || nrm(nm).startsWith(nrm(x.en)))
  if (!c) { unmatched.push(nm); continue }
  const rings = ringsWorld(f.geometry)
  // centroid of the largest ring
  let best = rings[0], bs = -1
  for (const r of rings) { const xs = r.map(p => p[0]), ys = r.map(p => p[1]); const s = (Math.max(...xs) - Math.min(...xs)) * (Math.max(...ys) - Math.min(...ys)); if (s > bs) { bs = s; best = r } }
  const [cx, cy] = wProj([best.reduce((a, p) => a + p[0], 0) / best.length, best.reduce((a, p) => a + p[1], 0) / best.length])
  countries.push({ id: c.id, d: toPath(rings, wProj, 0.08), cx: +cx.toFixed(1), cy: +cy.toFixed(1) })
}
fs.writeFileSync('public/data/world-countries.json', JSON.stringify({ w: 3600, h: 1800, countries }))
console.log('world countries matched', countries.length, 'unmatched', unmatched.join(', '))
