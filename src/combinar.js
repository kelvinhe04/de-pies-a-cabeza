// Reglas para armar outfits: que va con que, y cuanto cuesta.
import { PRENDAS } from './datos.js';

export const ZONAS = ['arriba', 'abajo', 'zapatos'];
// colores fuertes, por familia: dos verdes cuentan como uno
const FUERTES = { terracota: 'calido', coral: 'calido', rosada: 'rosado', vino: 'vino', verde: 'verde', oliva: 'verde', esmeralda: 'verde' };

export function pieza(g, zona, clave) {
  const corte = clave.indexOf('-');
  const p = PRENDAS[g][zona].find((x) => x.id === clave.slice(0, corte));
  const color = clave.slice(corte + 1);
  return p && p.colores[color] ? { p, color, clave } : null;
}

export function sirve(g, [a, b, z]) {
  const A = pieza(g, 'arriba', a), B = pieza(g, 'abajo', b), Z = pieza(g, 'zapatos', z);
  if (!A || !B || !Z) return false;
  if (A.p.solo && !A.p.solo.includes(B.p.id)) return false;
  if (A.p.calza && !A.p.calza.includes(Z.p.id)) return false;
  if (A.p.id === 'traje' && B.p.id === 'pantraje' && A.color !== B.color) return false;
  if (B.p.piernas && !Z.p.conShort) return false;
  return !Z.p.evita?.includes(B.p.id);
}

/** Una sola familia de color fuerte por outfit. */
export function armoniza(look) {
  const f = new Set(look.map((c) => FUERTES[c.slice(c.indexOf('-') + 1)]).filter(Boolean));
  return f.size < 2;
}

const claves = (g, zona) => PRENDAS[g][zona].flatMap((p) => Object.keys(p.colores).map((c) => `${p.id}-${c}`));

const memoria = {};
export function todas(g) {
  return (memoria[g] ??= claves(g, 'arriba').flatMap((a) => claves(g, 'abajo').flatMap((b) => claves(g, 'zapatos').map((z) => [a, b, z])))
    .filter((l) => sirve(g, l) && armoniza(l)));
}

/** Cambia una zona y, si lo demas ya no combina, lo reemplaza por lo mas parecido que si. */
export function cambiar(g, look, zona, clave) {
  const i = ZONAS.indexOf(zona);
  const nuevo = look.with(i, clave);
  if (sirve(g, nuevo)) return { look: nuevo, cambios: [] };
  const id = (c) => c.slice(0, c.indexOf('-'));
  let mejor = null, puntos = -1;
  for (const a of i === 0 ? [clave] : [look[0], ...claves(g, 'arriba')]) {
    for (const b of i === 1 ? [clave] : [look[1], ...claves(g, 'abajo')]) {
      for (const z of i === 2 ? [clave] : [look[2], ...claves(g, 'zapatos')]) {
        const l = [a, b, z];
        if (!sirve(g, l)) continue;
        const n = l.reduce((s, c, k) => s + (c === look[k] ? 4 : id(c) === id(look[k]) ? 3 : 0), 0) + (armoniza(l) ? 1 : 0) + (incluido(l) ? .5 : 0);
        if (n > puntos) { mejor = l; puntos = n; }
      }
    }
  }
  return { look: mejor, cambios: ZONAS.filter((_, k) => k !== i && mejor[k] !== look[k]) };
}

/** Outfits con una prenda fija, lo mas distintos posible entre si. */
export function vueltas(g, zona, clave, n = 6) {
  const i = ZONAS.indexOf(zona), [j, k] = [0, 1, 2].filter((x) => x !== i);
  const id = (c) => c.slice(0, c.indexOf('-'));
  const L = todas(g).filter((l) => l[i] === clave), sale = [];
  while (sale.length < n && L.length) {
    let mejor = 0, menos = Infinity;
    L.forEach((l, x) => {
      const r = sale.reduce((s, o) => s + (id(o[j]) === id(l[j]) ? 3 : 0) + (o[j] === l[j] ? 2 : 0) + (id(o[k]) === id(l[k]) ? 2 : 0) + (o[k] === l[k] ? 1 : 0), 0);
      if (r < menos) { menos = r; mejor = x; }
    });
    sale.push(L.splice(mejor, 1)[0]);
  }
  return sale;
}

export const incluido = (look) => look[0].startsWith('traje-') && look[1].startsWith('pantraje-');

/** Precio mas bajo de una prenda: primero en su color, si no en otro. */
export function desde(p, color) {
  const con = p.tiendas.filter((t) => t.p);
  const igual = con.filter((t) => t.c.includes(color));
  const lista = igual.length ? igual : con;
  return lista.length ? Math.min(...lista.map((t) => t.p)) : null;
}

export function total(g, look) {
  let suma = 0; const faltan = [], otros = [];
  ZONAS.forEach((zona, i) => {
    if (zona === 'abajo' && incluido(look)) return;
    const { p, color } = pieza(g, zona, look[i]);
    const d = desde(p, color);
    if (d == null) faltan.push(p.nombre.toLowerCase());
    else {
      suma += d;
      if (!p.tiendas.some((t) => t.p && t.c.includes(color))) otros.push(p.nombre.toLowerCase());
    }
    if (p.extra) suma += p.extra[1].p;
  });
  return { suma, faltan, otros };
}
