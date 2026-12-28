import React from 'react'
import { Icon } from './Icon.jsx'
import { sounds } from '../sounds.js'

const ENV_ICONS = {
  foret: '🌲',
  cave: '🕳️',
  grotte: '⛏️',
  salle: '🏛️',
}

const BIOME_ICONS = {
  foret_gobelins: 'Gobelin',
  grotte_squelettes: 'Squelette',
  cave_orcs: 'Orc',
  donjon_dragons: 'Dragon',
}

export function WorldMap({ campagne, onCombat, onDonjon }) {
  if (!campagne) return null
  const biomeCourant = campagne.biome_courant

  return (
    <div className="world-map">
      <h2>🗺️ Carte du Monde</h2>
      <p className="subtitle">Choisissez votre prochaine destination</p>

      <div className="biome-path">
        {campagne.biomes.map((biome, i) => {
          const prog = biome.progression
          const estCourant = biomeCourant && biomeCourant.id === biome.id
          const estTermine = biome.termine
          const estDisponible = biome.disponible

          return (
            <React.Fragment key={biome.id}>
              <div
                className={`biome-card ${estTermine ? 'termine' : ''} ${estDisponible ? 'disponible' : 'verrouille'} ${estCourant ? 'courant' : ''}`}
              >
                <div className="biome-header">
                  <span className="biome-env">{ENV_ICONS[biome.environnement]}</span>
                  <Icon nom={BIOME_ICONS[biome.id] || 'Gobelin'} size={40} />
                </div>
                <h3>{biome.nom}</h3>
                <p className="biome-desc">{biome.description}</p>

                {estDisponible && !estTermine && (
                  <div className="biome-progress">
                    <div className="progress-bar">
                      <div
                        className="progress-fill"
                        style={{ width: `${(prog.combats_faits / prog.nb_combats) * 100}%` }}
                      />
                    </div>
                    <span>Combats : {prog.combats_faits}/{prog.nb_combats}</span>
                  </div>
                )}

                {estTermine && <div className="biome-done">✅ Terminé</div>}
                {!estDisponible && <div className="biome-locked">🔒 Verrouillé</div>}

                {estDisponible && !estTermine && (
                  <div className="biome-actions">
                    {prog.combats_faits < prog.nb_combats && (
                      <button
                        className="btn btn-sm btn-danger"
                        onClick={() => { sounds.clic(); onCombat(biome.id) }}
                      >
                        ⚔️ Combat ({prog.combats_faits + 1}/{prog.nb_combats})
                      </button>
                    )}
                    {prog.combats_faits >= prog.nb_combats && (
                      <button
                        className="btn btn-sm btn-primary"
                        onClick={() => { sounds.clic(); onDonjon(biome.id) }}
                      >
                        👑 Donjon : {biome.boss_nom}
                      </button>
                    )}
                  </div>
                )}

                <div className="biome-quete">
                  📜 {biome.quete.nom} : {prog.tues}/{prog.quete_cible}
                  {prog.quete_terminee && ' ✅'}
                </div>
              </div>
              {i < campagne.biomes.length - 1 && <div className="path-line">→</div>}
            </React.Fragment>
          )
        })}
      </div>
    </div>
  )
}
