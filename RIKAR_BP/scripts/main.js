// RIKAR 0neajx v2.1.0 — Painel de controle da Rika (Scripting API ESTÁVEL)
// @minecraft/server 2.10.0 + @minecraft/server-ui 2.2.0 (estáveis desde a
// 1.26.50 — NÃO precisa de Beta APIs). O painel abre quando o jogador USA a
// Cabeça da Rika (botão direito no PC, toque longo no celular). Pode abrir
// quantas vezes quiser, infinito — só a INVOCAÇÃO tem 20 s de recarga.
// As ações rodam via /function rika/... e eventos da entidade (cheats ON).
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";

const HEAD_ID = "rika:cabeca_rika";
const RIKA_TYPE = "rika:rika";
const SUMMON_COOLDOWN_MS = 20000;

const state = new Map(); // playerId -> { giant, rage, follow, lastSummon }
function st(player) {
    let s = state.get(player.id);
    if (!s) {
        s = { giant: false, rage: false, follow: true, lastSummon: 0 };
        state.set(player.id, s);
    }
    return s;
}

function aliveCount(player) {
    try {
        return player.dimension.getEntities({ type: RIKA_TYPE }).length;
    } catch {
        return 0;
    }
}

function run(player, cmd) {
    player.runCommandAsync(cmd).catch(() => {
        player.sendMessage("§cNão consegui rodar o comando. Liga os cheats (trapacas) nas configurações do mundo e tenta de novo.");
    });
}

function openPanel(player) {
    const s = st(player);
    const alive = aliveCount(player) > 0;
    const body = [
        alive ? "§a● Rika invocada e te protegendo." : "§7○ Rika não invocada.",
        "Modo Gigante: " + (s.giant ? "§aLIGADO" : "§7desligado"),
        "Modo Fúria: " + (s.rage ? "§cLIGADO" : "§7desligado"),
        "Seguir você: " + (s.follow ? "§aSIM" : "§7não — ficando parada"),
        "",
        "Abre quantas vezes quiser — o painel não tem recarga.",
        "Só a invocação tem 20 s de recarga."
    ].join("\n");
    const form = new ActionFormData()
        .title("§5◆ PAINEL DA RIKA ◆")
        .body(body);
    form.button(alive ? "§cDespedir a Rika" : "§5Invocar a Rika");
    form.button(s.follow ? "Rika: FICAR parada" : "Rika: SEGUIR você");
    form.button("§bVoar comigo (montar na Rika)");
    form.button(s.giant ? "Modo Gigante: DESLIGAR" : "Modo Gigante: LIGAR (2.5x)");
    form.button(s.rage ? "Modo Fúria: DESLIGAR" : "Modo Fúria: LIGAR (dano 200)");
    form.button("§dCurar (+20 corações)");
    form.button("§dGrito da Rika");
    form.button("§7Fechar");
    form.show(player).then((res) => {
        if (!res || res.canceled || res.selection === undefined) return;
        handleChoice(player, res.selection);
    }).catch(() => {});
}

function handleChoice(player, sel) {
    const s = st(player);
    const alive = aliveCount(player) > 0;
    switch (sel) {
        case 0: // invocar / despedir
            if (alive) {
                run(player, "function rika/despedir");
            } else {
                const now = Date.now();
                const left = Math.ceil((SUMMON_COOLDOWN_MS - (now - s.lastSummon)) / 1000);
                if (now - s.lastSummon < SUMMON_COOLDOWN_MS) {
                    player.sendMessage("§eA invocação recarrega em " + left + " s. O painel pode abrir de novo quando quiser.");
                    break;
                }
                s.lastSummon = now;
                run(player, "function rika/invocar");
            }
            break;
        case 1: // seguir / ficar
            if (!alive) { player.sendMessage("§eInvoca a Rika primeiro."); break; }
            s.follow = !s.follow;
            run(player, s.follow ? "function rika/seguir" : "function rika/ficar");
            break;
        case 2: // voar comigo
            if (!alive) { player.sendMessage("§eInvoca a Rika primeiro."); break; }
            run(player, "function rika/voar");
            break;
        case 3: // gigante on/off
            if (!alive) { player.sendMessage("§eInvoca a Rika primeiro."); break; }
            s.giant = !s.giant;
            run(player, s.giant ? "function rika/gigante" : "event entity @e[type=rika:rika,c=1] rika:ungiant");
            break;
        case 4: // fúria on/off
            if (!alive) { player.sendMessage("§eInvoca a Rika primeiro."); break; }
            s.rage = !s.rage;
            run(player, s.rage ? "function rika/furia" : "event entity @e[type=rika:rika,c=1] rika:unrage");
            break;
        case 5:
            run(player, "function rika/curar");
            break;
        case 6:
            run(player, "function rika/grito");
            break;
        case 7:
            return;
    }
    // volta ao painel com o estado atualizado (menos ao fechar)
    system.runTimeout(() => openPanel(player), 10);
}

world.afterEvents.itemUse.subscribe((event) => {
    const player = event.source;
    if (!player || !event.itemStack || event.itemStack.typeId !== HEAD_ID) return;
    system.run(() => openPanel(player));
});
