// CONFIGURAÇÃO DO CRIADOR — valores iniciais do mundo. Dá pra mudar dentro do jogo também:
// menu circular (3 agachadas) → engrenagem "Ajustes" (só operadores/dono do mundo).
import { world } from "@minecraft/server";

export const PADRAO = {
  // Travesseiro que JÁ estava com o jogador quando ele sai do Criativo:
  //   0 = permitir (continua usando) | 1 = bloquear (fica no inventário, mas não funciona) | 2 = remover
  travesseiroSobrevivencia: 0,
  // Quem pode usar armas, mísseis, domínio e roupas: 0 = todos | 1 = só Criativo | 2 = só operadores
  quemUsa: 0,
  // Quantidade de mísseis da chuva (24 a 72)
  misseis: 48,
  // Duração máxima do domínio, em segundos
  dominioSegundos: 60,
  // Efeitos completos (false = metade das partículas, bom pra celular fraco)
  efeitosCompletos: true,
};

const CHAVE = "njarsenal:config";
export const cfg = { ...PADRAO };

export function carregaConfig() {
  try {
    const t = world.getDynamicProperty(CHAVE);
    if (typeof t === "string") Object.assign(cfg, JSON.parse(t));
  } catch { /* config corrompida: fica no padrão */ }
}
export function salvaConfig(novo) {
  Object.assign(cfg, novo);
  world.setDynamicProperty(CHAVE, JSON.stringify(cfg));
}
