import React, { useEffect, useState, useRef } from 'react'

// Analyse les messages pour détecter les événements de combat
// et génère des animations correspondantes.

let animId = 0

function parseMessages(messages) {
  const events = []
  const text = messages.join('\n')

  // Détecter les sorts
  const spellMatch = text.match(/(\w+) lance (\w+) sur (\w+)/)
  if (spellMatch) {
    events.push({ type: 'spell', from: spellMatch[1], spell: spellMatch[2], to: spellMatch[3] })
  }

  // Détecter les attaques physiques
  const attackMatch = text.match(/(\w+) (blesse|touche) (\w+) avec (\w+)/)
  if (attackMatch) {
    events.push({ type: 'attack', from: attackMatch[1], to: attackMatch[3], weapon: attackMatch[4] })
  }

  // Détecter les esquives
  const dodgeMatch = text.match(/touche (\w+) mais esquive/)
  if (dodgeMatch) {
    events.push({ type: 'dodge', target: dodgeMatch[1] })
  }

  // Détecter les dégâts
  const dmgMatch = text.match(/: (\d+) dégâts/)
  if (dmgMatch) {
    events.push({ type: 'damage', amount: dmgMatch[1] })
  }

  return events
}

export function useCombatAnimations(messages) {
  const [animations, setAnimations] = useState([])
  const prevMessages = useRef([])

  useEffect(() => {
    if (!messages || messages.length === 0) return
    // Seulement analyser les nouveaux messages
    const newMessages = messages.filter((m) => !prevMessages.current.includes(m))
    if (newMessages.length === 0) return
    prevMessages.current = messages

    const events = parseMessages(newMessages)
    if (events.length === 0) return

    const newAnims = events.map((e) => ({ ...e, id: ++animId }))
    setAnimations((prev) => [...prev, ...newAnims])

    // Retirer les animations après 1.5s
    const timer = setTimeout(() => {
      setAnimations((prev) => prev.filter((a) => !newAnims.some((n) => n.id === a.id)))
    }, 1500)
    return () => clearTimeout(timer)
  }, [messages])

  return animations
}

export function CombatAnimations({ animations, heroes, enemies }) {
  return (
    <div className="anim-layer">
      {animations.map((anim) => {
        if (anim.type === 'attack') {
          // Épée qui vole de l'attaquant vers la cible
          const fromHero = heroes.find((h) => h.nom === anim.from)
          const fromEnemy = enemies.find((e) => e.nom === anim.from)
          const isFromHero = !!fromHero
          return (
            <div
              key={anim.id}
              className="anim-sword"
              style={{
                left: isFromHero ? '20%' : '70%',
                top: '40%',
                transform: isFromHero ? 'none' : 'scaleX(-1)',
              }}
            >
              ⚔️
            </div>
          )
        }
        if (anim.type === 'spell') {
          const fromHero = heroes.find((h) => h.nom === anim.from)
          const isFromHero = !!fromHero
          return (
            <div
              key={anim.id}
              className="anim-magic"
              style={{
                left: isFromHero ? '20%' : '70%',
                top: '40%',
              }}
            >
              ✨
            </div>
          )
        }
        if (anim.type === 'damage') {
          return (
            <div
              key={anim.id}
              className="anim-damage"
              style={{ left: '50%', top: '30%' }}
            >
              -{anim.amount}
            </div>
          )
        }
        return null
      })}
    </div>
  )
}
