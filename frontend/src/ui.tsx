import { useCallback, useEffect, useState } from 'react'
import { api, Answers, Elig, Q } from './api'
export const toast = (m: string) => window.dispatchEvent(new CustomEvent('toast', { detail: m }))
export const fail = (e: unknown) => toast(e instanceof Error ? e.message : 'Something went wrong')
export const go = (h: string) => { location.hash = h }
export function useLoad<T>(path: string) {
  const [data, set] = useState<T>(); const [error, setError] = useState('')
  const reload = useCallback(() => api<T>(path).then(d => { set(d); setError('') }).catch(e => { setError(e.message); fail(e) }), [path])
  useEffect(() => { set(undefined); reload() }, [reload])
  return { data, error, reload }
}
export const Wait = ({ error }: { error?: string }) => <p className="p-6 text-slate-500" role="status">{error || 'Loading…'}</p>
export const Empty = ({ children }: { children: React.ReactNode }) => <div className="card text-slate-500 text-sm">{children}</div>
export const Bar = ({ v }: { v: number }) => <div className="h-2 bg-slate-200 rounded"><div className="h-2 bg-blue-700 rounded" style={{ width: v + '%' }} /></div>
export const List = ({ items, ordered }: { items: string[]; ordered?: boolean }) => {
  const T = ordered ? 'ol' : 'ul'
  return <T className={`${ordered ? 'list-decimal' : 'list-disc'} pl-5 text-sm space-y-1`}>{items.map(i => <li key={i}>{i}</li>)}</T>
}
export const Source = ({ name, url }: { name: string; url: string }) => <div className="card border-l-4 border-l-blue-800 text-sm">
  <h2>Source verification</h2><p>{name}</p><a className="text-blue-700 underline break-all" href={url} target="_blank" rel="noreferrer">{url}</a>
  <p className="text-slate-500 mt-1">Curated data. Verify fees, dates and rules on the official site. CivicPilot guides only and never submits applications.</p></div>
const tone: Record<string, string> = { passed: 'text-green-700', failed: 'text-red-700', warning: 'text-amber-700', unanswered: 'text-slate-500' }
export function Eligibility({ id, questions, initial = {}, result }: { id: string; questions: Q[]; initial?: Answers; result?: Elig }) {
  const [a, setA] = useState<Answers>(initial); const [r, setR] = useState(result); const [busy, setBusy] = useState(false)
  const run = () => { setBusy(true); api<Elig>('/eligibility/check', 'POST', { service_id: id, answers: a }).then(setR).catch(fail).finally(() => setBusy(false)) }
  return <div className="card space-y-3"><h2>Eligibility check</h2>
    {questions.map(q => <label key={q.field} className="flex flex-wrap items-center justify-between gap-2 text-sm"><span>{q.label}</span>
      {q.type === 'bool' ? <select className="field" value={String(a[q.field] ?? '')} onChange={e => setA({ ...a, [q.field]: e.target.value === '' ? '' : e.target.value === 'true' })}><option value="">Select</option><option value="true">Yes</option><option value="false">No</option></select>
        : <input className="field w-32" type="number" min="0" value={String(a[q.field] ?? '')} onChange={e => setA({ ...a, [q.field]: e.target.value === '' ? '' : Number(e.target.value) })} />}</label>)}
    <button className="btn" disabled={busy} onClick={run}>{busy ? 'Checking…' : 'Check eligibility'}</button>
    {r && <div data-testid="result"><p className={`font-bold ${r.result === 'Not Eligible' ? 'text-red-700' : 'text-green-700'}`}>{r.result}</p>
      <ul className="text-sm">{r.reasons.map(x => <li key={x.rule} className={tone[x.status]}>{x.status}: {x.rule}</li>)}</ul></div>}</div>
}
export const newCase = (service_id: string) => api<{ id: number }>('/cases', 'POST', { service_id }).then(c => { toast('Case saved'); go('/case/' + c.id) }).catch(fail)
