'use client'
// Secret info (roles, hands) goes through a broadcast channel everyone in the room can read.
// Each phone makes an ECDH key pair and sends its public key when it joins; the host derives
// one AES-GCM key per phone and encrypts that phone's private view with it.
// crypto.subtle only exists on https or localhost; on plain http over LAN we fall back to plaintext.

export type Box = { iv: string; ct: string } | { plain: unknown }

export const cryptoOk = () => typeof crypto !== 'undefined' && !!crypto.subtle && (typeof isSecureContext === 'undefined' || isSecureContext)

const b64 = (u: Uint8Array) => btoa(String.fromCharCode(...u))
const unb64 = (s: string) => Uint8Array.from(atob(s), c => c.charCodeAt(0))

export async function genKeys(): Promise<CryptoKeyPair | null> {
  if (!cryptoOk()) return null
  return crypto.subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, true, ['deriveKey'])
}

export async function exportPub(k: CryptoKeyPair | null): Promise<JsonWebKey | null> {
  return k ? crypto.subtle.exportKey('jwk', k.publicKey) : null
}

export async function exportPair(k: CryptoKeyPair | null) {
  if (!k) return null
  return { pub: await crypto.subtle.exportKey('jwk', k.publicKey), priv: await crypto.subtle.exportKey('jwk', k.privateKey) }
}

export async function importPair(j: { pub: JsonWebKey; priv: JsonWebKey } | null): Promise<CryptoKeyPair | null> {
  if (!j || !cryptoOk()) return null
  try {
    return {
      publicKey: await crypto.subtle.importKey('jwk', j.pub, { name: 'ECDH', namedCurve: 'P-256' }, true, []),
      privateKey: await crypto.subtle.importKey('jwk', j.priv, { name: 'ECDH', namedCurve: 'P-256' }, true, ['deriveKey']),
    }
  } catch { return null }
}

export async function derive(mine: CryptoKeyPair | null, theirs: JsonWebKey | null | undefined): Promise<CryptoKey | null> {
  if (!mine || !theirs || !cryptoOk()) return null
  try {
    const pub = await crypto.subtle.importKey('jwk', theirs, { name: 'ECDH', namedCurve: 'P-256' }, false, [])
    return await crypto.subtle.deriveKey({ name: 'ECDH', public: pub }, mine.privateKey, { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt'])
  } catch { return null }
}

export async function seal(key: CryptoKey | null, data: unknown): Promise<Box> {
  if (!key) return { plain: data }
  const iv = crypto.getRandomValues(new Uint8Array(12))
  const ct = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, key, new TextEncoder().encode(JSON.stringify(data))))
  return { iv: b64(iv), ct: b64(ct) }
}

export async function open(key: CryptoKey | null, box: Box | undefined): Promise<unknown> {
  if (!box) return undefined
  if ('plain' in box) return box.plain
  if (!key) throw new Error('no key')
  const pt = await crypto.subtle.decrypt({ name: 'AES-GCM', iv: unb64(box.iv) }, key, unb64(box.ct))
  return JSON.parse(new TextDecoder().decode(pt))
}
