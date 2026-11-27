import { useState } from 'react'
import Button from './ui/Button'
import Select from './ui/Select'
import Input from './ui/Input'
import { PROVIDERS } from '../constants'
import { switchModel } from '../api'

export default function SettingsModal({ show, onClose, settings, onSwitch }) {
  const [provProvider, setProvProvider] = useState(settings?.provider || '')
  const [provModel, setProvModel] = useState(settings?.model || '')
  const [switching, setSwitching] = useState(false)
  const [saved, setSaved] = useState(false)

  if (!show) return null

  async function handleSwitch() {
    if (!provProvider || !provModel) return
    setSwitching(true)
    try {
      const data = await switchModel(provProvider, provModel)
      onSwitch(data)
      setSaved(true)
      setTimeout(() => { setSaved(false); onClose() }, 800)
    } catch (e) { alert('Failed: ' + (e.detail || 'Unknown error')) }
    finally { setSwitching(false) }
  }

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Settings</h2>
          <Button onClick={onClose} className="btn-close">✕</Button>
        </div>
        <div className="modal-body">
          <div className="settings-section">
            <h3>Model</h3>
            <label>Provider</label>
            <Select value={provProvider} onChange={e => setProvProvider(e.target.value)} options={PROVIDERS} />
            <label>Model</label>
            <Input value={provModel} onChange={e => setProvModel(e.target.value)} placeholder="e.g. gemini-3.5-flash" />
            <Button onClick={handleSwitch} disabled={switching || !provProvider || !provModel}>
              {switching ? 'Switching...' : 'Switch Model'}
            </Button>
            {saved && <div className="settings-saved">✓ Saved</div>}
          </div>
          <div className="settings-section">
            <h3>Current</h3>
            <p>{settings?.provider}/{settings?.model}</p>
          </div>
        </div>
      </div>
    </div>
  )
}