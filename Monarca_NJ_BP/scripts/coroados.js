// Quem está com a coroa agora.
const set = new Set();
export const coroado = (p) => set.has(p.id), coroa = (p, sim) => (sim ? set.add(p.id) : set.delete(p.id));
