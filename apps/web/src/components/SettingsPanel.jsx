import { useState } from 'react'
import Button from './ui/Button'
import Input from './ui/Input'
import { PROVIDERS } from '../constants'
import Select from './ui/Select'

export default function SettingsPanel({ settings, onSwitch }) {
  const [provProvider, setProvProvider] = useState(settings?.provider || '')
  const [provModel, setProvModel] = useState(settings?.model || '')
  const [switching, setSwitching] = useState(false)

  async function handleSwitch() {
    if (!provProvider || !provModel) return
    setSwitching(true)
    try {
      const res = await fetch('/api/settings/model', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ provider: provProvider, model: provModel }),
      })
      if (res.ok) {
        const data = await res.json()
        onSwitch(data)
      } else {
        const data = await res.json()
        alert('Failed: ' + (data.detail || 'Unknown error'))
      }
    } catch (e) { console.error(e) }
    finally { setSwitching(false) }
  }

  return (
    <div className="settings-panel">
      <h3>Model Settings</h3>
      <label>Provider</label>
      <Select value={provProvider} onChange={e => setProvProvider(e.target.value)} options={PROVIDERS} />
      <label>Model</label>
      <Input value={provModel} onChange={e => setProvModel(e.target.value)} placeholder="e.g. gemini-3.5-flash" />
      <Button onClick={handleSwitch} disabled={switching || !provProvider || !provModel}>
        {switching ? 'Switching...' : 'Switch Model'}
      </Button>
      {settings && (
        <div className="current-model">Active: {settings.provider}/{settings.model}</div>
      )}
    </div>
  )
}