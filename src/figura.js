// Una persona vestida: tres capas transparentes apiladas (zapatos, abajo, arriba).
import { pieza } from './combinar.js';

const X0 = 180, Y0 = 90, AN = 540, AL = 1650, CINTURA = 740;
const pc = (n) => `${n.toFixed(2)}%`;

export const nombre = ({ p, color }) => {
  const c = p.colores[color][0].toLowerCase().replace(/^(blanc|negr|rosad|dorad|platead)a$/, '$1o');
  return Object.keys(p.colores).length > 1 ? `${p.nombre} en ${c}` : p.nombre;
};
export const describe = (g, look) => ['arriba', 'abajo', 'zapatos'].map((z, i) => nombre(pieza(g, z, look[i])).toLowerCase());

/** Datos para dibujar cada capa: imagen, recorte bajo el torso y estiron hasta el zapato. */
export function capas(g, look) {
  const A = pieza(g, 'arriba', look[0]), B = pieza(g, 'abajo', look[1]), Z = pieza(g, 'zapatos', look[2]);
  const ruta = (c) => `./capas/${g}/${c}.webp`;
  let corte = 'none';
  if (A.p.basta) {
    const pts = A.p.basta.map(([x, y]) => [((x - X0) / AN) * 100, ((y - Y0) / AL) * 100]);
    corte = `polygon(0 ${pc(pts[0][1])}, ${pts.map(([x, y]) => `${pc(x)} ${pc(y)}`).join(', ')}, 100% ${pc(pts.at(-1)[1])}, 100% 100%, 0 100%)`;
  }
  const k = B.p.ruedo && Z.p.pide > B.p.ruedo ? (Z.p.pide - CINTURA) / (B.p.ruedo - CINTURA) : 1;
  return [
    { zona: 'zapatos', src: ruta(look[2] + (B.p.piernas ? '-p' : '')), corte: 'none', k: 1 },
    { zona: 'abajo', src: ruta(look[1]), corte, k },
    { zona: 'arriba', src: ruta(look[0]), corte: 'none', k: 1 },
  ];
}

const capa = ({ zona, src, corte, k }, perezosa) => `<span class="capa" data-zona="${zona}"><span class="corte" style="clip-path:${corte}"><img src="${src}" alt="" width="540" height="1650" ${perezosa ? 'loading="lazy"' : ''} decoding="async" style="transform:scaleY(${k.toFixed(4)})"></span></span>`;

export const figura = (g, look, perezosa = true) => `<span class="figura${perezosa ? ' espera' : ''}" role="img" aria-label="${g === 'h' ? 'Hombre' : 'Mujer'} con ${describe(g, look).join(', ')}">${capas(g, look).map((c) => capa(c, perezosa)).join('')}</span>`;

/** Las figuras de la lista aparecen cuando ya cargaron sus tres capas, no por partes. */
const llego = (e) => {
  const f = e.target.closest?.('.figura.espera');
  if (f && [...f.querySelectorAll('img')].every((i) => i.complete)) f.classList.remove('espera');
};
document.addEventListener('load', llego, true);
document.addEventListener('error', llego, true);

const quieto = matchMedia('(prefers-reduced-motion: reduce)');

/** Cambia solo las capas que cambiaron: la prenda nueva sube tapando a la anterior. */
export async function vestir(el, g, look) {
  el.setAttribute('aria-label', `${g === 'h' ? 'Hombre' : 'Mujer'} con ${describe(g, look).join(', ')}`);
  const turno = (el._turno = (el._turno ?? 0) + 1);
  const nuevas = capas(g, look).map((c) => {
    const t = document.createElement('template');
    t.innerHTML = capa(c, false);
    return t.content.firstChild;
  });
  await Promise.all(nuevas.map((n) => n.querySelector('img').decode().catch(() => {})));
  if (turno !== el._turno) return;
  for (const n of nuevas) {
    const viejas = [...el.querySelectorAll(`.capa[data-zona="${n.dataset.zona}"]`)];
    const v = viejas.at(-1);
    viejas.slice(0, -1).forEach((x) => x.remove());
    if (v?.innerHTML === n.innerHTML) continue;
    if (!v) { el.append(n); continue; }
    v.after(n);
    if (quieto.matches) { v.remove(); continue; }
    const op = { duration: 420, easing: 'cubic-bezier(.3,.7,.2,1)', fill: 'both' };
    n.animate({ clipPath: ['inset(100% 0 0 0)', 'inset(0 0 0 0)'] }, op);
    v.animate({ clipPath: ['inset(0 0 0 0)', 'inset(0 0 100% 0)'] }, op).finished.then(() => v.remove(), () => v.remove());
  }
}
