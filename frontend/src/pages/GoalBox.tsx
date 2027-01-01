import { useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { Loader2, Sparkles } from 'lucide-react'
import axios from 'axios'

const EXAMPLE = 'Launch a budget gaming headset for college students, ₹10 lakh. Avoid gambling.'

export function GoalBox() {
  const navigate = useNavigate()
  const [params] = useSearchParams()
  const briefId = params.get('brief_id')
  const [text, setText] = useState('')
  const [status, setStatus] = useState('')
  const [error, setError] = useState('')

  // opening a saved campaign fills the box with it
  useEffect(() => {
    if (!briefId) return
    axios.get(`/api/briefs/${briefId}`)
      .then(res => setText(`${res.data.audience}. Topics: ${res.data.topics.join(', ')}. Budget ₹${res.data.budget}`))
      .catch(() => setError('That saved campaign is no longer available. Type your goal again.'))
  }, [briefId])

  const makePlan = async () => {
    setError('')
    setStatus('Reading your goal...')
    try {
      const { data } = await axios.post('/api/briefs/parse', { text })
      const topics: string[] = data.topics || []
      if (topics.length === 0) {
        setError('What is the product, or what kind of creators do you want? For example: skincare, gaming or fitness.')
        return
      }
      const budget = Number(data.budget) || 1000000
      const brief = await axios.post('/api/briefs', {
        name: data.name || text.slice(0, 60),
        brand: data.brand || 'Brand',
        goal: data.goal || 'reach',
        audience: data.audience || text,
        topics,
        avoid_topics: data.avoid_topics || [],
        budget,
      })
      setStatus(`Looking for ${topics.slice(0, 3).join(', ')} creators with ₹${budget.toLocaleString('en-IN')}. This can take a few minutes.`)
      const plan = await axios.post('/api/plans/generate', {
        brief_id: brief.data.id,
        plan_date: '2019-09-15T00:00:00',
        budget,
      })
      navigate(`/plan/${plan.data.plan.id}`)
    } catch (err: any) {
      const detail = err.response?.data?.detail
      setError(typeof detail === 'string' ? detail : 'Could not make the plan. Please try again.')
    } finally {
      setStatus('')
    }
  }

  const busy = status !== ''
  return (
    <div className="max-w-2xl mx-auto space-y-4">
      <h2 className="text-3xl font-bold text-gray-900">What do you want to achieve?</h2>
      <p className="text-gray-600">Say it in a sentence or two, with your budget.</p>
      <div className="card space-y-4">
        <textarea className="input w-full" rows={4} value={text} placeholder={EXAMPLE}
          aria-label="Campaign goal" disabled={busy} onChange={e => setText(e.target.value)} />
        <button className="btn-primary inline-flex items-center gap-2" disabled={busy || !text.trim()} onClick={makePlan}>
          {busy ? <Loader2 size={18} className="animate-spin" /> : <Sparkles size={18} />}
          {busy ? 'Working...' : 'Make my plan'}
        </button>
        {status && <p className="text-sm text-gray-600">{status}</p>}
        {error && <p className="text-sm text-red-600">{error}</p>}
      </div>
    </div>
  )
}
