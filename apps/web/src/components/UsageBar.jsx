import { useState } from 'react'

export default function UsageBar({ usageData }) {
  const [showHover, setShowHover] = useState(false)

  if (!usageData) return null

  const totalTokens = usageData.chat_totals?.total_tokens || 0
  const pct = Math.min(100, (totalTokens / 1000000) * 100)

  return (
    <div className="usage-bar"
      onMouseEnter={() => setShowHover(true)}
      onMouseLeave={() => setShowHover(false)}>
      <div className="usage-bar-label">
        <span>Tokens: {totalTokens.toLocaleString()}</span>
        <span>Cost: ${(usageData.chat_totals?.cost || 0).toFixed(4)}</span>
      </div>
      <div className="usage-bar-track">
        <div className="usage-bar-fill" style={{ width: `${pct}%` }} />
      </div>
      <div className="usage-bar-percent">{pct.toFixed(1)}%</div>
      {showHover && (
        <div className="usage-hover-card">
          <h4>Usage by Model</h4>
          {(usageData.by_model || []).map((m, i) => (
            <div key={i} className="usage-model-row">
              <span className="usage-model-name">{m.provider}/{m.model}</span>
              <span className="usage-model-tokens">{(m.total_tokens || 0).toLocaleString()} tokens</span>
              <span className="usage-model-cost">${(m.cost || 0).toFixed(4)}</span>
            </div>
          ))}
          <div className="usage-global-row">
            <span>Global: {(usageData.global_totals?.total_tokens || 0).toLocaleString()} tokens</span>
            <span>${(usageData.global_totals?.cost || 0).toFixed(4)}</span>
          </div>
        </div>
      )}
    </div>
  )
}