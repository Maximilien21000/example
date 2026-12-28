// Effets sonores procéduraux avec l'API Web Audio
// Génère des sons à la volée, sans fichiers audio externes.

let audioContext = null
let enabled = true

function getContext() {
  if (!audioContext) {
    audioContext = new (window.AudioContext || window.webkitAudioContext)()
  }
  if (audioContext.state === 'suspended') {
    audioContext.resume()
  }
  return audioContext
}

function playTone(freq, duration, type = 'sine', volume = 0.3, delay = 0) {
  if (!enabled) return
  const ctx = getContext()
  const osc = ctx.createOscillator()
  const gain = ctx.createGain()
  osc.connect(gain)
  gain.connect(ctx.destination)
  osc.type = type
  osc.frequency.setValueAtTime(freq, ctx.currentTime + delay)
  gain.gain.setValueAtTime(volume, ctx.currentTime + delay)
  gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + delay + duration)
  osc.start(ctx.currentTime + delay)
  osc.stop(ctx.currentTime + delay + duration)
}

function playNoise(duration, volume = 0.2, delay = 0) {
  if (!enabled) return
  const ctx = getContext()
  const bufferSize = ctx.sampleRate * duration
  const buffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate)
  const data = buffer.getChannelData(0)
  for (let i = 0; i < bufferSize; i++) {
    data[i] = (Math.random() * 2 - 1) * (1 - i / bufferSize)
  }
  const src = ctx.createBufferSource()
  const gain = ctx.createGain()
  src.connect(gain)
  gain.connect(ctx.destination)
  gain.gain.setValueAtTime(volume, ctx.currentTime + delay)
  src.buffer = buffer
  src.start(ctx.currentTime + delay)
}

export const sounds = {
  // Impact d'arme : bruit sec + ton grave
  impact() {
    playNoise(0.15, 0.4)
    playTone(80, 0.2, 'square', 0.3)
  },
  // Attaque ratée : son qui glisse vers le bas
  rate() {
    const ctx = getContext()
    const osc = ctx.createOscillator()
    const gain = ctx.createGain()
    osc.connect(gain)
    gain.connect(ctx.destination)
    osc.type = 'sine'
    osc.frequency.setValueAtTime(600, ctx.currentTime)
    osc.frequency.exponentialRampToValueAtTime(200, ctx.currentTime + 0.3)
    gain.gain.setValueAtTime(0.2, ctx.currentTime)
    gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.3)
    if (enabled) {
      osc.start()
      osc.stop(ctx.currentTime + 0.3)
    }
  },
  // Sortilège : montée mélodique
  sort() {
    playTone(440, 0.15, 'sine', 0.25, 0)
    playTone(554, 0.15, 'sine', 0.25, 0.1)
    playTone(659, 0.2, 'sine', 0.25, 0.2)
  },
  // Victoire : fanfare
  victoire() {
    playTone(523, 0.2, 'square', 0.2, 0)
    playTone(659, 0.2, 'square', 0.2, 0.15)
    playTone(784, 0.3, 'square', 0.2, 0.3)
    playTone(1047, 0.4, 'square', 0.2, 0.45)
  },
  // Défaite : descente
  defaite() {
    playTone(392, 0.3, 'sawtooth', 0.2, 0)
    playTone(330, 0.3, 'sawtooth', 0.2, 0.2)
    playTone(262, 0.5, 'sawtooth', 0.2, 0.4)
  },
  // Level up : arpège ascendant
  niveau() {
    playTone(523, 0.1, 'triangle', 0.3, 0)
    playTone(659, 0.1, 'triangle', 0.3, 0.08)
    playTone(784, 0.1, 'triangle', 0.3, 0.16)
    playTone(1047, 0.3, 'triangle', 0.3, 0.24)
  },
  // Clic sur bouton
  clic() {
    playTone(800, 0.05, 'square', 0.15)
  },
  // Coffre ouvert
  coffre() {
    playTone(440, 0.1, 'sine', 0.2, 0)
    playTone(554, 0.1, 'sine', 0.2, 0.08)
    playTone(659, 0.1, 'sine', 0.2, 0.16)
    playTone(880, 0.2, 'sine', 0.2, 0.24)
  },
}

export function setSoundEnabled(value) {
  enabled = value
}

export function isSoundEnabled() {
  return enabled
}

// Analyse les messages du serveur pour jouer le bon son
export function playSoundsForMessages(messages) {
  if (!enabled || !messages || messages.length === 0) return
  const text = messages.join(' ').toLowerCase()
  if (text.includes('victoire') || text.includes('gagné')) {
    sounds.victoire()
  } else if (text.includes('défaite') || text.includes('à terre') || text.includes('fin')) {
    sounds.defaite()
  } else if (text.includes('niveau') || text.includes('passe au niveau')) {
    sounds.niveau()
  } else if (text.includes('coffre') || text.includes('trésor')) {
    sounds.coffre()
  } else if (text.includes('sort') || text.includes('magie')) {
    sounds.sort()
  } else if (text.includes('touche') || text.includes('blesse') || text.includes('dégâts')) {
    sounds.impact()
  } else if (text.includes('rate') || text.includes('esquive')) {
    sounds.rate()
  }
}
