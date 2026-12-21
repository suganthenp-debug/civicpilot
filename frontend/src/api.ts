const BASE = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '')
export type Answers = Record<string, string | number | boolean>
export interface Q { field: string; label: string; type: 'number' | 'bool' }
export interface Service { id:string; name:string; category:string; description:string; required_documents:string[]; optional_documents:string[]; steps:string[]; fees:string; processing_time:string; source_name:string; source_url:string; apply_link:string; common_mistakes:string[]; schemes:string[]; rules:{text:string}[]; questions:Q[] }
export interface Elig { result:string; reasons:{rule:string;status:string}[] }
export interface Case { id:number; service_id:string; title:string; status:string; checklist:Record<string,'have'|'need'>; steps_done:number[]; service_name:string; progress:number; pending_steps:string[] }
export interface Doc { id:number; name:string; size:number; created:string }
export interface Reminder { case_id:number; title:string; text:string; due:string }
export interface Reply { reply:string; mode:string; trace:{node:string;detail:string}[]; service?:Service; matches?:string[]; eligibility?:Elig; questions?:Q[]; answers?:Answers; checklist?:string[]; next_steps?:string[]; source?:{name:string;url:string;note:string} }
export async function api<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  const form = body instanceof FormData
  const r = await fetch(BASE + '/api' + path, { method, body: form ? body : body ? JSON.stringify(body) : undefined, headers: body && !form ? { 'Content-Type': 'application/json' } : {} })
    .catch(() => { throw new Error('Cannot reach the server. Is the backend running?') })
  const data = await r.json().catch(() => null)
  if (!r.ok) throw new Error(typeof data?.detail === 'string' ? data.detail : `Request failed (${r.status})`)
  return data as T
}
