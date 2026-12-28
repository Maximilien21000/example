import React from 'react'

// Paysages procéduraux SVG pour les fonds de carte
// Style pixel art / fantasy dessiné en SVG

function ForestBackground() {
  const trees = []
  for (let i = 0; i < 12; i++) {
    const x = i * 90 + (i % 3) * 20
    const h = 60 + (i % 4) * 20
    trees.push(
      <g key={i} opacity={0.3 + (i % 3) * 0.1}>
        <rect x={x} y={100 - h} width="8" height={h} fill="#1a3a1a" />
        <polygon points={`${x - 15},${100 - h} ${x + 4},${100 - h - 30} ${x + 23},${100 - h}`} fill="#2d5a2d" />
        <polygon points={`${x - 12},${100 - h + 15} ${x + 4},${100 - h - 15} ${x + 20},${100 - h + 15}`} fill="#3a7a3a" />
      </g>
    )
  }
  return (
    <svg className="map-bg" viewBox="0 0 1080 200" preserveAspectRatio="xMidYMax slice">
      <defs>
        <linearGradient id="forestSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#1a3a2a" />
          <stop offset="100%" stopColor="#0d1f0d" />
        </linearGradient>
      </defs>
      <rect width="1080" height="200" fill="url(#forestSky)" />
      {trees}
      <rect y="180" width="1080" height="20" fill="#1a3a1a" />
      {Array.from({ length: 40 }).map((_, i) => (
        <rect key={i} x={i * 28} y={175 + (i % 3) * 3} width="4" height="8" fill="#2d5a2d" opacity="0.6" />
      ))}
    </svg>
  )
}

function CaveBackground() {
  return (
    <svg className="map-bg" viewBox="0 0 1080 200" preserveAspectRatio="xMidYMax slice">
      <defs>
        <linearGradient id="caveBg" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#3a1a1a" />
          <stop offset="100%" stopColor="#1a0d0d" />
        </linearGradient>
      </defs>
      <rect width="1080" height="200" fill="url(#caveBg)" />
      {Array.from({ length: 15 }).map((_, i) => (
        <polygon
          key={i}
          points={`${i * 75},0 ${i * 75 + 20},0 ${i * 75 + 10},${40 + (i % 3) * 20}`}
          fill="#2a1a1a"
          opacity="0.5"
        />
      ))}
      {Array.from({ length: 10 }).map((_, i) => (
        <ellipse key={i} cx={i * 110 + 30} cy="200" rx="40" ry="25" fill="#2a1a1a" opacity="0.4" />
      ))}
    </svg>
  )
}

function GrottoBackground() {
  return (
    <svg className="map-bg" viewBox="0 0 1080 200" preserveAspectRatio="xMidYMax slice">
      <defs>
        <linearGradient id="grottoBg" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#1a1a3a" />
          <stop offset="100%" stopColor="#0d0d24" />
        </linearGradient>
      </defs>
      <rect width="1080" height="200" fill="url(#grottoBg)" />
      {Array.from({ length: 20 }).map((_, i) => (
        <polygon
          key={`s-${i}`}
          points={`${i * 55},0 ${i * 55 + 15},0 ${i * 55 + 7},${30 + (i % 4) * 15}`}
          fill="#2a2a4a"
          opacity="0.6"
        />
      ))}
      {Array.from({ length: 15 }).map((_, i) => (
        <polygon
          key={`g-${i}`}
          points={`${i * 75},200 ${i * 75 + 20},200 ${i * 75 + 10},${170 - (i % 3) * 10}`}
          fill="#2a2a4a"
          opacity="0.5"
        />
      ))}
      {Array.from({ length: 8 }).map((_, i) => (
        <circle key={i} cx={i * 140 + 50} cy={60 + (i % 3) * 30} r="2" fill="#4a4a8a" opacity="0.4" />
      ))}
    </svg>
  )
}

function SalleBackground() {
  return (
    <svg className="map-bg" viewBox="0 0 1080 200" preserveAspectRatio="xMidYMax slice">
      <defs>
        <linearGradient id="salleBg" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#3a2e1a" />
          <stop offset="100%" stopColor="#1a160d" />
        </linearGradient>
      </defs>
      <rect width="1080" height="200" fill="url(#salleBg)" />
      {Array.from({ length: 9 }).map((_, row) =>
        Array.from({ length: 18 }).map((_, col) => (
          <rect
            key={`${row}-${col}`}
            x={col * 60 + (row % 2) * 30}
            y={row * 22}
            width="58"
            height="20"
            fill="#2a2214"
            stroke="#1a160d"
            strokeWidth="1"
            opacity="0.4"
          />
        ))
      )}
      {[100, 500, 900].map((x, i) => (
        <g key={i}>
          <rect x={x} y="40" width="6" height="30" fill="#4a3a1a" />
          <ellipse cx={x + 3} cy="35" rx="8" ry="12" fill="#ffaa00" opacity="0.6" />
          <ellipse cx={x + 3} cy="35" rx="4" ry="7" fill="#ffdd44" opacity="0.8" />
        </g>
      ))}
    </svg>
  )
}

const backgrounds = {
  foret: ForestBackground,
  cave: CaveBackground,
  grotte: GrottoBackground,
  salle: SalleBackground,
}

export function MapBackground({ environnement }) {
  const Bg = backgrounds[environnement] || SalleBackground
  return <Bg />
}
