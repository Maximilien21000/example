import React from 'react'
import { Icon } from './Icon.jsx'
import { MapBackground } from './MapBackground.jsx'
import { sounds } from '../sounds.js'

const ENV_LABELS = {
  foret: '🌲 Forêt',
  cave: '🕳️ Cave',
  grotte: '⛏️ Grotte',
  salle: '🏛️ Salle',
}

const TYPE_ICONS = {
  combat: '⚔️',
  boss: '👑',
  treasure: '💰',
  piege: '🪤',
  entree: '🚪',
  sortie: '🏁',
}

export function DungeonView({ donjon, onAffronter, onSalleSimple }) {
  if (!donjon || !donjon.salle) return null
  const salle = donjon.salle

  return (
    <div className={`dungeon-view env-${salle.environnement}`}>
      <div className="dungeon-header">
        <h2>🏰 Donjon</h2>
        <span className="progress">Salle {donjon.salle_index + 1}/{donjon.nb_salles}</span>
      </div>

      <div className="room-card">
        <MapBackground environnement={salle.environnement} />
        <div className="room-card-content">
        <div className="room-icon">{TYPE_ICONS[salle.type] || '❓'}</div>
        <div className="room-info">
          <span className="env-badge">{ENV_LABELS[salle.environnement] || salle.environnement}</span>
          <p className="room-desc">{salle.description}</p>
          {salle.monstres.length > 0 && (
            <div className="room-monsters">
              {salle.monstres.map((m, i) => (
                <span key={i} className="monster-tag">
                  <Icon nom={m.nom} size={24} /> {m.nom} ({m.pv}/{m.pv_max} PV)
                </span>
              ))}
            </div>
          )}
        </div>
        </div>
      </div>

      <div className="dungeon-actions">
        {salle.est_combat && (
          <button className="btn btn-danger btn-lg" onClick={() => { sounds.clic(); onAffronter() }}>
            ⚔️ Affronter les monstres
          </button>
        )}
        {(salle.est_treasure || salle.est_piege) && (
          <button className="btn btn-primary btn-lg" onClick={() => { sounds.coffre(); onSalleSimple() }}>
            {salle.est_treasure ? '💰 Ouvrir le coffre' : '🪤 Désactiver le piège'}
          </button>
        )}
      </div>
    </div>
  )
}
