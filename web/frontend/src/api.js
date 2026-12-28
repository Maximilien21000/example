const API = '/api'

async function request(path, options = {}) {
  const res = await fetch(API + path, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
  return res.json()
}

export const api = {
  etat: () => request('/etat'),
  nouvelleEquipe: (membres) =>
    request('/nouvelle-equipe', { method: 'POST', body: JSON.stringify({ membres }) }),
  combatRapide: () => request('/combat-rapide', { method: 'POST' }),
  action: (action_index, cible_index) =>
    request('/action', { method: 'POST', body: JSON.stringify({ action_index, cible_index }) }),
  donjon: () => request('/donjon', { method: 'POST' }),
  donjonAffronter: () => request('/donjon/affronter', { method: 'POST' }),
  donjonSalle: () => request('/donjon/salle', { method: 'POST' }),
  equiper: (membre_index, objet_nom) =>
    request('/inventaire/equiper', { method: 'POST', body: JSON.stringify({ membre_index, objet_nom }) }),
  utiliser: (membre_index, objet_nom) =>
    request('/inventaire/utiliser', { method: 'POST', body: JSON.stringify({ membre_index, objet_nom }) }),
  rejouer: () => request('/rejouer', { method: 'POST' }),
  fuir: () => request('/fuir', { method: 'POST' }),
  biomeCombat: (biome_id) =>
    request('/biome/combat', { method: 'POST', body: JSON.stringify({ biome_id }) }),
  biomeDonjon: (biome_id) =>
    request('/biome/donjon', { method: 'POST', body: JSON.stringify({ biome_id }) }),
}
