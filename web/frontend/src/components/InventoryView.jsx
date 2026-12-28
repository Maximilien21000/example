import React, { useState } from 'react'

export function InventoryView({ inventaire, membres, onEquiper, onUtiliser }) {
  const [membreSel, setMembreSel] = useState(0)

  const conso = inventaire.filter((e) => ['potion', 'cristal'].includes(e.type))
  const equip = inventaire.filter((e) => ['arme', 'armure', 'gant'].includes(e.type))

  return (
    <div className="inventory-view">
      <h2>🎒 Inventaire de l'équipe</h2>

      <div className="membre-selector">
        <span>Équiper / utiliser pour :</span>
        {membres.map((m, i) => (
          <button
            key={i}
            className={`btn btn-sm ${membreSel === i ? 'btn-primary' : ''}`}
            onClick={() => setMembreSel(i)}
          >
            {m.nom} ({m.classe})
          </button>
        ))}
      </div>

      <div className="inv-section">
        <h3>🧪 Consommables</h3>
        {conso.length === 0 && <p className="empty">Aucun consommable.</p>}
        <div className="inv-grid">
          {conso.map((e, i) => (
            <div key={i} className="inv-item">
              <span className="inv-name">{e.nom}</span>
              <span className="inv-desc">{e.description}</span>
              <button className="btn btn-sm" onClick={() => onUtiliser(membreSel, e.nom)}>
                Utiliser
              </button>
            </div>
          ))}
        </div>
      </div>

      <div className="inv-section">
        <h3>⚔️ Équipements</h3>
        {equip.length === 0 && <p className="empty">Aucun équipement.</p>}
        <div className="inv-grid">
          {equip.map((e, i) => (
            <div key={i} className="inv-item">
              <span className="inv-name">{e.nom} <em>({e.type})</em></span>
              <span className="inv-desc">{e.description}</span>
              {e.classes.length > 0 && (
                <span className="inv-req">Classes : {e.classes.join(', ')}</span>
              )}
              {e.force_min > 0 && <span className="inv-req">FOR min : {e.force_min}</span>}
              <button className="btn btn-sm" onClick={() => onEquiper(membreSel, e.nom)}>
                Équiper
              </button>
            </div>
          ))}
        </div>
      </div>

      <div className="inv-section">
        <h3>👤 Équipements actuels — {membres[membreSel]?.nom}</h3>
        {membres[membreSel] && (
          <div className="equipped-list">
            <span>Arme : {membres[membreSel].arme_eq || '—'}</span>
            <span>Armure : {membres[membreSel].armure_eq || '—'}</span>
            <span>Gant : {membres[membreSel].gant_eq || '—'}</span>
            <span>Protection totale : {membres[membreSel].protection}</span>
            <span>Bonus esquive : +{membres[membreSel].esquive_bonus}</span>
          </div>
        )}
      </div>
    </div>
  )
}
