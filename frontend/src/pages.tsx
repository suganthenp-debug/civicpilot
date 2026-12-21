import { useState, useRef } from 'react'
import { api, Case, Doc, Reminder, Reply, Service } from './api'
import { Bar, Eligibility, Empty, List, Source, Wait, fail, go, newCase, useLoad, toast } from './ui'

const CaseRow = ({ c }: { c: Case }) => <a href={'#/case/' + c.id} className="card block hover:border-blue-700">
  <div className="flex justify-between gap-2 text-sm"><b>{c.title}</b><span className="text-blue-800">{c.status}</span></div><p className="text-xs text-slate-500 mb-2">{c.service_name}: {c.progress}% documents</p><Bar v={c.progress} /></a>
const RemList = ({ items }: { items: Reminder[] }) => items.length ? <div className="space-y-2">{items.map(r => <a key={r.case_id + r.text} href={'#/case/' + r.case_id} className="card block text-sm">
  <span className={`float-right text-xs font-semibold ml-2 ${r.due === 'Overdue' ? 'text-red-700' : 'text-amber-700'}`}>{r.due}</span><b>{r.title}</b><p>{r.text}</p></a>)}</div> : <Empty>No pending reminders.</Empty>

export function Dashboard() {
  const s = useLoad<Service[]>('/services'), c = useLoad<Case[]>('/cases'), r = useLoad<Reminder[]>('/reminders')
  const [q, setQ] = useState(''), [cat, setCat] = useState('All')
  if (!s.data || !c.data || !r.data) return <Wait error={s.error || c.error || r.error} />
  const shown = s.data.filter(x => (cat === 'All' || x.category === cat) && (x.name + x.description).toLowerCase().includes(q.toLowerCase()))
  const demo = () => api<Case>('/cases', 'POST', { service_id: 'scholarship', title: 'Demo: college scholarship' }).then(x => api('/cases/' + x.id + '/checklist', 'PATCH', { items: { 'Aadhaar card': 'have', 'Previous year mark sheet': 'have' } }).then(() => go('/case/' + x.id))).catch(fail)
  return <div className="space-y-6">
    <div className="rounded-lg bg-blue-900 text-white p-6"><p className="text-2xl font-bold">Know what to do before you apply</p><p className="text-blue-100 mt-1 mb-3">Eligibility, documents and steps for public services in Tamil Nadu.</p>
      <a href="#/ask" className="inline-block bg-white text-blue-900 rounded-md px-4 py-2 text-sm font-semibold">Ask CivicPilot</a></div>
    <div className="grid grid-cols-3 gap-3">{[['Services', s.data.length], ['My cases', c.data.length], ['Reminders', r.data.length]].map(([l, n]) => <div key={l} className="card"><p className="text-2xl font-bold text-blue-900">{n}</p><p className="text-xs">{l}</p></div>)}</div>
    <div className="flex flex-wrap gap-2"><input className="field flex-1" placeholder="Search services" value={q} onChange={e => setQ(e.target.value)} />
      <select className="field" value={cat} onChange={e => setCat(e.target.value)}>{['All', ...new Set(s.data.map(x => x.category))].map(x => <option key={x}>{x}</option>)}</select></div>
    <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">{shown.map(x => <a key={x.id} href={'#/service/' + x.id} className="card hover:border-blue-700"><h2>{x.name}</h2><p className="text-sm text-slate-600">{x.description}</p><p className="text-xs text-blue-800 mt-2">{x.category}</p></a>)}</div>
    {!shown.length && <Empty>No service matches your search.</Empty>}
    <div className="grid md:grid-cols-2 gap-4"><section><h2>Recent cases</h2><div className="space-y-2">{c.data.slice(0, 3).map(x => <CaseRow key={x.id} c={x} />)}{!c.data.length && <Empty>No cases yet.</Empty>}</div><button className="btn2 mt-2" onClick={demo}>Load Demo Case</button></section>
      <section><h2>Pending reminders</h2><RemList items={r.data.slice(0, 4)} /></section></div></div>
}

export function ServicePage({ id }: { id: string }) {
  const { data: s, error } = useLoad<Service>('/services/' + id)
  if (!s) return <Wait error={error} />
  return <div className="space-y-4"><h1>{s.name}</h1><p>{s.description} <span className="text-blue-800 text-sm">({s.category})</span></p>
    <div className="flex gap-2"><button className="btn" onClick={() => newCase(s.id)}>Create case</button><a className="btn2" href={s.apply_link} target="_blank" rel="noreferrer">Open official apply site</a></div>
    <div className="grid md:grid-cols-2 gap-4">
      <div className="card"><h2>Eligibility rules</h2><List items={s.rules.map(r => r.text)} /></div><Eligibility id={s.id} questions={s.questions} />
      <div className="card"><h2>Required documents</h2><List items={s.required_documents} /><h2 className="mt-3">Optional</h2><List items={s.optional_documents} /></div>
      <div className="card"><h2>Procedure</h2><List items={s.steps} ordered /></div>
      <div className="card text-sm"><h2>Fees and time</h2><p>{s.fees}</p><p>{s.processing_time}</p><h2 className="mt-3">Common mistakes</h2><List items={s.common_mistakes} /></div>
      <Source name={s.source_name} url={s.source_url} /></div></div>
}

export function Ask() {
  const [text, setText] = useState(''), [reply, setReply] = useState<Reply>(), [shown, setShown] = useState(0), [busy, setBusy] = useState(false), [asked, setAsked] = useState('')
  const last = useRef<string>()
  const send = async (m: string) => {
    if (!m.trim() || busy) return
    setBusy(true); setReply(undefined); setShown(0); setAsked(m); setText('')
    try {
      const r = await api<Reply>('/agent/chat', 'POST', { message: m, service_id: last.current })
      setReply(r); last.current = r.service?.id
      for (let i = 1; i <= r.trace.length; i++) { await new Promise(f => setTimeout(f, 250)); setShown(i) }
    } catch (e) { fail(e) } finally { setBusy(false) }
  }
  const done = reply && shown === reply.trace.length, s = reply?.service
  return <div className="space-y-4"><h1>Ask CivicPilot</h1>
    <form className="flex gap-2" onSubmit={e => { e.preventDefault(); send(text) }}><input className="field flex-1 min-w-0" value={text} maxLength={1000} onChange={e => setText(e.target.value)} placeholder="Tell me what you want to apply for" /><button className="btn" disabled={busy || !text.trim()}>Ask</button></form>
    {!asked && <div className="flex flex-wrap gap-2">{['I want to apply for a student scholarship. What documents do I need?', 'How do I get a learner\'s licence?', 'I need an income certificate'].map(x => <button key={x} className="btn2" onClick={() => send(x)}>{x}</button>)}</div>}
    {asked && <p className="ml-auto w-fit max-w-full bg-blue-800 text-white rounded-lg px-4 py-2 text-sm">{asked}</p>}
    {busy && !reply && <Wait />}
    {reply && <div className="card"><h2>Agent workflow</h2><ol className="text-sm">{reply.trace.map((t, i) => <li key={t.node} className={i < shown ? 'text-blue-900' : 'text-slate-300'}>{i < shown ? '✓' : '○'} <b>{t.node}</b>{i < shown && ': ' + t.detail}</li>)}</ol></div>}
    {done && <><div className="card"><p>{reply.reply}</p><p className="text-xs text-slate-400 mt-1">Mode: {reply.mode}</p></div>
      {s && <><div className="card"><h2>Detected service: {s.name}</h2><p className="text-sm mb-1">Matched schemes</p><List items={reply.matches!} />
        <div className="flex gap-2 mt-3"><button className="btn" onClick={() => newCase(s.id)}>Save as case</button><button className="btn2" onClick={() => go('/service/' + s.id)}>Full details</button></div></div>
        <Eligibility key={asked} id={s.id} questions={reply.questions!} initial={reply.answers} result={reply.eligibility} />
        <div className="grid md:grid-cols-2 gap-4"><div className="card"><h2>Document checklist</h2><List items={reply.checklist!} /></div><div className="card"><h2>Next steps</h2><List items={reply.next_steps!} ordered /></div></div>
        <Source name={reply.source!.name} url={reply.source!.url} /></>}</>}
  </div>
}

export function Cases() {
  const { data, error } = useLoad<Case[]>('/cases')
  if (!data) return <Wait error={error} />
  return <div className="space-y-3"><h1>My cases</h1>{data.map(c => <CaseRow key={c.id} c={c} />)}{!data.length && <Empty>No cases yet. <a className="underline" href="#/">Pick a service</a> to start one.</Empty>}</div>
}

const STATUS = ['Not Started', 'In Progress', 'Documents Ready', 'Applied', 'Completed']
export function CasePage({ id }: { id: string }) {
  const c = useLoad<Case>('/cases/' + id)
  const d = c.data
  const s = useLoad<Service[]>('/services').data?.find(x => x.id === d?.service_id)
  const [sure, setSure] = useState(false)
  if (!d || !s) return <Wait error={c.error} />
  const save = (path: string, body: unknown) => api('/cases/' + id + path, 'PATCH', body).then(() => { c.reload(); toast('Saved') }).catch(fail)
  const at = STATUS.indexOf(d.status)
  const resume = () => document.getElementById(d.progress < 100 ? 'docs' : 'steps')?.scrollIntoView({ behavior: 'smooth' })
  return <div className="space-y-4"><h1>{d.title}</h1>
    <div className="flex flex-wrap gap-2 items-center"><select aria-label="Status" className="field" value={d.status} onChange={e => save('', { status: e.target.value })}>{STATUS.map(x => <option key={x}>{x}</option>)}</select>
      <button className="btn" onClick={resume}>Resume case</button>
      <button className="btn2" onClick={() => sure ? api('/cases/' + id, 'DELETE').then(() => { toast('Case deleted'); go('/cases') }).catch(fail) : setSure(true)}>{sure ? 'Confirm delete' : 'Delete case'}</button></div>
    <ol className="grid grid-cols-5 gap-1 text-[11px]">{STATUS.map((x, i) => <li key={x} className={`border-t-4 pt-1 ${i <= at ? 'border-blue-800 text-blue-900 font-semibold' : 'border-slate-200 text-slate-400'}`}>{x}</li>)}</ol>
    <div id="docs" className="card"><h2>Documents: {d.progress}% ready</h2><Bar v={d.progress} />{Object.entries(d.checklist).map(([n, v]) => <label key={n} className="flex gap-2 py-1.5 text-sm"><input type="checkbox" checked={v === 'have'} onChange={e => save('/checklist', { items: { [n]: e.target.checked ? 'have' : 'need' } })} /><span className="flex-1">{n}</span><span className={v === 'have' ? 'text-green-700' : 'text-amber-700'}>{v === 'have' ? 'I have it' : 'I need it'}</span></label>)}</div>
    <div id="steps" className="card"><h2>Steps: {d.pending_steps.length} pending</h2>{s.steps.map((n, i) => <label key={n} className="flex gap-2 py-1.5 text-sm"><input type="checkbox" checked={d.steps_done.includes(i)} onChange={e => save('', { steps_done: e.target.checked ? [...d.steps_done, i] : d.steps_done.filter(x => x !== i) })} />{n}</label>)}</div>
    <Source name={s.source_name} url={s.source_url} /></div>
}

export function Vault() {
  const d = useLoad<Doc[]>('/documents'); const [busy, setBusy] = useState(false)
  const upload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const input = e.target, f = input.files?.[0]; if (!f) return
    input.value = ''
    if (!/\.(pdf|jpe?g|png)$/i.test(f.name)) return toast('Only PDF, JPG or PNG files are allowed')
    if (f.size > 10 * 1024 * 1024) return toast('File is larger than 10MB')
    const body = new FormData(); body.append('file', f); setBusy(true)
    api('/documents', 'POST', body).then(() => { toast('Uploaded'); d.reload() }).catch(fail).finally(() => setBusy(false))
  }
  return <div className="space-y-3"><h1>Document vault</h1><div className="card"><label className="text-sm">Upload PDF, JPG or PNG (max 10MB). Files stay on this computer.<input className="block mt-2 max-w-full" type="file" accept=".pdf,.jpg,.jpeg,.png" disabled={busy} onChange={upload} /></label>{busy && <Wait />}</div>
    {!d.data ? <Wait error={d.error} /> : d.data.length ? d.data.map(x => <div key={x.id} className="card flex items-center justify-between gap-2 text-sm"><span className="break-all">{x.name} ({Math.ceil(x.size / 1024)} KB)</span><button className="btn2" onClick={() => api('/documents/' + x.id, 'DELETE').then(() => { toast('Deleted'); d.reload() }).catch(fail)}>Delete</button></div>) : <Empty>No documents uploaded yet.</Empty>}</div>
}

export function Reminders() {
  const { data, error } = useLoad<Reminder[]>('/reminders')
  return <div><h1>Reminders</h1>{data ? <RemList items={data} /> : <Wait error={error} />}</div>
}
