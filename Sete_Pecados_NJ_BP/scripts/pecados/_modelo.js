// MODELO para o próximo Pecado Capital. Passo a passo:
//  1. copie este arquivo para pecados/<nome>/<nome>.js e troque os textos;
//  2. em Sete_Pecados_NJ_tools crie modelos_<nome>.py (modelo 3D e textura) e, em pacote.py, some o item da cabeça,
//     o item de controle, a receita e os acopláveis (copie as linhas do chapéu da Merlin); rode python3 pacote.py;
//  3. importe o arquivo novo em scripts/main.js.
// O núcleo já cuida de: entregar e nunca perder os itens, agachar 2x, painéis, voo, esquiva, dano, prisão, projéteis e efeitos.
import { N, registrar, recarga, recarregar, segundos, aviso, peito } from "../nucleo/base.js";
import { part, som, gesto } from "../nucleo/efeitos.js";
import { mira, fere } from "../nucleo/combate.js";
import { menu } from "../nucleo/painel.js";
// import { daVoo } from "../nucleo/voo.js";       // daVoo((p) => (podeVoar(p) ? { k: 0.7, corre: 1.3, cor: "fogo" } : undefined));

function golpe(p) {
  if (recarga(p, "golpe")) return aviso(p, `§7Recarrega em ${segundos(recarga(p, "golpe"))}s`);
  const { alvo } = mira(p, 16); if (!alvo) return aviso(p, "§7Mire em um inimigo");
  recarregar(p, "golpe", 5); gesto(p, "conjura"); fere(p, alvo, 5); part(p.dimension, "explode", peito(alvo), "fogo", 24, 1.2); som(p.dimension, "random.explode", alvo.location, 0.6, 1.4);
}
const painel = (p) => menu(p, "Novo Pecado", "Escolha um poder.", [{ t: "Golpe", f: () => golpe(p) }]);
registrar({
  id: "novo", nome: "Novo", cor: "fogo", circulo: "relogio", vestes: [N + "peca_da_cabeca"], vesteNome: "§cPeça", vesteLore: ["§7Item permanente"],
  titulo: "§cNovo Pecado", subtitulo: "§7Pecado de ...", controle: { id: N + "arma_sagrada", nome: "§cArma Sagrada", lore: ["§7Usar: ..."] },
  painelControle: painel, painelGeral: painel,
});
