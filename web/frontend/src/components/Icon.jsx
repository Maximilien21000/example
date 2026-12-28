import React from 'react'

// ─── Pixel Art Icon System ───
// Sprites 16×16 defined as character grids, rendered as SVG rectangles.
// Palette:
// . transparent | K contour | W blanc | G gris | D gris foncé
// R rouge | r rouge clair | B bleu | b bleu clair | C cyan | c cyan clair
// Y jaune/or | y jaune clair | O orange | N violet | n violet clair
// M gris moyen | T marron | t marron clair | S blanc cassé | A gris clair
// V vert | v vert clair | E vert foncé | P orange foncé

const PALETTE = {
  '.': null,
  K: '#1a1a2e', W: '#ffffff', G: '#bdc3c7', D: '#34495e',
  R: '#c0392b', r: '#e74c3c', B: '#2980b9', b: '#3498db',
  C: '#16a085', c: '#48c9b0', Y: '#f39c12', y: '#f1c40f',
  O: '#e67e22', N: '#8e44ad', n: '#9b59b6', M: '#7f8c8d',
  T: '#795548', t: '#a1887f', S: '#ecf0f1', A: '#95a5a6',
  V: '#27ae60', v: '#2ecc71', E: '#1e8449', P: '#d35400',
}

const SPRITES = {
  Guerrier: [
    '................',
    '.......KK.......',
    '......KWWK......',
    '......KWAK......',
    '.....KKWWKK.....',
    '....KYYYYYYK....',
    '...KYyyyyyyYK...',
    '...KYyYYYYyYK...',
    '...KYyYKKYyYK...',
    '...KYyYKKYyYK...',
    '...KYyYYYYyYK...',
    '....KYyyyyYK....',
    '.....KYYYYK.....',
    '......KTTK......',
    '.....KTTTTK.....',
    '................',
  ],
  Voyou: [
    '................',
    '..KK........KK..',
    '.KGGK......KGGK.',
    '.KGAK......KAGK.',
    '..KGAK....KAGK..',
    '...KGAK..KAGK...',
    '....KGAKKAGK....',
    '.....KGAAGK.....',
    '.....KGAAGK.....',
    '....KGAKKAGK....',
    '...KGAK..KAGK...',
    '..KGAK....KAGK..',
    '.KGAK......KAGK.',
    '.KKK........KKK.',
    '................',
    '................',
  ],
  Prêtre: [
    '................',
    '.......KK.......',
    '......KYYK......',
    '......KYYK......',
    '..KKKKKYYKKKKK..',
    '..KYYYYYYYYYYK..',
    '..KKKKKYYKKKKK..',
    '......KYYK......',
    '......KYYK......',
    '......KYYK......',
    '......KYYK......',
    '......KYYK......',
    '......KYYK......',
    '.....KTTTTK.....',
    '....KTTTTTTK....',
    '................',
  ],
  Mage: [
    '................',
    '......KKKK......',
    '.....KbbbbK.....',
    '....KbccccbK....',
    '....KbccccbK....',
    '.....KbbbbK.....',
    '......KTTK......',
    '......KTTK......',
    '......KTTK......',
    '......KTTK......',
    '......KTTK......',
    '......KTTK......',
    '......KTTK......',
    '.....KTTTTK.....',
    '....KTTTTTTK....',
    '................',
  ],
  Chaman: [
    '................',
    '.......KK.......',
    '......KNNK......',
    '.....KNnNK......',
    '....KKNnNKK.....',
    '...KNNnnNNK.....',
    '...KNnNNNnK.....',
    '....KNNNNK......',
    '.....KNNK.......',
    '......KTK.......',
    '......KTK.......',
    '......KTK.......',
    '......KTK.......',
    '.....KTTTK......',
    '....KTTTTTK.....',
    '................',
  ],
  Marchand: [
    '................',
    '.....KKKKKK.....',
    '....KYYYYYYK....',
    '...KYyyyyyyYK...',
    '...KYyYYYYyYK...',
    '...KYyYKKYyYK...',
    '...KYyYKKYyYK...',
    '...KYyYYYYyYK...',
    '...KYyyyyyyYK...',
    '....KYYYYYYK....',
    '.....KKKKKK.....',
    '................',
    '................',
    '................',
    '................',
    '................',
  ],
  Artisan: [
    '................',
    '.....KKKKKK.....',
    '....KMMMMMMK....',
    '...KMMMMMMMMK...',
    '...KMKKKKKKMK...',
    '...KMTTTTTTMK...',
    '...KMTKTTKTMK...',
    '...KMTKTTKTMK...',
    '...KMTKTTKTMK...',
    '...KMTTTTTTMK...',
    '...KMKKKKKKMK...',
    '...KMMMMMMMMK...',
    '....KMMMMMMK....',
    '.....KKKKKK.....',
    '................',
    '................',
  ],
  Gobelin: [
    '................',
    '..KK........KK..',
    '.KVVK......KVVK.',
    '.KVeVK....KVeVK.',
    '..KVeVKKKKVeVK..',
    '...KVVVVVVVVK...',
    '..KVVVVVVVVVVK..',
    '..KVVKVVVVKVVK..',
    '..KVVKVVVVKVVK..',
    '..KVVVVVVVVVVK..',
    '..KVKKVVVVKKVK..',
    '...KVKVVVVKVK...',
    '....KKVVVVKK....',
    '......KKKK......',
    '................',
    '................',
  ],
  'Loup géant': [
    '................',
    '..KK........KK..',
    '.KMMK......KMMK.',
    '.KMGMK....KMGMK.',
    '..KMGMKKKKMGMK..',
    '...KMMMMMMMMK...',
    '..KMMMMMMMMMMK..',
    '..KMMKMMMMKMMK..',
    '..KMMKMMMMKMMK..',
    '..KMMMMMMMMMMK..',
    '..KMMKKMMKKMMK..',
    '...KMMKMMKMMK...',
    '....KKMMMMKK....',
    '......KKKK......',
    '................',
    '................',
  ],
  Squelette: [
    '................',
    '.....KKKKKK.....',
    '....KWWWWWWK....',
    '...KWWWWWWWWK...',
    '...KWKKWWKKWK...',
    '...KWKKWWKKWK...',
    '...KWWWWWWWWK...',
    '....KWWKKWWK....',
    '.....KWWWWK.....',
    '......KWWK......',
    '.....KWWWWK.....',
    '....KWKWWKWK....',
    '....KWKWWKWK....',
    '.....KKKKKK.....',
    '................',
    '................',
  ],
  Orc: [
    '................',
    '..KK........KK..',
    '.KVVK......KVVK.',
    '.KVeVK....KVeVK.',
    '..KVeVKKKKVeVK..',
    '...KVVVVVVVVK...',
    '..KVVVVVVVVVVK..',
    '..KVVKVVVVKVVK..',
    '..KVVKVVVVKVVK..',
    '..KVVVVVVVVVVK..',
    '..KVWKKVVKKWVK..',
    '...KVKWVVVKWVK..',
    '....KKVVVVKK....',
    '......KKKK......',
    '................',
    '................',
  ],
  Troll: [
    '................',
    '....KKKKKKKK....',
    '...KTTTTTTTTK...',
    '..KTTTTTTTTTTK..',
    '..KTTKTTTTKTTK..',
    '..KTTKTTTTKTTK..',
    '..KTTTTTTTTTTK..',
    '..KTTTKKKKTTTK..',
    '..KTWKKTTKKWTTK.',
    '..KTTKTTTTKTTK..',
    '...KTTTTTTTTK...',
    '....KTTTTTTK....',
    '.....KKKKKK.....',
    '................',
    '................',
    '................',
  ],
  Dragonnet: [
    '................',
    '..KK........KK..',
    '.KVVK......KVVK.',
    '.KvVK......KvVK.',
    '..KvVKKKKKKvVK..',
    '...KVVVVVVVVK...',
    '..KVVVVVVVVVVK..',
    '..KVyKVVVVKyVK..',
    '..KVyKVVVVKyVK..',
    '..KVVVVVVVVVVK..',
    '..KVVRKKKKRRVK..',
    '...KVKRRRRKVK...',
    '....KKRRRRKK....',
    '......KKKK......',
    '................',
    '................',
  ],
  Dragon: [
    '................',
    '.KKK........KKK.',
    'KRRRK......KRRRK',
    'KrRRK......KRRrK',
    '.KrRKKKKKKKKrRK.',
    '..KRRRRRRRRRRK..',
    '.KRRRRRRRRRRRRK.',
    '.KRRyKRRRRKyRRK.',
    '.KRRyKRRRRKyRRK.',
    '.KRRRRRRRRRRRRK.',
    '.KRRWKKKKKKWRRK.',
    '..KRKWWRRRWWRK..',
    '...KKRRRRRRKK...',
    '.....KKKKKK.....',
    '................',
    '................',
  ],
}

function Sprite({ grid, size = 48 }) {
  const rows = grid.length
  const cols = grid[0]?.length || 0
  const pixels = []
  for (let y = 0; y < rows; y++) {
    for (let x = 0; x < cols; x++) {
      const ch = grid[y][x]
      const color = PALETTE[ch]
      if (color) {
        pixels.push(
          <rect key={`${x}-${y}`} x={x} y={y} width="1" height="1" fill={color} />
        )
      }
    }
  }
  return (
    <svg
      width={size}
      height={size}
      viewBox={`0 0 ${cols} ${rows}`}
      style={{ imageRendering: 'pixelated' }}
    >
      {pixels}
    </svg>
  )
}

export function Icon({ nom, size = 48, className = '' }) {
  const grid = SPRITES[nom] || SPRITES['Gobelin']
  return (
    <span className={className} style={{ display: 'inline-flex' }}>
      <Sprite grid={grid} size={size} />
    </span>
  )
}
