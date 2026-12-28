import React, { useEffect, useState } from 'react'
import { api } from './api.js'
import { playSoundsForMessages, sounds, setSoundEnabled, isSoundEnabled } from './sounds.js'
import { TeamSetup } from './components/TeamSetup.jsx'
import { CombatView } from './components/CombatView.jsx'
import { DungeonView } from './components/DungeonView.jsx'
import { InventoryView } from './components/InventoryView.jsx'
import { CharacterCard } from './components/CharacterCard.jsx'
import { WorldMap } from './components/WorldMap.jsx'

export default function App() {
  const [etat, setEtat] = useState(null)
  const [loading, setLoading] = useState(true)
  const [tab, setTab] = useState('équipe')
  const [sonsOn, setSonsOn] = useState(isSoundEnabled())

  useEffect(() => {
    api.etat().then((e) => { setEtat(e); setLoading(false) }).catch(() => setLoading(false))
  }, [])

  const update = (promise) => {
    setLoading(true)
    promise.then((e) => {
      playSoundsForMessages(e.messages)
      setEtat(e)
      setLoading(false)
    }).catch(() => setLoading(false))
  }

  const toggleSons = () => {
    const newValue = !sonsOn
    setSonsOn(newValue)
    setSoundEnabled(newValue)
    if (newValue) sounds.clic()
  }

  if (loading && !etat) return <div className="loading">Chargement...</div>
  if (!etat) return <div className="loading">Erreur de connexion à l'API</div>

  const { equipe, combat, donjon, messages, contexte } = etat
  const aEquipe = equipe.membres.length > 0

  return (
    <div className="app">
      <header className="app-header">
        <h1>🐉 RPG RuneQuest</h1>
        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
          <button className="btn btn-sm" onClick={toggleSons}>
            {sonsOn ? '🔊 Sons' : '🔇 Sons'}
          </button>
          {aEquipe && (
            <nav className="tabs">
              {['carte', 'équipe', 'inventaire'].map((t) => (
                <button
                  key={t}
                  className={`tab ${tab === t ? 'active' : ''}`}
                  onClick={() => { setTab(t); sounds.clic() }}
                >
                  {t === 'carte' ? '🗺️ Carte' : t === 'équipe' ? '👥 Équipe' : '🎒 Inventaire'}
                </button>
              ))}
            </nav>
          )}
        </div>
      </header>

      {messages.length > 0 && (
        <div className="message-log">
          {messages.map((m, i) => <div key={i} className="log-line">{m}</div>)}
        </div>
      )}

      <main className="app-main">
        {!aEquipe && (
          <TeamSetup onSubmit={(membres) => update(api.nouvelleEquipe(membres))} />
        )}

        {aEquipe && contexte === 'combat' && combat && (
          <CombatView
            combat={combat}
            messages={messages}
            onAction={(ai, ci) => update(api.action(ai, ci))}
            onFlee={() => update(api.fuir())}
          />
        )}

        {aEquipe && contexte === 'donjon' && donjon && (
          <DungeonView
            donjon={donjon}
            onAffronter={() => update(api.donjonAffronter())}
            onSalleSimple={() => update(api.donjonSalle())}
          />
        )}

        {aEquipe && (contexte === 'fiche' || (!combat && !donjon)) && tab === 'équipe' && (
          <div className="team-view">
            <div className="team-cards">
              {equipe.membres.map((m, i) => (
                <CharacterCard key={i} perso={m} />
              ))}
            </div>
            <div className="game-actions">
              <button className="btn btn-danger btn-lg" onClick={() => { sounds.clic(); update(api.combatRapide()) }}>
                ⚔️ Combat rapide
              </button>
              <button className="btn btn-primary btn-lg" onClick={() => { sounds.clic(); update(api.donjon()) }}>
                🏰 Entrer dans un donjon
              </button>
              <button className="btn btn-sm" onClick={() => { sounds.clic(); update(api.rejouer()) }}>
                🔄 Nouvelle partie
              </button>
            </div>
          </div>
        )}

        {aEquipe && tab === 'carte' && (
          <WorldMap
            campagne={etat.campagne}
            onCombat={(bid) => update(api.biomeCombat(bid))}
            onDonjon={(bid) => update(api.biomeDonjon(bid))}
          />
        )}

        {aEquipe && tab === 'inventaire' && (
          <InventoryView
            inventaire={equipe.inventaire}
            membres={equipe.membres}
            onEquiper={(mi, nom) => update(api.equiper(mi, nom))}
            onUtiliser={(mi, nom) => update(api.utiliser(mi, nom))}
          />
        )}
      </main>
    </div>
  )
}
