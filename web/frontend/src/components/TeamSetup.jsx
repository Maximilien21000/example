import React, { useState } from 'react'
import { Icon } from './Icon.jsx'

const CLASSES = ['Guerrier', 'Voyou', 'Prêtre', 'Mage', 'Chaman', 'Marchand', 'Artisan', 'Loup']

export function TeamSetup({ onSubmit }) {
  const [membres, setMembres] = useState([
    { nom: '', classe: 'Guerrier' },
    { nom: '', classe: 'Prêtre' },
    { nom: '', classe: 'Mage' },
  ])

  const update = (i, field, value) => {
    setMembres((prev) => prev.map((m, idx) => (idx === i ? { ...m, [field]: value } : m)))
  }

  return (
    <div className="team-setup">
      <h2>⚔️ Former votre équipe</h2>
      <p className="subtitle">Choisissez 3 aventuriers pour votre quête</p>
      <div className="team-slots">
        {membres.map((m, i) => (
          <div key={i} className="team-slot">
            <Icon nom={m.classe} size={56} />
            <input
              type="text"
              placeholder={`Nom du ${i + 1}`}
              value={m.nom}
              onChange={(e) => update(i, 'nom', e.target.value)}
            />
            <select value={m.classe} onChange={(e) => update(i, 'classe', e.target.value)}>
              {CLASSES.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>
        ))}
      </div>
      <button className="btn btn-primary btn-lg" onClick={() => onSubmit(membres)}>
        Commencer l'aventure
      </button>
    </div>
  )
}
