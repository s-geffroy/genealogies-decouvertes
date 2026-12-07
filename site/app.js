// Généalogies des découvertes et des inventions : site statique, lit data/genealogies.json (chemin relatif).
// Tout le texte passe par textContent. Aucun lien n'est déduit : seuls les liens fournis
// sont montrés, avec leur classe de preuve.
"use strict";
(() => {
  const NS = "http://www.w3.org/2000/svg";
  const $ = (id) => document.getElementById(id);
  const PALETTE = ["#2563a8", "#b3366b", "#a87608", "#17805e", "#c2551a", "#6b4ea0", "#1f7f8c", "#7a5a3a"];
  const MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"];
  const EVID = {
    dependance: "dépendance documentée", influence: "influence attestée", anteriorite: "antériorité seule, aucune influence affirmée",
    rapprochement: "rapprochement documenté, sans filiation", contradiction: "contradiction documentée",
  };
  const STRENGTH = { dependance: 3, influence: 3, rapprochement: 2, contradiction: 2, anteriorite: 1 };
  const C = 0.25;                       // décalage de l'échelle log : 3 mois
  const S = { kind: null, data: null, gOf: {}, inG: {}, g: null, sel: null, view: { k: 1, x: 0, y: 0 }, W: 0, H: 0, trail: [] };

  // ---------- utilitaires ----------
  function h(tag, attrs, ...kids) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v === undefined || v === null || v === false) continue;
      if (k === "class") e.className = v;
      else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v === true ? "" : v);
    }
    for (const k of kids.flat()) if (k !== null && k !== undefined && k !== false) e.append(k.nodeType ? k : String(k));
    return e;
  }
  function s(tag, attrs, text) {
    const e = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs || {})) e.setAttribute(k, v);
    if (text !== undefined) e.textContent = text;
    return e;
  }
  const norm = (t) => (t || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  function safeUrl(u) {
    try { const x = new URL(u); return x.protocol === "https:" || x.protocol === "http:" ? x.href : null; } catch { return null; }
  }
  const surname = (a) => (a.length > 2 ? `${last(a[0])} et al.` : a.map(last).join(" et "));
  const who = (m) => m.short || surname(m.authors);
  const ART = { decouverte: "la découverte", invention: "l’invention", service: "le service" };
  const cible = (g) => ART[g.kind] || ART.decouverte;
  function last(n) {
    const p = n.replace(/\(.*?\)/g, "").trim().split(/\s+/);
    return p[p.length - 1];                 // nom d'usage court : Lavoisier, Helmholtz
  }
  function fmtDate(d) {
    if (!d) return "";
    if (d.precision === "day") return `${d.day} ${MONTHS[d.month - 1]} ${d.year}`;
    if (d.precision === "month") return `${MONTHS[d.month - 1]} ${d.year}`;
    const y = d.year < 0 ? `${-d.year} av. J.-C.` : d.year;
    return d.precision === "approx" ? `vers ${y}` : String(y);
  }
  const yearTxt = (d) => (d.precision === "approx" ? "vers " : "") + (d.year < 0 ? `${-d.year} av. J.-C.` : d.year);
  const dec = (d) => d.precision === "day" ? d.year + ((d.month - 1) * 30.4 + d.day) / 365.25
    : d.precision === "month" ? d.year + (d.month - 0.5) / 12 : d.year + 0.5;
  const shortLabel = (t, n = 44) => (t.length > n ? t.slice(0, n - 1).replace(/\s+\S*$/, "") + "…" : t);
  const LINE = 58, GAP = 12;
  // libellé « Auteur année intitulé » : une ligne si possible, sinon la suite de l'intitulé sur une deuxième
  function splitLabel(head, label) {
    if (head.length + 1 + label.length <= LINE) return [label, ""];
    const words = label.split(/\s+/), first = [];
    while (words.length && head.length + 1 + [...first, words[0]].join(" ").length <= LINE) first.push(words.shift());
    if (!first.length) first.push(words.shift());
    return [first.join(" "), shortLabel(words.join(" "), LINE)];
  }

  // ---------- données ----------
  async function load() {
    const get = async (n) => {
      const r = await fetch(`data/${n}.json`, { cache: "no-cache" });
      if (!r.ok) throw new Error(`data/${n}.json : HTTP ${r.status}`);
      return r.json();
    };
    const [manifest, data] = await Promise.all([get("manifest"), get("genealogies")]);
    S.manifest = manifest; S.data = data;
    for (const g of data.genealogies) {
      S.gOf[g.target] = g;
      for (const m of [g.target, ...g.branches.flatMap((b) => b.milestones)]) (S.inG[m] ||= []).push(g);
    }
  }
  const M = (id) => S.data.milestones[id];

  // relation la plus forte entre un jalon et la cible
  function toTarget(g, id) {
    let best = null;
    for (const l of g.links) {
      if (!((l.source === id && l.target === g.target) || (l.target === id && l.source === g.target))) continue;
      if (!best || STRENGTH[l.evidence] > STRENGTH[best.evidence]) best = l;
    }
    return best;
  }
  const markClass = (l) => !l ? "none" : STRENGTH[l.evidence] >= 3 ? "doc" : l.evidence === "anteriorite" ? "prior" : "near";

  // ---------- accueil ----------
  // Signature d'une généalogie : ses familles convergent vers la découverte, sur la même
  // échelle de temps logarithmique que la frise. Dessin tiré des données, rien d'autre.
  const spanOf = (g) => Math.max(20, ...g.branches.flatMap((b) => b.milestones.map((i) => dec(g.target_date) - dec(M(i).date)))) * 1.12;
  function signature(g, w, hgt, sharedSpan) {
    const T = dec(g.target_date), bands = g.branches.filter((b) => b.milestones.length);
    const span = sharedSpan || spanOf(g), lmax = Math.log(span + C), lmin = Math.log(C);
    const pad = 5, L = 5, tx = w - 5, xEnd = tx - 26, ty = hgt / 2;
    const x = (d) => xEnd - ((Math.log(Math.max(0.02, T - d) + C) - lmin) / (lmax - lmin)) * (xEnd - L);
    const fict = g.status === "fictif";
    const svg = s("svg", { viewBox: `0 0 ${w} ${hgt}`, width: w, height: hgt, class: "sig", "aria-hidden": "true", focusable: "false" });
    bands.forEach((b, i) => {
      const y = bands.length === 1 ? ty : pad + (i * (hgt - 2 * pad)) / (bands.length - 1);
      const col = fict ? "#9aa3ad" : PALETTE[g.branches.indexOf(b) % PALETTE.length];
      const x0 = Math.max(L, Math.min(...b.milestones.map((id) => x(dec(M(id).date)))) - 5);   // la famille commence à son premier travail
      svg.append(s("path", { d: `M${x0},${y} H${xEnd} C${xEnd + (tx - xEnd) * 0.75},${y} ${xEnd + (tx - xEnd) * 0.35},${ty} ${tx},${ty}`,
        fill: "none", stroke: col, "stroke-width": 1.4 }));
      for (const id of b.milestones) {
        svg.append(s("circle", { cx: x(dec(M(id).date)), cy: y, r: 2.2, fill: "#fdfdfc", stroke: col, "stroke-width": 1.2 }));
      }
    });
    svg.append(s("circle", { cx: tx, cy: ty, r: 3.4, class: "sig-target" }));
    return svg;
  }

  const KIND = { decouverte: "Découverte", invention: "Invention", service: "Service" };
  const byDate = (a, b) => dec(a.target_date) - dec(b.target_date);
  const ordered = () => [...S.data.genealogies.filter((g) => g.status !== "fictif").sort(byDate),
                         ...S.data.genealogies.filter((g) => g.status === "fictif").sort(byDate)];

  function counts(g) {
    const n = g.branches.reduce((a, b) => a + b.milestones.length, 0), f = g.branches.filter((b) => b.milestones.length).length;
    return `${n} travau${n > 1 ? "x" : ""} en ${f} famille${f > 1 ? "s" : ""}`;
  }

  function renderHome() {
    const q = norm($("q").value.trim());
    const match = (g) => {
      const t = M(g.target);
      return !q || norm([g.title, g.question, g.discipline, t.label, t.authors.join(" "), t.date.year].join(" ")).includes(q);
    };
    const kindOf = (g) => (KIND[g.kind] ? g.kind : "decouverte");
    const found = S.data.genealogies.filter((g) => g.status !== "fictif" && match(g)).sort(byDate);
    const kind = found.some((g) => kindOf(g) === S.kind) ? S.kind : null;   // filtre sans résultat dans la recherche : ignoré
    const real = found.filter((g) => !kind || kindOf(g) === kind);
    const shared = Math.max(...S.data.genealogies.filter((g) => g.status !== "fictif").map(spanOf));   // profondeurs comparables
    const demo = kind ? [] : S.data.genealogies.filter((g) => g.status === "fictif" && match(g)).sort(byDate);
    const entry = (g) => {
      const t = M(g.target);
      return h("li", { class: g.status === "fictif" ? "fictive" : `k-${KIND[g.kind] ? g.kind : "decouverte"}` },
        h("span", { class: "year" }, yearTxt(t.date)),
        h("span", { class: "what" },
          h("a", { href: `#/g/${g.id}` }, g.title),
          h("span", { class: "meta" }, g.status === "fictif" ? "Données fictives" : h("span", { class: "k" }, KIND[g.kind] || KIND.decouverte),
            `${g.status === "fictif" ? "" : `. ${g.discipline || t.discipline}`}. ${who(t).replace(/\.$/, "")}. ${counts(g)}.`)),
        signature(g, 720, 44, g.status === "fictif" ? 0 : shared));
    };
    const parts = [];
    if (found.length) {                       // légende : filtre par catégorie (un clic de plus le retire)
      const n = (k) => found.filter((g) => kindOf(g) === k).length;
      parts.push(h("ul", { class: "kinds", "aria-label": "Filtrer par catégorie" }, Object.keys(KIND).filter(n).map((k) => {
        const b = h("button", { type: "button", "aria-pressed": String(kind === k),
                               title: kind === k ? "Afficher toutes les catégories" : `N'afficher que les ${KIND[k].toLowerCase()}s` },
          h("span", { class: "sw", "aria-hidden": "true" }), h("b", {}, `${KIND[k]}s`), ` ${n(k)}`);
        b.addEventListener("click", () => { S.kind = S.kind === k ? null : k; renderHome(); });
        return h("li", { class: `k-${k}${kind && kind !== k ? " off" : ""}` }, b);
      })));
    }
    if (real.length) parts.push(h("ul", { class: "entries" }, real.map(entry)));
    if (demo.length) parts.push(h("section", { class: "group" }, h("h2", {}, "Démonstrations du moteur (données fictives)"), h("ul", { class: "entries" }, demo.map(entry))));
    $("catalog").replaceChildren(...(parts.length ? parts
      : [h("p", { class: "empty" }, "Aucune frise ne correspond à cette recherche. Essayez un nom, une discipline ou une année.")]));
  }

  // ---------- frise ----------
  function wrap(text, max) {
    const out = [];
    for (const w of text.split(/\s+/)) {
      const last = out.length ? out[out.length - 1] : null;
      if (last !== null && (last + " " + w).length <= max) out[out.length - 1] = last + " " + w;
      else out.push(w);
    }
    return out;
  }

  function layout(g) {
    const W = Math.max(1100, $("plate").clientWidth || 1100);
    // marge gauche : assez large pour le nom de famille le plus long (600 14px ≈ 7,9 px par signe)
    const L = Math.max(200, 18 + 24 + 20 + Math.max(...g.branches.map((b) => b.label.length)) * 7.9);
    const R = 340, xEnd = W - R - 30, tx = W - R + 30;
    const T = dec(g.target_date);
    const ids = g.branches.flatMap((b) => b.milestones);
    const span = Math.max(20, ...ids.map((i) => T - dec(M(i).date))) * 1.12;
    const lmax = Math.log(span + C), lmin = Math.log(C);
    const x = (d) => xEnd - ((Math.log(Math.max(0.02, T - d) + C) - lmin) / (lmax - lmin)) * (xEnd - L);
    const LV = 16, bands = [];
    let y = 70;
    g.branches.forEach((b, bi) => {
      const pts = b.milestones.map((id) => ({ id, x: x(dec(M(id).date)) })).sort((a, c) => a.x - c.x);
      // points trop proches (époques anciennes tassées par l'échelle) : léger écart, l'ordre est conservé
      for (let i = 1; i < pts.length; i++) pts[i].x = Math.max(pts[i].x, pts[i - 1].x + GAP);
      const occ = {};                                   // niveau -> intervalles occupés
      const free = (lv, a, z) => !(occ[lv] ||= []).some(([u, v]) => a < v && u < z);
      for (const p of pts) {
        const m = M(p.id);
        p.head = `${who(m)} ${yearTxt(m.date)}`;
        [p.text, p.text2] = splitLabel(p.head, m.label);   // libellé complet, sur deux lignes au besoin
        const w = Math.max(p.head.length + p.text.length + 1, p.text2.length) * 6.4 + 14;
        p.left = p.x + w > xEnd;                        // près de la cible : libellé à gauche du point
        const [a, z] = p.left ? [p.x - w, p.x + 6] : [p.x - 6, p.x + w];
        for (let k = 1; k < 60; k++) {
          const lv = k % 2 ? -Math.ceil(k / 2) : Math.ceil(k / 2);     // -1, 1, -2, 2…
          const outer = p.text2 ? lv + Math.sign(lv) : lv;              // deuxième ligne : un niveau plus loin
          if (free(lv, a, z) && free(outer, a, z)) {
            p.lv = lv; p.outer = outer; occ[lv].push([a, z]); if (outer !== lv) occ[outer].push([a, z]); break;
          }
        }
      }
      const up = Math.max(1, ...pts.map((p) => -p.outer).filter((v) => v > 0));
      const down = Math.max(0, ...pts.map((p) => p.outer).filter((v) => v > 0));
      const lineY = y + up * LV + 18;
      bands.push({ b, bi, color: PALETTE[bi % PALETTE.length], lineY, pts, top: y });
      y = lineY + down * LV + 34;
    });
    const H = y + 70;
    const ty = (bands[0].lineY + bands[bands.length - 1].lineY) / 2;
    return { W, H, L, xEnd, tx, ty, x, T, span, bands, LV };
  }

  function renderFrise() {
    const g = S.g, Ly = layout(g);
    S.W = Ly.W; S.H = Ly.H;
    const svg = $("svg");
    svg.setAttribute("viewBox", `0 0 ${Ly.W} ${Ly.H}`);
    svg.setAttribute("height", Ly.H);
    svg.setAttribute("aria-label", `Généalogie de ${g.title} : ${g.branches.length} familles convergent vers ${cible(g)}, à droite.`);
    const root = s("g", { id: "root" });
    // graduations : années avant la cible
    const ticks = [0.25, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000];
    let lastX = -1e9;
    for (const d of ticks) {
      if (d > Ly.span) break;
      const tx = Ly.x(Ly.T - d);
      if (Math.abs(tx - lastX) < 52) continue;
      lastX = tx;
      root.append(s("line", { class: "tick", x1: tx, x2: tx, y1: 40, y2: Ly.H - 44 }));
      const lab = d < 1 ? `${Math.round(d * 12)} mois` : `${d} an${d > 1 ? "s" : ""}`;
      root.append(s("text", { class: "tick-a", x: tx, y: Ly.H - 26, "text-anchor": "middle" }, lab));
      const yr = Math.floor(Ly.T - d);
      root.append(s("text", { class: "tick-b", x: tx, y: Ly.H - 10, "text-anchor": "middle" }, yr < 0 ? `${-yr} av. J.-C.` : yr));
    }
    root.append(s("text", { class: "axis-note", x: 18, y: Ly.H - 26 }, `avant ${cible(g)}`));
    root.append(s("text", { class: "axis-note", x: 18, y: Ly.H - 10 }, "année"));

    // familles et convergence
    for (const band of Ly.bands) {
      const { lineY: yb, color } = band;
      const empty = !band.b.milestones.length;
      root.append(s("text", { class: "fam", x: 18, y: yb + 5, fill: color }, band.b.label));
      root.append(s("path", {
        class: `fam-line${empty ? " empty" : ""}`, stroke: color,
        d: `M${Ly.L - 20},${yb} H${Ly.xEnd} C${Ly.xEnd + (Ly.tx - Ly.xEnd) * 0.75},${yb} ${Ly.xEnd + (Ly.tx - Ly.xEnd) * 0.35},${Ly.ty} ${Ly.tx},${Ly.ty}`,
      }));
      if (empty) root.append(s("text", { class: "empty-note", x: (Ly.L + Ly.xEnd) / 2, y: yb - 8, "text-anchor": "middle" },
        "aucun jalon qualifié pour l’instant"));
    }
    // liens du jalon sélectionné
    if (S.sel) {
      const best = new Map();                         // une courbe par paire : la preuve la plus forte
      for (const l of S.g.links) {
        if (l.source !== S.sel && l.target !== S.sel) continue;
        const k = [l.source, l.target].sort().join("|");
        if (!best.has(k) || STRENGTH[l.evidence] > STRENGTH[best.get(k).evidence]) best.set(k, l);
      }
      for (const l of best.values()) {
        const a = pos(Ly, l.source), b = pos(Ly, l.target);
        if (!a || !b) continue;
        const [p, c] = a.x <= b.x ? [a, b] : [b, a];
        const lift = Math.min(90, 20 + Math.abs(c.x - p.x) / 6);
        root.append(s("path", { class: `rel ${l.evidence}`, d: `M${p.x},${p.y} C${p.x},${p.y - lift} ${c.x},${c.y - lift} ${c.x},${c.y}` }));
      }
    }
    // jalons
    for (const band of Ly.bands) {
      for (const p of band.pts) {
        const m = M(p.id), rel = toTarget(S.g, p.id), cls = markClass(rel);
        const lyOf = (lv) => band.lineY + lv * Ly.LV + (lv < 0 ? -2 : 10);
        const ly = lyOf(p.lv), y1 = lyOf(Math.min(p.lv, p.outer));
        const gEl = s("g", {
          class: `ms ${cls}${S.sel === p.id ? " selected" : ""}`, tabindex: 0, role: "button", "data-id": p.id,
          "aria-label": `${p.head}, ${m.label}. ${rel ? EVID[rel.evidence] : `aucun lien qualifié avec ${cible(g)}`}.`,
        });
        gEl.append(s("line", { class: "leader", x1: p.x, x2: p.x, y1: band.lineY, y2: ly + (p.lv < 0 ? 3 : -11), stroke: band.color }));
        if (S.gOf[p.id] && S.gOf[p.id] !== S.g) gEl.append(s("circle", { class: "has", cx: p.x, cy: band.lineY, r: 9, stroke: band.color }));
        gEl.append(s("circle", { class: "dot", cx: p.x, cy: band.lineY, r: 5.5, stroke: band.color, fill: cls === "doc" ? band.color : "#fbfaf7" }));
        const lx = p.left ? p.x - 4 : p.x + 4;
        const t = s("text", { class: "lbl", x: lx, y: y1, "text-anchor": p.left ? "end" : "start" });
        t.append(s("tspan", { class: "lbl-h" }, p.head));
        t.append(s("tspan", { class: "lbl-t", dx: 5 }, p.text));
        if (p.text2) t.append(s("tspan", { class: "lbl-t", x: lx, dy: Ly.LV }, p.text2));
        gEl.append(t);
        gEl.addEventListener("click", (e) => { if (!S.dragged) open(p.id); e.stopPropagation(); });
        gEl.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(p.id); } });
        root.append(gEl);
      }
    }
    // la découverte
    const tm = M(g.target);
    const tg = s("g", { class: `target${S.sel === g.target ? " selected" : ""}`, tabindex: 0, role: "button", "data-id": g.target,
      "aria-label": `${KIND[g.kind] || KIND.decouverte} : ${g.title}, ${who(tm)}, ${fmtDate(g.target_date)}` });
    tg.append(s("circle", { cx: Ly.tx, cy: Ly.ty, r: 11 }));
    // titre de la cible coupé en lignes (serif 30px ≈ 14,5 px par signe) pour tenir dans la marge droite
    const tLines = wrap(g.title, Math.max(10, Math.floor((Ly.W - Ly.tx - 32) / 14.5)));
    tLines.forEach((ln, i) => tg.append(s("text", { class: "t-title", x: Ly.tx + 22, y: Ly.ty - 4 - (tLines.length - 1 - i) * 32 }, ln)));
    tg.append(s("text", { class: "t-sub", x: Ly.tx + 22, y: Ly.ty + 18 }, `${who(tm)}, ${fmtDate(g.target_date)}`));
    if (g.target_date.received) tg.append(s("text", { class: "t-note", x: Ly.tx + 22, y: Ly.ty + 36 }, `manuscrit reçu le ${fmtIso(g.target_date.received)}`));
    tg.addEventListener("click", (e) => { if (!S.dragged) open(g.target); e.stopPropagation(); });
    tg.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(g.target); } });
    root.append(tg);
    svg.replaceChildren(root);
    applyView();
    S.layout = Ly;
  }
  function pos(Ly, id) {
    if (id === S.g.target) return { x: Ly.tx, y: Ly.ty };
    for (const b of Ly.bands) for (const p of b.pts) if (p.id === id) return { x: p.x, y: b.lineY };
    return null;
  }
  function fmtIso(iso) { const [y, m, d] = iso.split("-").map(Number); return `${d} ${MONTHS[m - 1]} ${y}`; }

  function renderList() {
    const g = S.g;
    const items = g.branches.flatMap((b) => b.milestones.map((id) => ({ id, b })))
      .sort((a, c) => dec(M(a.id).date) - dec(M(c.id).date));
    $("g-list").replaceChildren(...items.map(({ id, b }) => {
      const m = M(id), rel = toTarget(g, id);
      return h("li", {}, h("a", { href: `#/g/${g.id}/${id}` }, `${who(m)}, ${fmtDate(m.date)} : ${m.label}`),
        ` (${b.label} ; ${rel ? EVID[rel.evidence] : `aucun lien qualifié avec ${cible(g)}`})`);
    }), h("li", {}, h("a", { href: `#/g/${g.id}/${g.target}` }, `${KIND[g.kind] || KIND.decouverte} : ${g.title}, ${fmtDate(g.target_date)}`)));
  }

  // ---------- fiche ----------
  function open(id) { location.hash = `#/g/${S.g.id}/${id}`; }
  function renderCard() {
    const m = S.sel && M(S.sel);
    $("card").hidden = !m;
    if (!m) return;
    const g = S.g, isTarget = S.sel === g.target;
    const branch = g.branches.find((b) => b.milestones.includes(S.sel));
    const rels = g.links.filter((l) => l.source === S.sel || l.target === S.sel).map((l) => {
      const other = l.source === S.sel ? l.target : l.source;
      const om = M(other);
      return h("li", {}, h("span", { class: "ev" }, EVID[l.evidence]), " avec ",
        h("a", { href: `#/g/${g.id}/${other}` }, other === g.target ? `${cible(g)} (${g.title})` : `${who(om)}, ${om.date.year}`),
        h("p", { class: "just" }, l.justification),
        l.reserve ? h("p", { class: "reserve" }, h("strong", {}, "Réserve : "), l.reserve) : null);
    });
    const ref = m.reference, url = ref && safeUrl(ref.url);
    const own = S.gOf[S.sel] && S.gOf[S.sel] !== g ? S.gOf[S.sel] : null;
    const also = (S.inG[S.sel] || []).filter((x) => x !== g && x !== own);
    const isAssoc = (g.associated || []).includes(S.sel);
    const assoc = isTarget ? (g.associated || []) : [];
    const wiki = m.wikipedia && safeUrl(m.wikipedia);
    $("c-body").replaceChildren(
      h("p", { class: "kind" }, isTarget ? (KIND[g.kind] || KIND.decouverte) : isAssoc ? `Contribution associée, publiée en même temps que ${cible(g)}` : branch ? branch.label : m.discipline),
      h("h2", { id: "c-title" }, m.label),
      h("p", { class: "who" }, `${m.authors.join(", ")}. ${fmtDate(m.date)}${m.date.received ? ` (manuscrit reçu le ${fmtIso(m.date.received)})` : ""}.`),
      ...(own ? [h("p", { class: "go" }, h("a", { href: `#/g/${own.id}`, "data-from": g.id }, `Ouvrir sa généalogie : ${own.title}`))] : []),
      h("p", {}, m.summary),
      ...(m.reserve ? [h("p", { class: "reserve" }, h("strong", {}, "Réserve : "), m.reserve)] : []),
      ...(m.status === "fictif" ? [h("p", { class: "fict" }, "Donnée fictive de test : ce jalon n’existe pas.")] : []),
      h("h3", {}, isTarget ? "Liens documentés" : `Lien avec ${cible(g)}`),
      rels.length ? h("ul", { class: "rels" }, rels) : h("p", { class: "muted" }, "Aucun lien qualifié pour l’instant : ce travail figure dans la frise par sa famille et sa date, sans filiation affirmée."),
      h("h3", {}, "Texte d’origine"),
      ref ? h("p", { class: "ref" }, url ? h("a", { href: url, rel: "noopener noreferrer external" }, ref.title) : ref.title,
        ref.note ? ` (${ref.note})` : "", ref.locator ? h("span", { class: "loc" }, ` ${ref.locator}`) : null)
        : h("p", { class: "muted" }, "Référence originale à qualifier par l’équipe scientifique."),
      ...(m.verification ? [h("p", { class: "verif" }, m.verification)] : []),
      ...(wiki ? [h("p", { class: "wiki" }, h("a", { href: wiki, rel: "noopener noreferrer external" }, "Lire l’article Wikipédia"))] : []),
      ...(assoc.length ? [h("h3", {}, "Contributions associées (même date)"), h("ul", { class: "rels" }, assoc.map((i) =>
        h("li", {}, h("a", { href: `#/g/${g.id}/${i}` }, `${who(M(i))} : ${M(i).label}`))))] : []),
      ...(also.length ? [h("h3", {}, "Figure aussi dans"), h("ul", { class: "rels" }, also.map((x) => h("li", {}, h("a", { href: `#/g/${x.id}/${S.sel}` }, x.title))))] : []),
    );
  }

  // ---------- zoom et déplacement ----------
  function applyView() {
    const v = S.view, r = $("root");
    if (r) r.setAttribute("transform", `translate(${v.x},${v.y}) scale(${v.k})`);
  }
  function zoom(f, cx = S.W / 2, cy = S.H / 2) {
    const v = S.view, k = Math.min(5, Math.max(0.5, v.k * f));
    v.x = cx - ((cx - v.x) * k) / v.k; v.y = cy - ((cy - v.y) * k) / v.k; v.k = k; applyView();
  }
  const fit = () => { S.view = { k: 1, x: 0, y: 0 }; applyView(); };
  function pt(e) {
    const r = $("svg").getBoundingClientRect();
    return [((e.clientX - r.left) / r.width) * S.W, ((e.clientY - r.top) / r.height) * S.H];
  }
  function bindView() {
    const svg = $("svg");
    let st = null;
    svg.addEventListener("pointerdown", (e) => { S.dragged = false; if (e.pointerType !== "touch") st = { p: pt(e), v: { ...S.view } }; });
    svg.addEventListener("pointermove", (e) => {
      if (!st) return;
      const [x, y] = pt(e);
      if (Math.abs(x - st.p[0]) + Math.abs(y - st.p[1]) > 4) S.dragged = true;
      if (S.dragged) { S.view.x = st.v.x + x - st.p[0]; S.view.y = st.v.y + y - st.p[1]; applyView(); }
    });
    window.addEventListener("pointerup", () => { st = null; setTimeout(() => { S.dragged = false; }, 0); });
    svg.addEventListener("wheel", (e) => {
      if (!e.ctrlKey && !e.metaKey) return;
      e.preventDefault(); const [x, y] = pt(e); zoom(e.deltaY < 0 ? 1.15 : 1 / 1.15, x, y);
    }, { passive: false });
    $("zin").addEventListener("click", () => zoom(1.25));
    $("zout").addEventListener("click", () => zoom(0.8));
    $("zfit").addEventListener("click", fit);
    $("frise").addEventListener("keydown", (e) => {
      if (e.target.closest("input")) return;
      if (e.key === "+" || e.key === "=") zoom(1.25); else if (e.key === "-") zoom(0.8); else if (e.key === "0") fit();
    });
  }

  // ---------- passer d'une généalogie à l'autre ----------
  function renderNav(g) {
    const all = ordered(), i = all.indexOf(g);
    const same = (x) => (x.status === "fictif") === (g.status === "fictif");
    const prev = i > 0 && same(all[i - 1]) ? all[i - 1] : null, next = i < all.length - 1 && same(all[i + 1]) ? all[i + 1] : null;
    const label = (x) => `${yearTxt(M(x.target).date)} ${x.title}`;
    const sel = h("select", { id: "g-select", "aria-label": "Aller à une autre généalogie",
      onchange: (e) => { location.hash = `#/g/${e.target.value}`; } },
      all.map((x) => h("option", { value: x.id, selected: x === g }, x.status === "fictif" ? `${x.title} (fictive)` : label(x))));
    $("g-nav").replaceChildren(
      prev ? h("a", { href: `#/g/${prev.id}`, class: "prev" }, h("span", { class: "dir" }, "Précédente"), label(prev)) : h("span", { class: "prev" }),
      h("label", { class: "pick" }, "Aller à", sel),
      next ? h("a", { href: `#/g/${next.id}`, class: "next" }, h("span", { class: "dir" }, "Suivante"), label(next)) : h("span", { class: "next" }));
  }

  function renderRelated(g) {
    // les travaux de cette frise qui ont leur propre généalogie, et les frises où figure cette découverte
    const up = [];
    for (const b of g.branches) for (const id of b.milestones) {
      const o = S.gOf[id];
      if (o && o !== g) up.push(h("li", {}, h("a", { href: `#/g/${o.id}`, "data-from": g.id }, o.title),
        h("span", { class: "meta" }, ` ${who(M(id)).replace(/\.$/, "")}, ${yearTxt(M(id).date)}, famille ${b.label}`)));
    }
    const down = (S.inG[g.target] || []).filter((x) => x !== g).map((x) =>
      h("li", {}, h("a", { href: `#/g/${x.id}/${g.target}`, "data-from": g.id }, x.title),
        h("span", { class: "meta" }, ` ${yearTxt(M(x.target).date)}`)));
    const parts = [];
    if (up.length) parts.push(h("div", {}, h("h2", {}, "Remonter plus loin"), h("ul", {}, up)));
    if (down.length) parts.push(h("div", {}, h("h2", {}, "Cette découverte figure dans"), h("ul", {}, down)));
    $("g-rel").hidden = !parts.length;
    $("g-rel").replaceChildren(...parts);
  }

  // ---------- navigation ----------
  function route() {
    const m = location.hash.match(/^#\/g\/([\w-]+)(?:\/([\w-]+))?$/);
    const g = m && S.data.genealogies.find((x) => x.id === m[1]);
    if (!g) {
      S.g = null; S.sel = null; S.trail = [];
      $("home").hidden = false; $("frise").hidden = true; $("card").hidden = true; $("trail").hidden = true;
      document.title = "Généalogies des découvertes et des inventions";
      renderHome();
      return;
    }
    if (S.g !== g) {
      if (S.g && !S.trail.includes(S.g.id)) S.trail.push(S.g.id);
      const i = S.trail.indexOf(g.id); if (i >= 0) S.trail.length = i;
      S.g = g; S.view = { k: 1, x: 0, y: 0 };
    }
    S.sel = m[2] && S.data.milestones[m[2]] ? m[2] : null;
    $("home").hidden = true; $("frise").hidden = false;
    document.title = `${g.title} : généalogie`;
    $("g-kind").textContent = g.status === "fictif" ? "Démonstration" : KIND[g.kind] || KIND.decouverte;
    $("frise").className = g.status === "fictif" ? "" : `k-${KIND[g.kind] ? g.kind : "decouverte"}`;
    $("g-title").textContent = g.title;
    const t = M(g.target);
    $("g-sub").textContent = (g.question || `${t.label}, ${who(t)}, ${fmtDate(g.target_date)}`).replace(/ ([?!:;])/g, "\u00a0$1");   // typographie française
    const n = g.branches.reduce((a, b) => a + b.milestones.length, 0);
    $("g-partial").hidden = n >= 5 || g.status === "fictif";
    $("g-partial").textContent = `Frise en cours de constitution : ${n} jalon${n > 1 ? "s" : ""} pour l’instant. Elle ne montre pas encore toute l’histoire de cette ${(KIND[g.kind] || KIND.decouverte).toLowerCase()}.`;
    $("g-note").textContent = g.selection_note + (g.status === "fictif" ? " Toutes les données de cette frise sont fictives." : "");
    const prev = S.trail[S.trail.length - 1] && S.data.genealogies.find((x) => x.id === S.trail[S.trail.length - 1]);
    $("trail").hidden = !prev;
    if (prev) $("trail").replaceChildren(h("a", { href: `#/g/${prev.id}` }, `← Revenir à ${prev.title}`));
    renderNav(g); renderRelated(g);
    renderFrise(); renderList(); renderCard();
    if (S.sel) $("card").focus({ preventScroll: true });
  }

  async function main() {
    try { await load(); } catch (err) {
      $("home").hidden = false;
      $("catalog").textContent = `${err.message}. Le dossier data/ doit contenir genealogies.json et manifest.json.`;
      return;
    }
    const mf = S.manifest;
    if (mf.mode === "preview") {
      $("notice").hidden = false;
      $("notice").textContent = "Aperçu de travail : ces frises sont des propositions, pas encore approuvées pour publication." +
        (mf.fixtures ? " Les démonstrations marquées « données fictives » ne contiennent aucun fait réel." : "");
    } else if (mf.trial) {
      $("notice").hidden = false;
      $("notice").textContent = "Aperçu privé de la version publique, non approuvé : rien de cette page n’est publié." +
        (mf.scope_notice ? ` Avertissement prévu : ${mf.scope_notice}` : "");
    } else if (mf.scope_notice) {
      $("notice").hidden = false; $("notice").textContent = mf.scope_notice;
    }
    $("foot").textContent = `${mf.counts.genealogies} généalogies, ${mf.counts.milestones} jalons. Export ${mf.mode}.` +
      (mf.credit ? ` ${mf.credit}` : "") + (mf.license ? ` Licence des textes originaux : ${mf.license}.` : "");
    $("q").addEventListener("input", renderHome);
    $("c-close").addEventListener("click", () => { location.hash = `#/g/${S.g.id}`; });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && S.sel) $("c-close").click(); });
    bindView();
    let t; window.addEventListener("resize", () => { clearTimeout(t); t = setTimeout(() => S.g && renderFrise(), 150); });
    window.addEventListener("hashchange", route);
    route();
  }
  main();
})();
