import React from 'react'

// Icônes SVG procédurales pour les classes et monstres
const paths = {
  Guerrier: (
    <>
      <path d="M12 2 L12 8" stroke="currentColor" strokeWidth="2" />
      <path d="M8 8 L16 8 L16 14 L12 22 L8 14 Z" fill="currentColor" opacity="0.8" />
      <path d="M6 10 L18 10" stroke="currentColor" strokeWidth="2" />
      <circle cx="12" cy="6" r="2" fill="currentColor" />
    </>
  ),
  Voyou: (
    <>
      <path d="M4 20 L20 4" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
      <path d="M4 4 L20 20" stroke="currentColor" strokeWidth="2" strokeLinecap="round" opacity="0.5" />
      <circle cx="12" cy="12" r="3" fill="currentColor" />
    </>
  ),
  Prêtre: (
    <>
      <path d="M12 2 L12 22" stroke="currentColor" strokeWidth="2.5" />
      <path d="M6 8 L18 8" stroke="currentColor" strokeWidth="2.5" />
      <circle cx="12" cy="6" r="3" fill="none" stroke="currentColor" strokeWidth="1.5" />
      <path d="M8 22 L16 22" stroke="currentColor" strokeWidth="2" />
    </>
  ),
  Mage: (
    <>
      <path d="M12 2 L12 22" stroke="currentColor" strokeWidth="2" />
      <circle cx="12" cy="6" r="4" fill="none" stroke="currentColor" strokeWidth="2" />
      <circle cx="12" cy="6" r="1.5" fill="currentColor" />
      <path d="M6 14 Q12 10 18 14" fill="none" stroke="currentColor" strokeWidth="1.5" />
      <path d="M6 18 Q12 14 18 18" fill="none" stroke="currentColor" strokeWidth="1.5" opacity="0.6" />
    </>
  ),
  Chaman: (
    <>
      <path d="M12 22 L12 8" stroke="currentColor" strokeWidth="2" />
      <path d="M12 8 L6 2 M12 8 L18 2" stroke="currentColor" strokeWidth="1.5" />
      <circle cx="6" cy="2" r="2" fill="currentColor" />
      <circle cx="18" cy="2" r="2" fill="currentColor" />
      <circle cx="12" cy="14" r="3" fill="none" stroke="currentColor" strokeWidth="1.5" />
    </>
  ),
  Marchand: (
    <>
      <circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" strokeWidth="2" />
      <path d="M12 7 L12 17 M9 9 L15 9 M9 15 L15 15" stroke="currentColor" strokeWidth="1.5" />
    </>
  ),
  Artisan: (
    <>
      <path d="M4 20 L14 10" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
      <path d="M12 4 L20 12 L16 16 L8 8 Z" fill="currentColor" opacity="0.7" />
      <circle cx="6" cy="18" r="2" fill="currentColor" />
    </>
  ),
  Gobelin: (
    <>
      <circle cx="12" cy="13" r="7" fill="currentColor" opacity="0.7" />
      <path d="M6 8 L3 3 L8 6 Z" fill="currentColor" />
      <path d="M18 8 L21 3 L16 6 Z" fill="currentColor" />
      <circle cx="9" cy="12" r="1.5" fill="#000" />
      <circle cx="15" cy="12" r="1.5" fill="#000" />
      <path d="M9 17 Q12 19 15 17" stroke="#000" strokeWidth="1" fill="none" />
    </>
  ),
  'Loup géant': (
    <>
      <path d="M4 18 Q4 10 12 10 Q20 10 20 18" fill="currentColor" opacity="0.7" />
      <circle cx="12" cy="8" r="5" fill="currentColor" />
      <path d="M8 5 L6 1 L10 4 Z" fill="currentColor" />
      <path d="M16 5 L18 1 L14 4 Z" fill="currentColor" />
      <circle cx="10" cy="8" r="1" fill="#000" />
      <circle cx="14" cy="8" r="1" fill="#000" />
      <path d="M10 11 L14 11" stroke="#000" strokeWidth="1" />
    </>
  ),
  Loup: (
    <>
      <path d="M4 18 Q4 10 12 10 Q20 10 20 18" fill="currentColor" opacity="0.7" />
      <circle cx="12" cy="8" r="5" fill="currentColor" />
      <path d="M8 5 L6 1 L10 4 Z" fill="currentColor" />
      <path d="M16 5 L18 1 L14 4 Z" fill="currentColor" />
      <circle cx="10" cy="8" r="1" fill="#000" />
      <circle cx="14" cy="8" r="1" fill="#000" />
      <path d="M10 11 L14 11" stroke="#000" strokeWidth="1" />
    </>
  ),
  Squelette: (
    <>
      <circle cx="12" cy="7" r="4" fill="none" stroke="currentColor" strokeWidth="2" />
      <circle cx="10.5" cy="7" r="1" fill="currentColor" />
      <circle cx="13.5" cy="7" r="1" fill="currentColor" />
      <path d="M12 11 L12 18 M8 13 L16 13 M9 18 L12 15 L15 18" stroke="currentColor" strokeWidth="1.5" fill="none" />
    </>
  ),
  Orc: (
    <>
      <circle cx="12" cy="12" r="8" fill="currentColor" opacity="0.7" />
      <path d="M7 16 L5 20 M17 16 L19 20" stroke="currentColor" strokeWidth="2" />
      <circle cx="9" cy="10" r="1.5" fill="#000" />
      <circle cx="15" cy="10" r="1.5" fill="#000" />
      <path d="M8 16 L10 14 M16 16 L14 14" stroke="#fff" strokeWidth="1.5" />
    </>
  ),
  Troll: (
    <>
      <ellipse cx="12" cy="14" rx="9" ry="7" fill="currentColor" opacity="0.7" />
      <circle cx="12" cy="7" r="4" fill="currentColor" />
      <circle cx="10" cy="7" r="1" fill="#000" />
      <circle cx="14" cy="7" r="1" fill="#000" />
      <path d="M9 18 L7 22 M15 18 L17 22" stroke="currentColor" strokeWidth="2.5" />
    </>
  ),
  Dragonnet: (
    <>
      <path d="M4 16 Q8 8 12 12 Q16 8 20 16" fill="none" stroke="currentColor" strokeWidth="2" />
      <circle cx="12" cy="10" r="4" fill="currentColor" />
      <path d="M8 8 L5 4 M16 8 L19 4" stroke="currentColor" strokeWidth="1.5" />
      <circle cx="10.5" cy="10" r="1" fill="#000" />
      <circle cx="13.5" cy="10" r="1" fill="#000" />
      <path d="M10 14 L12 16 L14 14" stroke="currentColor" strokeWidth="1" fill="none" />
    </>
  ),
  Dragon: (
    <>
      <path d="M2 18 Q6 6 12 10 Q18 6 22 18" fill="none" stroke="currentColor" strokeWidth="2.5" />
      <path d="M4 10 L2 4 L8 8 Z M20 10 L22 4 L16 8 Z" fill="currentColor" />
      <circle cx="12" cy="9" r="5" fill="currentColor" />
      <circle cx="10" cy="9" r="1.2" fill="#ff0" />
      <circle cx="14" cy="9" r="1.2" fill="#ff0" />
      <path d="M9 13 L12 16 L15 13" stroke="#f00" strokeWidth="1.5" fill="none" />
    </>
  ),
}

export function Icon({ nom, size = 48, className = '' }) {
  const content = paths[nom] || paths['Gobelin']
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      className={className}
      style={{ color: 'var(--icon-color, #c9a86a)' }}
    >
      {content}
    </svg>
  )
}
