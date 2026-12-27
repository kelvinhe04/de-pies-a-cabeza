import { PRENDAS, OCASIONES, TIENDAS, REVISADO } from './datos.js';
import { ZONAS, pieza, sirve, cambiar, vueltas, todas, incluido, total } from './combinar.js';
import { figura, vestir, nombre, describe } from './figura.js';

const $ = (s, d = document) => d.querySelector(s);
const $$ = (s, d = document) => [...d.querySelectorAll(s)];
const dinero = (n) => `$${n.toFixed(2)}`;
const lista = (a) => (a.length > 1 ? `${a.slice(0, -1).join(', ')} y ${a.at(-1)}` : a[0]);

// ---------- estado ----------
const estado = { g: 'h', look: OCASIONES[0].h };
const vuelta = { h: ['arriba', 'guayabera-blanca'], m: ['abajo', 'falda-champan'] };

function leerEnlace() {
  const [g, ...look] = decodeURIComponent(location.hash.slice(1)).split('/');
  if (!PRENDAS[g] || look.length !== 3 || !sirve(g, look)) return false;
  Object.assign(estado, { g, look });
  return true;
}
const enlace = () => `#${estado.g}/${estado.look.join('/')}`;
const ocasionDe = (g, look) => OCASIONES.find((o) => o[g]?.join() === look.join());

function poner(g, look, aviso = '') {
  const otra = g !== estado.g;
  Object.assign(estado, { g, look });
  history.replaceState(null, '', enlace());
  pintarProbador();
  if (otra) pintarVueltas();
  avisar(aviso);
}

/** En telefono las listas son filas que se deslizan: deja a la vista lo elegido. */
function aLaVista(boton, fila) {
  if (boton && fila.scrollWidth > fila.clientWidth) fila.scrollLeft += boton.getBoundingClientRect().left - fila.getBoundingClientRect().left - 60;
}

let reloj;
function avisar(texto) {
  const el = $('.aviso');
  clearTimeout(reloj);
  el.textContent = '';
  void el.offsetWidth; // reinicia la animacion si ya habia un aviso
  el.textContent = texto;
  if (texto) reloj = setTimeout(() => { el.textContent = ''; }, 5000);
}

// ---------- probador ----------
const fila = (t, color) => {
  const nota = t.p && color && !t.c.includes(color) ? '<i>en otro color</i>' : '';
  return `<li><a href="${t.u}" target="_blank" rel="noopener"><b>${t.t}</b><span>${t.n} ${nota}</span>${t.p ? `<strong>${dinero(t.p)}</strong>` : '<em>Ver tienda</em>'}</a></li>`;
};

function pintarProbador() {
  const { g, look } = estado;
  $$('[data-g]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.g === g));
  const actual = ocasionDe(g, look);
  $('.lista').innerHTML = OCASIONES.filter((o) => o[g]).map((o) => `<li><button type="button" data-ocasion="${o.id}" aria-pressed="${o === actual}">${o.nombre}</button></li>`).join('');

  aLaVista($('.lista [aria-pressed="true"]'), $('.lista'));

  let persona = $('.puesto .figura');
  if (!persona) {
    $('.puesto').innerHTML = figura(g, look, false);
    persona = $('.puesto .figura');
  } else vestir(persona, g, look);

  $('.flechas').innerHTML = ZONAS.map((z) => {
    const que = { arriba: 'lo de arriba', abajo: 'lo de abajo', zapatos: 'los zapatos' }[z];
    return `<div data-zona="${z}"><button type="button" data-paso="-1" aria-label="Cambiar ${que}: anterior">${flecha(-1)}</button><button type="button" data-paso="1" aria-label="Cambiar ${que}: siguiente">${flecha(1)}</button></div>`;
  }).join('');

  $('.piezas').innerHTML = ZONAS.map((zona, i) => {
    const { p, color } = pieza(g, zona, look[i]);
    const colores = Object.entries(p.colores);
    const viene = zona === 'abajo' && incluido(look);
    const tiendas = [...p.tiendas].sort((a, b) => orden(a, color) - orden(b, color));
    return `<section class="pieza" data-zona="${zona}">
      <div class="titulo"><h2>${p.nombre}</h2>
        <div class="colores" role="group" aria-label="Color">${colores.map(([c, [n, hex]]) => `<button type="button" data-color="${c}" aria-pressed="${c === color}" title="${n}" style="--c:${hex}"><span class="oculto">${n}</span></button>`).join('')}<span class="cual">${p.colores[color][0]}</span></div>
      </div>
      ${viene ? '<p class="viene">Ya viene con el traje.</p>' : `<ul>${tiendas.slice(0, 3).map((t) => fila(t, color)).join('')}${p.extra ? fila({ ...p.extra[1], n: `${p.extra[0]}: ${p.extra[1].n}` }) : ''}</ul>`}
    </section>`;
  }).join('');

  const { suma, faltan, otros } = total(g, look);
  const detalle = [faltan.length && `Sin contar ${lista(faltan)}.`, otros.length && `Con ${lista(otros)} en otro color.`].filter(Boolean).join(' ');
  $('.total').innerHTML = `<span>${actual ? actual.nota : 'Combinación tuya.'}</span><b>Completo desde ${dinero(suma)}</b>${detalle ? `<small>${detalle}</small>` : ''}`;
  requestAnimationFrame(coser);
}
const orden = (t, color) => (t.p ? (t.c.includes(color) ? 0 : 2000) + t.p : 1000);
const flecha = (d) => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d < 0 ? 'M15 5l-7 7 7 7' : 'M9 5l7 7-7 7'}"/></svg>`;

const ARTICULO = { arriba: 'lo de arriba', abajo: 'lo de abajo', zapatos: 'los zapatos' };
function mover(zona, clave) {
  const { g, look } = estado;
  const r = cambiar(g, look, zona, clave);
  const aviso = r.cambios.length ? `También cambió ${lista(r.cambios.map((z) => ARTICULO[z]))}, para que combine.` : '';
  poner(g, r.look, aviso);
}
function paso(zona, d) {
  const { g, look } = estado, i = ZONAS.indexOf(zona), P = PRENDAS[g][zona];
  const p = P[(P.findIndex((x) => x.id === pieza(g, zona, look[i]).p.id) + d + P.length) % P.length];
  mover(zona, `${p.id}-${Object.keys(p.colores)[0]}`);
}

// la puntada roja une cada zona del cuerpo con su ficha
function coser() {
  const svg = $('.puntada'), caja = $('.probador').getBoundingClientRect();
  if (getComputedStyle(svg).display === 'none') return;
  const cinta = $('.cinta').getBoundingClientRect(), per = $('.persona').getBoundingClientRect();
  svg.setAttribute('viewBox', `0 0 ${caja.width} ${caja.height}`);
  svg.innerHTML = $$('.pieza').map((el) => {
    const alto = { arriba: .27, abajo: .57, zapatos: .935 }[el.dataset.zona];
    const r = $('h2', el).getBoundingClientRect();
    const x0 = cinta.right - caja.left, y0 = per.top - caja.top + per.height * alto;
    const x1 = r.left - caja.left - 12, y1 = r.top - caja.top + r.height / 2, m = x0 + (x1 - x0) * .5;
    return `<path d="M${x0} ${y0} C${m} ${y0} ${m} ${y1} ${x1} ${y1}"/><circle cx="${x0}" cy="${y0}" r="4"/>`;
  }).join('');
}

function pintarCinta() {
  $('.cinta').innerHTML = Array.from({ length: 17 }, (_, i) => `<span style="bottom:${(((i + 1) * 10) / 176) * 100}%">${(i + 1) * 10}</span>`).join('');
}

// ---------- ocasiones ----------
let ver = 'todos';
function pintarOcasiones() {
  $$('[data-ver]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.ver === ver));
  $('.escenas').innerHTML = OCASIONES.filter((o) => ver === 'todos' || o[ver]).map((o) => {
    const quienes = ['h', 'm'].filter((g) => o[g] && (ver === 'todos' || ver === g));
    return `<article class="escena"><div class="gente">${quienes.map((g) => `<button type="button" class="probar" data-look="${g}/${o[g].join('/')}">${figura(g, o[g])}<span class="oculto">Probar</span></button>`).join('')}</div><h3>${o.nombre}</h3><p>${o.nota}</p></article>`;
  }).join('');
}

// ---------- una prenda, varias vueltas ----------
function pintarVueltas() {
  const { g } = estado, [zona, clave] = vuelta[g], i = ZONAS.indexOf(zona);
  const elegida = pieza(g, zona, clave);
  $('#cuantas').textContent = `Con las prendas de ${g === 'h' ? 'hombre' : 'mujer'} de esta página salen ${todas(g).length.toLocaleString('es-PA')} outfits completos. La regla: un solo color fuerte a la vez.`;
  $('.percha').innerHTML = ZONAS.map((z) => `<div>${PRENDAS[g][z].map((p) => {
    const c = p.id === elegida.p.id && z === zona ? elegida.color : Object.keys(p.colores)[0];
    return `<button type="button" data-prenda="${z}/${p.id}-${c}" aria-pressed="${z === zona && p.id === elegida.p.id}">${p.nombre}</button>`;
  }).join('')}</div>`).join('');
  const puesta = $('.percha [aria-pressed="true"]');
  aLaVista(puesta, puesta.parentElement);
  $('.fila').innerHTML = vueltas(g, zona, clave).map((l) => {
    const otras = describe(g, l).filter((_, k) => k !== i);
    return `<button type="button" class="probar" data-look="${g}/${l.join('/')}">${figura(g, l)}<span class="con">Con ${lista(otras)}</span></button>`;
  }).join('');
}

// ---------- tiendas ----------
$('#revisado').textContent = REVISADO;
$('.directorio').innerHTML = TIENDAS.map((t) => `<li><a href="${t.u}" target="_blank" rel="noopener">${t.t}</a><p>${t.para}</p><p class="donde">${t.donde ? `${t.donde}. ` : ''}${t.compra}.</p></li>`).join('');

// ---------- eventos ----------
document.addEventListener('click', async (e) => {
  const b = e.target.closest('button');
  if (!b) return;
  const d = b.dataset;
  if (d.g) {
    const o = ocasionDe(estado.g, estado.look);
    poner(d.g, o?.[d.g] ?? OCASIONES[0][d.g]);
  } else if (d.ocasion) {
    poner(estado.g, OCASIONES.find((o) => o.id === d.ocasion)[estado.g]);
    $('.lista [aria-pressed="true"]').focus({ preventScroll: true });
  } else if (d.paso) {
    const zona = b.parentElement.dataset.zona;
    paso(zona, +d.paso);
    $(`.flechas [data-zona="${zona}"] [data-paso="${d.paso}"]`).focus({ preventScroll: true });
  } else if (d.color) {
    const zona = b.closest('.pieza').dataset.zona, i = ZONAS.indexOf(zona);
    mover(zona, `${pieza(estado.g, zona, estado.look[i]).p.id}-${d.color}`);
    $(`.pieza[data-zona="${zona}"] [data-color="${d.color}"]`).focus({ preventScroll: true });
  } else if (d.ver) { ver = d.ver; pintarOcasiones(); }
  else if (d.look) {
    const [g, ...look] = d.look.split('/');
    poner(g, look);
    $('#probador').scrollIntoView();
  } else if (d.prenda) {
    const [zona, clave] = d.prenda.split('/');
    vuelta[estado.g] = [zona, clave];
    pintarVueltas();
    $('.percha [aria-pressed="true"]').focus({ preventScroll: true });
  } else if (b.id === 'sorpresa') {
    const L = todas(estado.g).filter((l) => l.every((c, i) => c !== estado.look[i]));
    poner(estado.g, L[Math.floor(Math.random() * L.length)]);
  } else if (b.id === 'copiar') {
    try {
      await navigator.clipboard.writeText(new URL(enlace(), location.href).href);
      avisar('Enlace copiado. Abre este mismo outfit.');
    } catch { history.replaceState(null, '', enlace()); avisar('No se pudo copiar. El enlace está en la barra de direcciones.'); }
  }
});

// deslizar sobre la persona cambia la prenda de esa altura
let toque = null;
$('.puesto').addEventListener('pointerdown', (e) => { toque = [e.clientX, e.clientY]; });
$('.puesto').addEventListener('pointerup', (e) => {
  if (!toque) return;
  const dx = e.clientX - toque[0], dy = e.clientY - toque[1]; toque = null;
  if (Math.abs(dx) < 36 || Math.abs(dx) < Math.abs(dy) * 1.4) return;
  const r = $('.puesto').getBoundingClientRect(), y = (e.clientY - r.top) / r.height;
  paso(y < .42 ? 'arriba' : y < .86 ? 'abajo' : 'zapatos', dx < 0 ? 1 : -1);
});
addEventListener('hashchange', () => { if (leerEnlace()) { pintarProbador(); pintarVueltas(); $('#probador').scrollIntoView(); } });
new ResizeObserver(coser).observe($('.probador'));
document.fonts.ready.then(() => { coser(); aLaVista($('.lista [aria-pressed="true"]'), $('.lista')); });

leerEnlace();
pintarCinta();
pintarProbador();
pintarOcasiones();
pintarVueltas();
