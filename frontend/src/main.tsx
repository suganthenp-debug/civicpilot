import { StrictMode, useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Ask, CasePage, Cases, Dashboard, Reminders, ServicePage, Vault } from './pages'
import './index.css'
function App() {
  const [hash, setHash] = useState(location.hash), [msg, setMsg] = useState('')
  useEffect(() => {
    const h = () => { setHash(location.hash); window.scrollTo(0, 0) }
    let t = 0
    const m = (e: Event) => { setMsg((e as CustomEvent<string>).detail); clearTimeout(t); t = window.setTimeout(() => setMsg(''), 3500) }
    addEventListener('hashchange', h); addEventListener('toast', m)
    return () => { removeEventListener('hashchange', h); removeEventListener('toast', m) }
  }, [])
  const [, page = '', id = ''] = hash.split('/')
  const view = page === 'ask' ? <Ask /> : page === 'service' ? <ServicePage key={id} id={id} /> : page === 'case' ? <CasePage key={id} id={id} /> : page === 'cases' ? <Cases /> : page === 'vault' ? <Vault /> : page === 'reminders' ? <Reminders /> : <Dashboard />
  return <><header className="bg-white border-b-4 border-blue-900"><nav className="max-w-5xl mx-auto flex flex-wrap items-center gap-x-4 gap-y-1 p-3 text-sm"><a href="#/" className="font-bold text-lg text-blue-900 mr-auto">CivicPilot</a>
    {[['', 'Dashboard'], ['ask', 'Ask'], ['cases', 'My cases'], ['vault', 'Vault'], ['reminders', 'Reminders']].map(([p, l]) => <a key={l} href={'#/' + p} className={page === p ? 'text-blue-900 font-semibold underline' : 'text-slate-600'}>{l}</a>)}</nav></header>
    <main className="max-w-5xl mx-auto p-4">{view}</main>
    {msg && <div role="alert" className="fixed bottom-4 inset-x-4 sm:left-auto bg-slate-900 text-white text-sm rounded-md px-4 py-3">{msg}</div>}</>
}
createRoot(document.getElementById('root')!).render(<StrictMode><App /></StrictMode>)
