// Planos de câmera: trilhos suaves (Hermite) entre os pontos. Eixos do personagem: x esquerda, y cima, z frente.
// tomada = lista de [tick, x, y, z, olhaX, olhaY, olhaZ]; entre uma tomada e outra há corte seco.
function trilho(len, tomadas) {
  const steps = [];
  for (const [n, K] of tomadas.entries()) {
    const t0 = K[0][0], t1 = n + 1 < tomadas.length ? tomadas[n + 1][0][0] - 1 : len, m = (i, j) => {
      const a = K[Math.max(0, i - 1)], b = K[Math.min(K.length - 1, i + 1)];
      return (b[j] - a[j]) / Math.max(1, b[0] - a[0]);
    };
    let last;
    for (let t = t0; t <= t1; t += 2) {
      let i = 0;
      while (i < K.length - 2 && t > K[i + 1][0]) i++;
      const a = K[i], b = K[Math.min(i + 1, K.length - 1)], h = Math.max(1, b[0] - a[0]), u = Math.min(1, (t - a[0]) / h);
      const v = [1, 2, 3, 4, 5, 6].map((j) => (2 * u ** 3 - 3 * u ** 2 + 1) * a[j] + (u ** 3 - 2 * u ** 2 + u) * h * m(i, j) + (3 * u ** 2 - 2 * u ** 3) * b[j] + (u ** 3 - u ** 2) * h * m(Math.min(i + 1, K.length - 1), j));
      const dx = v[0] - v[3], dz = v[2] - v[5];
      let ry = (Math.atan2(dx, -dz) * 180) / Math.PI;
      if (last !== undefined) ry += Math.round((last - ry) / 360) * 360;  // sem dar a volta por trás
      last = ry;
      steps.push([t, { x: v[0], y: v[1], z: v[2], ry, rx: (Math.atan2(v[1] - v[4], Math.hypot(dx, dz)) * 180) / Math.PI }, t === t0 ? 0 : 0.1]);
    }
  }
  return { len, steps };
}
export const FILMS = {
  // selo das mãos → palmas (36) → trono sobe atrás dele → a câmera abre e mostra o céu inteiro
  trono: trilho(136, [
    [[0, 0.7, 1.15, 1.25, 0, 1.3, 0.2], [18, 0.1, 1.2, 1.05, 0, 1.32, 0.25], [34, -0.45, 1.3, 0.9, 0, 1.38, 0.25]],
    [[36, 1.6, 0.35, 3.4, 0, 1.7, -2], [54, 0.9, 0.4, 4.6, 0, 2.6, -4], [74, -0.6, 0.55, 6.2, 0, 3.8, -4]],
    [[76, -5, 1.4, 7, 0, 3.4, -4], [100, -8, 4.2, 11, 0, 5, -6], [136, -5, 7.5, 17, 0, 7.5, -10]],
  ]),
  // corpo se curva → braços rompem (28) → rugido → ele encara a câmera
  forma: trilho(100, [
    [[0, 0.7, 0.75, 1.7, 0, 1.0, 0], [14, 0.25, 0.8, 1.45, 0, 0.95, 0], [27, -0.2, 0.9, 1.3, 0, 0.95, 0]],
    [[28, 1.9, 0.6, 2.7, 0, 1.2, 0], [40, 0.6, 0.4, 3.8, 0, 1.9, 0], [57, -1.6, 0.5, 4.0, 0, 2.3, 0]],
    [[58, -2.4, 0.5, 3.0, 0, 0.9, 0], [76, -1.2, 1.7, 2.1, 0, 1.45, 0], [100, 0.25, 1.75, 1.9, 0, 1.5, 0]],
  ]),
  // a mão sobe → corte (12) → plano aberto ao longo do rasgo
  corte: trilho(70, [
    [[0, 1.3, 1.1, 1.7, -0.2, 1.7, 0], [11, 0.8, 1.35, 1.35, -0.3, 1.8, 0]],
    [[12, -2.2, 1.0, -2.4, 0, 1.7, 6], [22, -4.5, 2.4, -4.5, 0, 2.4, 12], [44, -10, 7, -6, 0, 3, 26], [70, -13, 10, -4, 0, 3, 34]],
  ]),
  // (centro nos olhos) arco puxado → solta (10) → segue a flecha → explosão ao longe
  // o fogo nasce entre as mãos → puxa o arco → solta (26) → segue a flecha; o plano do impacto é montado na hora (main.js)
  flecha: trilho(190, [
    [[0, 1.5, -0.9, 2.3, 0, -0.3, 0.3], [12, 0.8, -0.6, 1.7, 0, -0.2, 0.3]],
    [[13, -1.5, 0.15, 0.5, 0.1, -0.1, 1.2], [25, -1.1, 0.05, 0.1, 0.1, -0.1, 1.6]],
    [[26, 1.2, 0.1, -1.4, 0, 0, 5], [34, 1.8, 0.7, 4, 0, 0, 24], [48, 3.5, 2.6, 26, 0, 0, 60], [74, 4.5, 4, 48, 0, 0, 90], [190, 6, 6, 52, 0, 0, 100]],
  ]),
  // cabeça cai → mão no rosto → levanta rindo
  // de joelhos, por cima → de perto: a mão cobre o rosto → explode de pé (84), por baixo → gira e fecha no olhar
  despertar: trilho(130, [
    [[0, 1.4, 3.2, 1.6, 0, 0.5, 0], [20, 0.6, 2.3, 2.1, 0, 0.7, 0], [39, 0, 1.3, 2.2, 0, 0.8, 0.1]],
    [[40, 0.8, 0.6, 1.3, 0, 1.0, 0.2], [62, 0.2, 0.8, 1.15, 0, 1.1, 0.2], [83, -0.25, 1.0, 1.0, 0, 1.2, 0.15]],
    [[84, -1.4, 0.25, 2.6, 0, 1.6, 0], [92, -2.8, 0.4, 4.4, 0, 1.9, 0], [108, 1.6, 0.9, 5.0, 0, 1.7, 0]],
    [[109, 1.5, 1.5, 2.6, 0, 1.55, 0], [130, 0.35, 1.68, 1.5, 0, 1.62, 0]],
  ]),
};
