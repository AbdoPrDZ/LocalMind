import { useState } from 'react'
import Button from './ui/Button'
import Input from './ui/Input'

export default function Pages({ pages, onSelect, onCreate }) {
  const [newName, setNewName] = useState('')

  async function handleCreate() {
    if (!newName.trim()) return
    await onCreate(newName.trim())
    setNewName('')
  }

  return (
    <div className="pages-view">
      <div className="pages-header">
        <h2>Pages</h2>
        <div className="pages-new-row">
          <Input value={newName} onChange={e => setNewName(e.target.value)}
            placeholder="New page name..." />
          <Button onClick={handleCreate}>+</Button>
        </div>
      </div>
      <ul className="pages-list">
        {pages.map(p => (
          <li key={p.name} onClick={() => onSelect(p.name)}>
            {p.name}
          </li>
        ))}
      </ul>
      {pages.length === 0 && (
        <p className="pages-empty">No pages yet. Create one above.</p>
      )}
    </div>
  )
}