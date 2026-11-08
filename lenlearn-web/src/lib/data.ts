const cache = new Map<string, Promise<any[]>>()

export function pack<T = any>(name: string): Promise<T[]> {
  if (!cache.has(name)) {
    cache.set(
      name,
      fetch('/data/' + name + '.json').then(r => {
        if (!r.ok) throw new Error('load ' + name)
        return r.json()
      }),
    )
  }
  return cache.get(name) as Promise<T[]>
}

const jcache = new Map<string, Promise<any>>()
export function packObj<T = any>(name: string): Promise<T> {
  if (!jcache.has(name)) jcache.set(name, fetch('/data/' + name + '.json').then(r => r.json()))
  return jcache.get(name) as Promise<T>
}
