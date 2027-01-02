import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { BarChart3, Users, TrendingUp, ShieldCheck, ArrowUpRight, Sparkles, Database, Activity } from 'lucide-react'
import axios from 'axios'

interface Brief { id:number; name:string; brand:string; goal:string; budget:number; created_at:string }
interface Plan { id:number; brief_id:number; total_budget:number; allocated_budget:number; status:string; created_at:string }
interface Stats { creators:number; posts:number; topics:number; unseen_creators:number; categories:string[]; platforms:string[] }

export function Dashboard() {
  const [stats,setStats] = useState<Stats | null>(null)
  const [briefs,setBriefs] = useState<Brief[]>([])
  const [plans,setPlans] = useState<Plan[]>([])
  const [evalRes,setEvalRes] = useState<any>(null)
  const [loading,setLoading] = useState(true)
  const [apiError,setApiError] = useState('')

  useEffect(() => { void fetchData() }, [])
  const fetchData = async () => {
    try {
      const [s,b,p] = await Promise.all([axios.get('/api/stats'),axios.get('/api/briefs'),axios.get('/api/plans')])
      setStats(s.data); setBriefs(b.data); setPlans(p.data)
      try { const e = await axios.get('/api/evaluation'); setEvalRes(e.data) } catch { setEvalRes(null) }
    } catch (err:any) {
      setApiError(err.response?.data?.detail || 'Could not reach the backend. Start the FastAPI server and refresh this page.')
    } finally { setLoading(false) }
  }

  const fmt = (n:number) => (n || 0).toLocaleString('en-IN')
  if (loading) return <div className="flex items-center justify-center h-64"><div className="animate-spin rounded-full h-12 w-12 border-4 border-indigo-600 border-t-transparent" /></div>

  return (
    <div className="space-y-8">
      <section className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-[#172445] via-[#28366a] to-[#5148a4] p-7 md:p-9 text-white">
        <div className="relative z-10 max-w-2xl">
          <div className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-1.5 text-xs font-semibold text-indigo-100"><Sparkles size={14}/> MULTI-AGENT CAMPAIGN INTELLIGENCE</div>
          <h1 className="mt-5 text-3xl md:text-4xl font-extrabold leading-tight">Make every creator<br/>budget decision count.</h1>
          <p className="mt-3 max-w-xl text-sm md:text-base leading-6 text-indigo-100">Build a campaign brief, evaluate creators' opportunities, and generate a data-informed spending plan with three specialised agents.</p>
          <Link to="/brief" className="mt-6 inline-flex items-center gap-2 rounded-xl bg-white px-5 py-3 text-sm font-bold text-indigo-800 shadow-lg hover:bg-indigo-50">Create a campaign <ArrowUpRight size={17}/></Link>
        </div>
        <div className="pointer-events-none absolute -right-12 -bottom-24 h-80 w-80 rounded-full border border-white/10"/><div className="pointer-events-none absolute right-16 -bottom-36 h-80 w-80 rounded-full border border-white/10"/>
      </section>

      {apiError && <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800"><b>Backend connection issue:</b> {apiError}</div>}

      <section>
        <div className="mb-4 flex items-end justify-between"><div><h2 className="text-xl font-bold text-slate-900">Your data at a glance</h2><p className="mt-1 text-sm text-slate-500">Live counts returned by the project API</p></div><span className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-700"><span className="h-2 w-2 rounded-full bg-emerald-500"/>{stats ? 'API connected' : 'Waiting for API'}</span></div>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {[
            {label:'Creators in database',value:fmt(stats?.creators || 0),icon:Users,shade:'bg-indigo-50 text-indigo-600'},
            {label:'Posts analysed',value:fmt(stats?.posts || 0),icon:BarChart3,shade:'bg-sky-50 text-sky-600'},
            {label:'Tracked topic records',value:fmt(stats?.topics || 0),icon:TrendingUp,shade:'bg-violet-50 text-violet-600'},
            {label:'Unseen creators',value:fmt(stats?.unseen_creators || 0),icon:Database,shade:'bg-amber-50 text-amber-600'},
          ].map((item) => { const Icon=item.icon; return <div key={item.label} className="card"><div className="flex items-center justify-between"><div><p className="text-sm font-medium text-slate-500">{item.label}</p><p className="mt-2 text-3xl font-extrabold text-slate-900">{item.value}</p></div><span className={`rounded-xl p-3 ${item.shade}`}><Icon size={22}/></span></div></div> })}
        </div>
        {stats && <p className="mt-3 text-xs text-slate-400">Platforms: {stats.platforms?.join(', ') || 'Not specified'} · Categories: {stats.categories?.length || 0}</p>}
      </section>

      <section className="grid grid-cols-1 gap-5 xl:grid-cols-2">
        <div className="card">
          <div className="mb-4 flex items-center justify-between"><div><h2 className="text-lg font-bold text-slate-900">Campaign briefs</h2><p className="text-xs text-slate-500 mt-1">Your saved campaign requirements</p></div><Link to="/brief" className="btn-primary text-sm">New brief</Link></div>
          {briefs.length===0 ? <div className="rounded-xl border border-dashed border-slate-200 py-9 text-center"><p className="text-sm text-slate-500">No campaign briefs yet.</p><Link to="/brief" className="mt-2 inline-block text-sm font-semibold text-indigo-600">Create your first brief →</Link></div> : <div className="space-y-2">{briefs.slice(0,5).map(b=><Link key={b.id} to={`/brief?brief_id=${b.id}`} className="flex items-center justify-between gap-3 rounded-xl border border-slate-100 p-3 transition hover:border-indigo-200 hover:bg-indigo-50/40"><div className="min-w-0"><p className="truncate text-sm font-bold text-slate-800">{b.name}</p><p className="mt-1 text-xs text-slate-500">{b.brand} · {b.goal}</p></div><div className="shrink-0 text-right"><p className="text-sm font-bold text-slate-800">₹{fmt(b.budget)}</p><p className="text-[11px] text-slate-400">{new Date(b.created_at).toLocaleDateString()}</p></div></Link>)}</div>}
        </div>
        <div className="card">
          <div className="mb-4"><h2 className="text-lg font-bold text-slate-900">Recent spending plans</h2><p className="mt-1 text-xs text-slate-500">Generated recommendations and their status</p></div>
          {plans.length===0 ? <div className="rounded-xl border border-dashed border-slate-200 py-9 text-center"><p className="text-sm text-slate-500">No spending plans generated yet.</p><p className="mt-1 text-xs text-slate-400">Create a brief to get started.</p></div> : <div className="space-y-2">{plans.slice(0,5).map(p=><Link key={p.id} to={`/plan/${p.id}`} className="flex items-center justify-between gap-3 rounded-xl border border-slate-100 p-3 transition hover:border-indigo-200 hover:bg-indigo-50/40"><div><p className="text-sm font-bold text-slate-800">Plan #{p.id}</p><p className="mt-1 text-xs text-slate-500">Brief #{p.brief_id} · {p.status}</p></div><div className="text-right"><p className="text-sm font-bold text-slate-800">₹{fmt(p.allocated_budget)} <span className="font-normal text-slate-400">/ ₹{fmt(p.total_budget)}</span></p><p className="text-[11px] text-slate-400">{new Date(p.created_at).toLocaleDateString()}</p></div></Link>)}</div>}
        </div>
      </section>

      <section>
        <div className="mb-4"><h2 className="text-xl font-bold text-slate-900">Three agents. One smarter plan.</h2><p className="mt-1 text-sm text-slate-500">Each specialist contributes a different signal to campaign planning.</p></div>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <div className="card"><span className="mb-4 inline-flex rounded-xl bg-violet-50 p-3 text-violet-600"><TrendingUp size={22}/></span><h3 className="font-bold text-slate-900">Trend Scout</h3><p className="mt-2 text-sm leading-6 text-slate-500">Studies topic activity and estimates which subjects may be gaining momentum.</p></div>
          <div className="card"><span className="mb-4 inline-flex rounded-xl bg-sky-50 p-3 text-sky-600"><Users size={22}/></span><h3 className="font-bold text-slate-900">Influencer Intel</h3><p className="mt-2 text-sm leading-6 text-slate-500">Estimates creator post performance and provides a prediction range.</p></div>
          <div className="card"><span className="mb-4 inline-flex rounded-xl bg-rose-50 p-3 text-rose-600"><ShieldCheck size={22}/></span><h3 className="font-bold text-slate-900">Campaign Auditor</h3><p className="mt-2 text-sm leading-6 text-slate-500">Flags unusual creator patterns so campaign decisions can account for potential risk.</p></div>
        </div>
      </section>

      {evalRes && <section className="card"><div className="mb-4 flex items-center gap-2"><Activity size={18} className="text-indigo-600"/><div><h2 className="font-bold text-slate-900">Model evaluation snapshot</h2><p className="text-xs text-slate-500">Historical YouNiverse evaluation · not a live campaign forecast</p></div></div><div className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-4 text-sm">
        <div className="rounded-xl bg-slate-50 p-4"><p className="text-xs text-slate-500">Influencer Intel · 80% interval coverage</p><p className="mt-1 text-2xl font-extrabold text-slate-900">{(evalRes.influencer_intel.combined_test_coverage_80*100).toFixed(1)}%</p></div>
        <div className="rounded-xl bg-slate-50 p-4"><p className="text-xs text-slate-500">Trend Scout · average top-10 hits</p><p className="mt-1 text-2xl font-extrabold text-slate-900">{evalRes.trend_scout.avg_model_hits.toFixed(2)} / 10</p></div>
        <div className="rounded-xl bg-slate-50 p-4"><p className="text-xs text-slate-500">Campaign Auditor · average caught</p><p className="mt-1 text-2xl font-extrabold text-slate-900">{evalRes.campaign_auditor.avg_caught_total.toFixed(2)} / 10</p></div>
        <div className="rounded-xl bg-slate-50 p-4"><p className="text-xs text-slate-500">Full-agent plan · total predicted views</p><p className="mt-1 text-2xl font-extrabold text-slate-900">{(evalRes.spending_plan.totals.full_agents/1e6).toFixed(2)}M</p></div>
      </div></section>}
    </div>
  )
}
