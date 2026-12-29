import { useEffect, useState } from 'react'

interface Creator { creator_id: number; username: string; amount: number }

interface Props {
  totalBudget: number
  creators: Creator[]
  removed: Creator[]
  busy: boolean
  onUpdate: (budget: number, removed: Creator[]) => void
}

export function CampaignEditor({ totalBudget, creators, removed, busy, onUpdate }: Props) {
  const [budget, setBudget] = useState(String(totalBudget))
  const [out, setOut] = useState<Creator[]>(removed)

  useEffect(() => {
    setBudget(String(totalBudget))
    setOut(removed)
  }, [totalBudget, removed])

  const isOut = (id: number) => out.some(c => c.creator_id === id)
  const toggle = (c: Creator) =>
    setOut(isOut(c.creator_id) ? out.filter(x => x.creator_id !== c.creator_id) : [...out, c])

  const value = Number(budget)
  const valid = Number.isInteger(value) && value > 0
  // creators removed earlier are not in the new plan, but can still be restored
  const rows = [...creators, ...removed.filter(r => !creators.some(c => c.creator_id === r.creator_id))]

  return (
    <div className="card">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">Campaign Editor</h3>
      <label className="block text-sm text-gray-500 mb-1" htmlFor="budget">Budget (₹)</label>
      <input id="budget" type="number" min="1" className="input mb-4" value={budget}
        onChange={e => setBudget(e.target.value)} />
      <p className="text-sm text-gray-500 mb-2">Untick a creator to leave them out.</p>
      <div className="space-y-1 mb-4">
        {rows.map(c => (
          <label key={c.creator_id} className="flex items-center gap-2 text-sm text-gray-700">
            <input type="checkbox" checked={!isOut(c.creator_id)} onChange={() => toggle(c)} />
            <span className={isOut(c.creator_id) ? 'line-through' : ''}>@{c.username}</span>
          </label>
        ))}
      </div>
      <button className="btn-primary" disabled={busy || !valid} onClick={() => onUpdate(value, out)}>
        {busy ? 'Updating...' : 'Update plan'}
      </button>
    </div>
  )
}
