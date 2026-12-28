import React, { useState } from 'react'
import { Icon } from './Icon.jsx'
import { CharacterCard } from './CharacterCard.jsx'
import { MapBackground } from './MapBackground.jsx'
import { CombatAnimations, useCombatAnimations } from './CombatAnimations.jsx'
import { sounds } from '../sounds.js'

const ENV_LABELS = {
  foret: '🌲 Forêt',
  cave: '🕳️ Cave',
  grotte: '⛏️ Grotte',
  salle: '🏛️ Salle',
}

export function CombatView({ combat, messages, onAction, onFlee }) {
  const [cible, setCible] = useState(null)
  const [actionEnAttente, setActionEnAttente] = useState(null)
  const animations = useCombatAnimations(messages)

  if (!combat) return null

  const heroesVivants = combat.heroes.filter((h) => !h.au_sol)
  const ennVivants = combat.ennemis.filter((e) => !e.au_sol)

  const choisirAction = (action) => {
    sounds.clic()
    if (!action.cible_type) {
      onAction(action.index, null)
      setActionEnAttente(null)
      return
    }
    setActionEnAttente(action)
    setCible(null)
  }

  const choisirCible = (index, liste) => {
    if (!actionEnAttente) return
    sounds.clic()
    const vivants = actionEnAttente.cible_type === 'ennemi' ? ennVivants : heroesVivants
    const idx = liste === 'ennemi'
      ? combat.ennemis.findIndex((e) => e === vivants[index])
      : combat.heroes.findIndex((h) => h === vivants[index])
    onAction(actionEnAttente.index, idx)
    setActionEnAttente(null)
    setCible(null)
  }

  return (
    <div className={`combat-view env-${combat.environnement}`}>
      <div className="combat-header">
        <span className="env-badge">{ENV_LABELS[combat.environnement] || combat.environnement}</span>
        <span className="tour-badge">Tour {combat.tour}</span>
      </div>

      <div className="battlefield">
        <MapBackground environnement={combat.environnement} />
        <CombatAnimations
          animations={animations}
          heroes={combat.heroes}
          enemies={combat.ennemis}
        />
        <div className="battlefield-content">
        <div className="ennemy-zone">
          <h3>👹 Ennemis</h3>
          <div className="ennemy-row">
            {combat.ennemis.map((e, i) => (
              <div
                key={i}
                className={`ennemy-card ${e.au_sol ? 'dead' : ''} ${cible === i ? 'cible' : ''}`}
                onClick={() => actionEnAttente?.cible_type === 'ennemi' && choisirCible(i, 'ennemi')}
              >
                <Icon nom={e.nom} size={56} className="monster-icon" />
                <span className="ennemy-name">{e.nom}</span>
                <div className="mini-bar">
                  <div className="mini-fill pv" style={{ width: `${(e.pv / e.pv_max) * 100}%` }} />
                </div>
                <span className="mini-val">{e.pv}/{e.pv_max} PV</span>
              </div>
            ))}
          </div>
        </div>

        <div className="vs-divider">⚔️</div>

        <div className="hero-zone">
          <h3>🛡️ Votre équipe {combat.hero_actif && `— ${combat.hero_actif} joue`}</h3>
          <div className="hero-row">
            {combat.heroes.map((h, i) => (
              <div
                key={i}
                className={actionEnAttente?.cible_type === 'allié' && !h.au_sol ? 'cible-ally' : ''}
                onClick={() => actionEnAttente?.cible_type === 'allié' && !h.au_sol && choisirCible(i, 'hero')}
              >
                <CharacterCard perso={h} actif={h.nom === combat.hero_actif} compact />
              </div>
            ))}
          </div>
        </div>
        </div>
      </div>

      {actionEnAttente && (
        <div className="cible-hint">
          👉 Choisissez une cible pour : <strong>{actionEnAttente.label}</strong>
          <button className="btn btn-sm" onClick={() => setActionEnAttente(null)}>Annuler</button>
        </div>
      )}

      <div className="actions-panel">
        <h3>Actions de {combat.hero_actif || '...'}</h3>
        <div className="actions-grid">
          {combat.actions.map((a) => (
            <button
              key={a.index}
              className={`btn action-btn ${!a.disponible ? 'disabled' : ''}`}
              disabled={!a.disponible}
              onClick={() => choisirAction(a)}
            >
              {a.label}
            </button>
          ))}
          <button className="btn action-btn btn-flee" onClick={() => { sounds.rate(); onFlee() }}>
            💨 Fuir le combat (jet DEX)
          </button>
        </div>
      </div>
    </div>
  )
}
