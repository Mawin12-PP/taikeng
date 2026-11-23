'use server'

import crypto from 'node:crypto'
import { revalidatePath } from 'next/cache'
import { setReview } from '@/lib/server/feedback-store'

function same(a: string, b: string) {
  const x = Buffer.from(a), y = Buffer.from(b)
  return x.length === y.length && crypto.timingSafeEqual(x, y)
}

/** form fields: key (admin key), id, state = done | failed | pending */
export async function reviewFeedback(form: FormData) {
  const admin = (process.env.TK_ADMIN_KEY || process.env.LL_ADMIN_KEY)
  const key = String(form.get('key') ?? '')
  const id = String(form.get('id') ?? '')
  const state = String(form.get('state') ?? '')
  if (!admin || !same(key, admin) || !/^[\w-]{1,64}$/.test(id)) return
  if (state !== 'done' && state !== 'failed' && state !== 'pending') return
  await setReview(id, state === 'pending' ? null : state)
  revalidatePath('/admin/feedback')
}
