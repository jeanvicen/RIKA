// Voo: uma técnica só para todos os Pecados. Pulo duplo liga e desliga; a velocidade é contínua (sem o "sobe e cai" da levitação).
import { world, InputButton, ButtonState, EntityDamageCause } from "@minecraft/server";
import { tentar, cada, agora, est, jogadores, aviso, ef, podeAgir } from "./base.js";
import { gesto, paraGesto, part, som } from "./efeitos.js";
import { portao } from "./combate.js";

const PAIRA = 0.0335;        // empurrão que anula a gravidade em um tick: é o que segura o corpo parado no ar
const provedores = [];
/** f(p) -> { k: velocidade, corre: velocidade correndo, cor } enquanto o jogador puder voar */
export const daVoo = (f) => provedores.push(f);
const licenca = (p) => { let m; for (const f of provedores) { const v = tentar(() => f(p)); if (v && (!m || v.corre > m.corre)) m = v; } return m; };
export const voando = (p) => !!est(p).voo;
const livre = (p) => ["Creative", "Spectator"].includes(String(tentar(() => p.getGameMode(), "")));
const aperta = (p, b) => tentar(() => p.inputInfo.getButtonState(b) === ButtonState.Pressed, false);

export function decola(p) {
  const s = est(p); if (s.voo || livre(p) || p.getComponent("minecraft:riding") || !podeAgir(p) || !licenca(p)) return false;
  s.voo = { x: 0, y: 0, z: 0, desde: agora() }; tentar(() => p.applyKnockback({ x: 0, z: 0 }, 0.5)); gesto(p, "voo", 0.3, "nj7p_voo");
  som(p.dimension, "mob.bat.takeoff", p.location, 0.7, 0.8); part(p.dimension, "anel", p.location, licenca(p)?.cor ?? "fada", 1, 1.8); aviso(p, "§aVoando §7— pular sobe, agachar desce, pulo duplo pousa"); return true;
}
export function pousa(p) { const s = est(p); if (!s.voo) return; s.voo = undefined; s.semQueda = agora() + 100; ef(p, "slow_falling", 40); paraGesto(p, "nj7p_voo"); }

export function pulou(p) { const s = est(p), t = agora(), d = t - (s.pulo ?? -99); s.pulo = t; if (d > 0 && d <= 8) { s.pulo = -99; if (s.voo) pousa(p); else decola(p); } }
world.afterEvents.playerButtonInput.subscribe(({ player: p, button, newButtonState: b }) => { if (button === InputButton.Jump && b === ButtonState.Pressed) tentar(() => pulou(p)); });

cada(1, () => {
  for (const p of jogadores()) {
    const s = est(p), w = s.voo; if (!w) continue;
    const t = agora() - w.desde, v = t % 5 === 0 || !s.vooLic ? (s.vooLic = licenca(p)) : s.vooLic;
    if (!v || livre(p) || p.getComponent("minecraft:riding") || !podeAgir(p) || (t > 12 && p.isOnGround)) { pousa(p); continue; }
    if (t < 4) continue;                                       // deixa o salto de decolagem respirar
    const m = tentar(() => p.inputInfo.getMovementVector(), { x: 0, y: 0 }), r = p.getRotation(), a = r.y * Math.PI / 180, corre = p.isSprinting && m.y > 0.3, k = corre ? v.corre : v.k;
    const cx = m.x * Math.cos(a) - m.y * Math.sin(a), cz = m.x * Math.sin(a) + m.y * Math.cos(a); w.x += (cx * k - w.x) * 0.22; w.z += (cz * k - w.z) * 0.22;
    let y = aperta(p, InputButton.Jump) || p.isJumping ? 0.45 : aperta(p, InputButton.Sneak) || p.isSneaking ? -0.5 : 0;
    if (!y && corre && Math.abs(r.x) > 14) y = -Math.sin(r.x * Math.PI / 180) * k * 0.55;      // correndo, o voo segue o olhar
    if (!y && Math.hypot(w.x, w.z) < 0.08) y = Math.sin(t * 0.13) * 0.008;                    // parado, respira
    w.y += (y - w.y) * 0.3;
    p.applyKnockback({ x: Math.abs(w.x) < 0.004 ? 0 : w.x, z: Math.abs(w.z) < 0.004 ? 0 : w.z }, PAIRA + w.y);
    if (t % 5 === 0) { part(p.dimension, "folha", { x: p.location.x - w.x, y: p.location.y + 0.7, z: p.location.z - w.z }, v.cor ?? "fada", corre ? 3 : 1, 0.6); if (corre) part(p.dimension, "sobe", p.location, v.cor ?? "fada", 2, 0.5); }
    if (t % 26 === 0) som(p.dimension, "mob.bat.takeoff", p.location, 0.18, 0.55);
  }
});
portao(({ vitima, causa }) => vitima.typeId === "minecraft:player" && (causa === EntityDamageCause.fall || causa === EntityDamageCause.flyIntoWall) && (voando(vitima) || (est(vitima).semQueda ?? 0) > agora()), 1);
world.afterEvents.playerSpawn.subscribe(({ player }) => { est(player).voo = undefined; paraGesto(player, "nj7p_voo"); });
