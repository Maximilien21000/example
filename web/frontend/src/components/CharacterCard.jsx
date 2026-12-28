import React from 'react'
import { Icon } from './Icon.jsx'

export function CharacterCard({ perso, actif = false, onClick, compact = false }) {
  const pvPct = Math.max(0, (perso.pv / perso.pv_max) * 100)
  const mpPct = Math.max(0, (perso.mp / Math.max(1, perso.mp_max)) * 100)
  return (
    <div
      className={`char-card ${actif ? 'actif' : ''} ${perso.au_sol ? 'au-sol' : ''} ${compact ? 'compact' : ''}`}
      onClick={onClick}
    >
      <div className="char-header">
        <Icon nom={perso.classe} size={compact ? 32 : 44} />
        <div className="char-name">
          <strong>{perso.nom}</strong>
          <span className="char-class">{perso.classe} · Niv {perso.niveau}</span>
        </div>
      </div>
      <div className="bars">
        <div className="bar pv">
          <span className="bar-label">PV</span>
          <div className="bar-track">
            <div className="bar-fill" style={{ width: `${pvPct}%` }} />
          </div>
          <span className="bar-value">{perso.pv}/{perso.pv_max}</span>
        </div>
        <div className="bar mp">
          <span className="bar-label">MP</span>
          <div className="bar-track">
            <div className="bar-fill" style={{ width: `${mpPct}%` }} />
          </div>
          <span className="bar-value">{perso.mp}/{perso.mp_max}</span>
        </div>
      </div>
      {!compact && (
        <div className="char-stats">
          <span>FOR {perso.for}</span>
          <span>CON {perso.con}</span>
          <span>DEX {perso.dex}</span>
          <span>POW {perso.pow}</span>
          <span>Prot {perso.protection}</span>
        </div>
      )}
      {perso.xp_suil && (
        <div className="xp-bar">
          XP {perso.xp}/{perso.xp_suil}
        </div>
      )}
    </div>
  )
}
