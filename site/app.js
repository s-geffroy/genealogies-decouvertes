// Généalogies des découvertes et des inventions : site statique, lit data/genealogies.json (chemin relatif).
// Tout le texte passe par textContent. Aucun lien n'est déduit : seuls les liens fournis
// sont montrés, avec leur classe de preuve.
"use strict";
(() => {
  const NS = "http://www.w3.org/2000/svg";
  const $ = (id) => document.getElementById(id);
  // familles : six couleurs distinctes aussi en deutéranopie et protanopie (ΔE ≥ 24), contraste ≥ 4,5:1 sur le papier
  const PALETTE = ["#394b73", "#8c660e", "#397362", "#7300bf", "#59471b", "#7c60bf", "#1f7f8c", "#7a5a3a"];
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
    $("q-found").textContent = q ? (real.length ? `${real.length} frise${real.length > 1 ? "s" : ""} trouvée${real.length > 1 ? "s" : ""}.` : "") : "";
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
        p.head = who(m).includes(String(Math.abs(m.date.year))) ? who(m) : `${who(m)} ${yearTxt(m.date)}`;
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
        gEl.append(s("circle", { class: "hit", cx: p.x, cy: band.lineY, r: 12 }));
        gEl.append(s("circle", { class: "dot", cx: p.x, cy: band.lineY, r: 5.5, stroke: band.color, fill: cls === "doc" ? band.color : "#fbfaf7" }));
        const lx = p.left ? p.x - 4 : p.x + 4;
        const t = s("text", { class: "lbl", x: lx, y: y1, "text-anchor": p.left ? "end" : "start" });
        t.append(s("tspan", { class: "lbl-h" }, p.head));
        t.append(s("tspan", { class: "lbl-t", dx: 5 }, p.text));
        if (p.text2) t.append(s("tspan", { class: "lbl-t", x: lx, dy: Ly.LV }, p.text2));
        if (cls === "near") gEl.append(s("circle", { class: "core", cx: p.x, cy: band.lineY, r: 1.9, fill: band.color }));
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
    // écran large : la fiche a sa colonne, rien n'est caché dessous ; mobile : elle recouvre la page, qui devient inerte
    const modal = !!m && matchMedia("(max-width: 760px)").matches;
    for (const el of document.querySelectorAll("body > header, main, body > footer, .skip")) el.inert = modal;
    $("card").setAttribute("aria-modal", String(modal));
    if (!m) return;
    const g = S.g, isTarget = S.sel === g.target;
    const branch = g.branches.find((b) => b.milestones.includes(S.sel));
    const rels = g.links.filter((l) => l.source === S.sel || l.target === S.sel).map((l) => {
      const other = l.source === S.sel ? l.target : l.source;
      const om = M(other);
      return h("li", {}, h("span", { class: "ev" }, EVID[l.evidence]), " avec ",
        h("a", { href: `#/g/${g.id}/${other}` }, other === g.target ? `${cible(g)} (${g.title})` : `${who(om)}, ${yearTxt(om.date)}`),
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
  const pan = (dx, dy) => { S.view.x += dx * S.W * 0.15; S.view.y += dy * S.H * 0.15; applyView(); };
  function reveal(id) {               // vue agrandie : amène le jalon qui reçoit le focus dans le cadre
    const q = S.layout && pos(S.layout, id), v = S.view;
    if (!q || v.k === 1) return;
    const x = v.x + q.x * v.k, y = v.y + q.y * v.k, m = 60;
    if (x < m) v.x += m - x; else if (x > S.W - m) v.x -= x - (S.W - m);
    if (y < m) v.y += m - y; else if (y > S.H - m) v.y -= y - (S.H - m);
    applyView();
  }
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
    for (const [id, dx, dy] of [["pl", 1, 0], ["pr", -1, 0], ["pu", 0, 1], ["pd", 0, -1]]) $(id).addEventListener("click", () => pan(dx, dy));
    svg.addEventListener("focusin", (e) => { const el = e.target.closest("[data-id]"); if (el) reveal(el.dataset.id); });
    const ARROWS = { ArrowLeft: [1, 0], ArrowRight: [-1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] };
    $("frise").addEventListener("keydown", (e) => {
      if (e.target.closest("input, select")) return;
      if (e.key === "+" || e.key === "=") zoom(1.25); else if (e.key === "-") zoom(0.8); else if (e.key === "0") fit();
      else if (ARROWS[e.key] && e.target.closest("#plate") && S.view.k !== 1) { e.preventDefault(); pan(...ARROWS[e.key]); }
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

  // ---------- le grand arbre ----------
  // Un trait A -> B quand la cible de la frise A figure parmi les travaux de la frise B (donnée éditoriale
  // fournie, jamais déduite). Le temps va de gauche à droite, en échelle logarithmique depuis aujourd'hui.
  function treeModel() {
    if (S.tree) return S.tree;
    const gs = S.data.genealogies.filter((g) => g.status !== "fictif");
    const up = new Map(gs.map((g) => [g.id, new Set()])), down = new Map(gs.map((g) => [g.id, new Set()]));
    for (const g of gs) for (const b of g.branches) for (const id of b.milestones) {
      const o = S.gOf[id];
      if (o && o !== g && o.status !== "fictif") { up.get(g.id).add(o.id); down.get(o.id).add(g.id); }
    }
    // lignées : composantes reliées par ces traits ; la plus grande en haut, les frises seules à part
    const comp = new Map(), comps = [];
    for (const g of gs) {
      if (comp.has(g.id)) continue;
      const c = [], st = [g.id];
      while (st.length) {
        const n = st.pop(); if (comp.has(n)) continue;
        comp.set(n, comps.length); c.push(n); st.push(...up.get(n), ...down.get(n));
      }
      comps.push(c);
    }
    const byId = new Map(gs.map((g) => [g.id, g]));
    const yr = (id) => dec(byId.get(id).target_date);
    const lines = comps.filter((c) => c.length > 1).sort((a, b) => b.length - a.length || Math.min(...a.map(yr)) - Math.min(...b.map(yr)));
    const alone = comps.filter((c) => c.length === 1).map((c) => c[0]).sort((a, b) => yr(a) - yr(b));
    S.tree = { gs, byId, up, down, lines, alone, yr };
    return S.tree;
  }
  const NOW = 2025, TC = 30;         // décalage de l'échelle log : les années récentes restent lisibles
  function treeLayout() {
    const T = treeModel(), drawn = T.lines.flat();
    const W = Math.max(960, ($("tplate").clientWidth || 1240) - 2), L = 30, R = 190, ROW = 21, TOP = 44;
    const tmax = NOW - Math.min(...drawn.map(T.yr));
    const lo = Math.log(TC), hi = Math.log(tmax + TC);
    const x = (y) => L + ((hi - Math.log(Math.max(0, NOW - y) + TC)) / (hi - lo)) * (W - L - R);
    const P = new Map();               // id -> { x, row, w, label }
    const label = (g) => shortLabel(g.title, 30);
    const extent = (id) => { const p = P.get(id); return [p.x - 8, p.x + 10 + p.w]; };
    let base = 0;
    const band = (ids, near) => {     // rangées occupées : intervalles par rangée
      const occ = [];
      const free = (r, a, z) => !(occ[r] ||= []).some(([u, v]) => a < v && u < z);
      for (const id of [...ids].sort((a, b) => T.yr(a) - T.yr(b))) {
        const g = T.byId.get(id), lab = label(g), w = lab.length * 6.6;
        P.set(id, { x: x(T.yr(id)), w, label: lab });
        const [a, z] = extent(id);
        const ps = near ? [...T.up.get(id)].filter((u) => P.has(u)).map((u) => P.get(u).row - base) : [];
        const want = ps.length ? Math.round(ps.reduce((s, v) => s + v, 0) / ps.length) : 0;
        let r = null;
        for (let k = 0; k < 400 && r === null; k++) {
          const c = want + (k % 2 ? Math.ceil(k / 2) : -Math.ceil(k / 2));
          if (c >= 0 && free(c, a, z)) r = c;
        }
        occ[r].push([a, z]); P.get(id).row = base + r;
      }
      base += occ.length;
    };
    // grandes lignées : une bande chacune ; les petites partagent une même bande, leurs traits restent courts
    const big = T.lines.filter((c) => c.length > 6), small = T.lines.filter((c) => c.length <= 6);
    for (const c of big) { band(c, true); base += 1; }
    if (small.length) {               // chaque petite lignée forme un bloc compact ; les blocs se rangent côte à côte
      const occ = [];
      const free = (r, a, z) => !(occ[r] ||= []).some(([u, v]) => a < v + 24 && u < z + 24);
      const first = (c) => Math.min(...c.map(T.yr));
      for (const c of [...small].sort((a, b) => first(a) - first(b))) {
        const b0 = base; base = 0;
        band(c, true);                // disposition interne de la lignée, rangées 0..n
        const items = c.map((id) => ({ id, r: P.get(id).row, ext: extent(id) }));
        base = b0;
        let o = 0;
        while (!items.every(({ r, ext }) => free(o + r, ext[0], ext[1]))) o++;
        for (const { id, r, ext } of items) { occ[o + r].push(ext); P.get(id).row = base + o + r; }
      }
      base += occ.length;
    }
    for (const p of P.values()) p.y = TOP + p.row * ROW;
    const H = TOP + base * ROW + 40;
    return { W, H, x, P, tmax };
  }

  function lineage(id) {             // ancêtres et descendants, par les traits seulement
    const T = treeModel(), seen = new Set([id]);
    for (const dir of [T.up, T.down]) {
      const st = [id];
      while (st.length) for (const n of dir.get(st.pop())) if (!seen.has(n)) { seen.add(n); st.push(n); }
    }
    return seen;
  }

  function renderTree() {
    const T = treeModel(), Ly = treeLayout(), svg = $("tree");
    S.treeLy = Ly;
    svg.setAttribute("viewBox", `0 0 ${Ly.W} ${Ly.H}`);
    svg.setAttribute("width", Ly.W); svg.setAttribute("height", Ly.H);
    const root = s("g", {});
    // graduations : années
    const ticks = [-300, 1, 500, 1000, 1500, 1600, 1700, 1800, 1850, 1900, 1950, 1975, 2000];
    let lastX = -1e9;
    for (const t of ticks) {
      if (NOW - t > Ly.tmax + 1) continue;
      const tx = Ly.x(t); if (tx - lastX < 46) continue; lastX = tx;
      root.append(s("line", { class: "tick", x1: tx, x2: tx, y1: 30, y2: Ly.H - 30 }));
      const lab = t < 0 ? `${-t} av. J.-C.` : t === 1 ? "an 1" : t;
      for (let y = 20; y < Ly.H - 300; y += 25 * 21) root.append(s("text", { class: "tick-b", x: tx, y, "text-anchor": "middle" }, lab));   // années répétées au fil du dessin
      root.append(s("text", { class: "tick-b", x: tx, y: Ly.H - 12, "text-anchor": "middle" }, lab));
    }
    // traits, puis points : chaque trait part de la découverte la plus ancienne et arrive à la frise qui la contient
    const edges = s("g", { class: "edges" }), nodes = s("g", { class: "nodes" });
    for (const [b, ups] of T.up) for (const a of ups) {
      const p = Ly.P.get(a), q = Ly.P.get(b), dx = Math.max(24, (q.x - p.x) * 0.55);
      edges.append(s("path", { class: "edge", "data-a": a, "data-b": b,
        d: `M${p.x},${p.y} C${p.x + dx},${p.y} ${q.x - dx},${q.y} ${q.x},${q.y}` }));
    }
    // un seul point dans l'ordre de tabulation ; les flèches parcourent les autres dans l'ordre du temps
    const order = T.lines.flat().sort((a, b) => T.yr(a) - T.yr(b) || Ly.P.get(a).row - Ly.P.get(b).row);
    for (const id of order) {
      const g = T.byId.get(id), p = Ly.P.get(g.id), n = T.down.get(g.id).size, k = KIND[g.kind] ? g.kind : "decouverte";
      const up = T.up.get(g.id).size, r = 3.6 + 1.5 * Math.sqrt(n);
      const el = s("a", { class: `node k-${k}`, href: `#/g/${g.id}`, "data-id": g.id, tabindex: id === order[0] ? 0 : -1,
        "aria-label": `${g.title}, ${(KIND[k]).toLowerCase()}, ${yearTxt(M(g.target).date)}. ${n ? `Figure dans ${n} autre${n > 1 ? "s" : ""} frise${n > 1 ? "s" : ""}. ` : ""}${up ? `Remonte à ${up} frise${up > 1 ? "s" : ""}.` : ""}` });
      el.append(s("title", {}, g.title));
      el.append(s("circle", { class: "hit", cx: p.x, cy: p.y, r: 10 }));
      // forme selon la catégorie, en plus de la couleur : rond, carré, losange
      el.append(k === "invention" ? s("rect", { class: "mark", x: p.x - r * 0.9, y: p.y - r * 0.9, width: r * 1.8, height: r * 1.8 })
        : k === "service" ? s("path", { class: "mark", d: `M${p.x},${p.y - r * 1.25} L${p.x + r * 1.25},${p.y} L${p.x},${p.y + r * 1.25} L${p.x - r * 1.25},${p.y} Z` })
        : s("circle", { class: "mark", cx: p.x, cy: p.y, r }));
      el.append(s("text", { x: p.x + 7 + 1.5 * Math.sqrt(n), y: p.y + 4 }, p.label));
      el.addEventListener("mouseenter", () => lightTree(lineage(g.id), g.id));
      el.addEventListener("focus", () => lightTree(lineage(g.id), g.id));
      el.addEventListener("mouseleave", () => lightTree(S.treeQuery));
      el.addEventListener("blur", () => lightTree(S.treeQuery));
      nodes.append(el);
    }
    root.append(edges, nodes);
    svg.replaceChildren(root);
    nodes.addEventListener("keydown", (e) => {
      const i = order.indexOf(e.target.closest(".node")?.dataset.id);
      const j = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1, Home: 0, End: order.length - 1 }[e.key];
      if (i < 0 || j === undefined) return;
      e.preventDefault();
      const to = nodes.querySelector(`[data-id="${order[Math.max(0, Math.min(order.length - 1, j))]}"]`);
      for (const n of nodes.children) n.setAttribute("tabindex", n === to ? 0 : -1);
      to.focus();
    });
    const nl = T.lines.reduce((a, c) => a + c.length, 0);
    $("t-stats").textContent = `${T.gs.length} frises. ${nl} sont reliées en ${T.lines.length} lignée${T.lines.length > 1 ? "s" : ""}, la plus grande en compte ${T.lines[0] ? T.lines[0].length : 0} ; ${T.alone.length} restent seules pour l’instant.`;
    renderAlone();
    renderTreeList();
    searchTree();
  }

  // frises seules : aucune ne figure dans une autre ; listées par époque sous le dessin
  function renderAlone() {
    const T = treeModel(), eras = [["Avant 1800", -1e9, 1800], ["De 1800 à 1899", 1800, 1900], ["De 1900 à 1949", 1900, 1950], ["Depuis 1950", 1950, 1e9]];
    $("t-alone").replaceChildren(
      h("h2", {}, `Frises encore seules (${T.alone.length})`),
      h("p", { class: "caveat" }, "Leur découverte ne figure dans aucune autre frise, et aucun de leurs travaux n’a sa propre frise. Elles se relieront à l’arbre quand de nouvelles frises les rejoindront."),
      h("div", { class: "eras" }, eras.map(([lab, a, z]) => {
        const ids = T.alone.filter((id) => T.yr(id) >= a && T.yr(id) < z);
        return ids.length ? h("section", {}, h("h3", {}, lab), h("ul", {}, ids.map((id) => {
          const g = T.byId.get(id);
          return h("li", { class: `k-${KIND[g.kind] ? g.kind : "decouverte"}`, "data-id": id },
            h("span", { class: "yr" }, yearTxt(M(g.target).date)), h("a", { href: `#/g/${id}` }, g.title));
        }))) : null;
      })));
  }

  // allume une lignée (ou les résultats d'une recherche) et éteint le reste ; null rallume tout
  function lightTree(set, hot) {
    const svg = $("tree");
    svg.classList.toggle("lit", !!set);
    for (const el of svg.querySelectorAll(".node")) {
      el.classList.toggle("on", !!set && set.has(el.dataset.id));
      el.classList.toggle("hot", el.dataset.id === hot);
    }
    for (const el of svg.querySelectorAll(".edge")) el.classList.toggle("on", !!set && set.has(el.dataset.a) && set.has(el.dataset.b));
    for (const el of $("t-alone").querySelectorAll("li")) el.classList.toggle("on", !!set && set.has(el.dataset.id));
    $("t-alone").classList.toggle("lit", !!set);
  }

  function searchTree() {
    const q = norm($("tq").value.trim()), T = treeModel();
    if (!q) { S.treeQuery = null; $("t-found").textContent = ""; lightTree(null); return; }
    const hits = T.gs.filter((g) => norm([g.title, g.discipline, M(g.target).label, M(g.target).authors.join(" ")].join(" ")).includes(q));
    const set = new Set();
    for (const g of hits) for (const i of lineage(g.id)) set.add(i);
    S.treeQuery = hits.length ? set : null;
    lightTree(S.treeQuery, hits.length === 1 ? hits[0].id : null);
    $("t-found").textContent = !hits.length ? "Aucune frise ne correspond. Essayez un nom, une discipline ou un auteur."
      : `${hits.length} frise${hits.length > 1 ? "s" : ""} trouvée${hits.length > 1 ? "s" : ""}, avec ${hits.length > 1 ? "leurs lignées" : "sa lignée"} : ${hits.slice(0, 4).map((g) => g.title).join(", ")}${hits.length > 4 ? "…" : ""}.`;
    const p = hits.map((g) => S.treeLy.P.get(g.id)).find(Boolean);
    if (!p && hits.length) $("t-alone").querySelector(`li[data-id="${hits[0].id}"]`).scrollIntoView({ block: "center" });
    if (p) {                          // amène le premier résultat dessiné dans la vue
      const pl = $("tplate");
      pl.scrollTo({ left: Math.max(0, p.x - pl.clientWidth / 2), behavior: "auto" });
      const top = pl.getBoundingClientRect().top + window.scrollY + p.y - window.innerHeight / 2;
      if (Math.abs(window.scrollY - top) > window.innerHeight / 3) window.scrollTo({ top: Math.max(0, top) });
    }
  }

  function renderTreeList() {
    const T = treeModel(), item = (id) => {
      const g = T.byId.get(id), ups = [...T.up.get(id)].map((u) => T.byId.get(u));
      return h("li", {}, h("a", { href: `#/g/${id}` }, g.title), ` (${yearTxt(M(g.target).date)})`,
        ups.length ? h("span", { class: "meta" }, ` remonte à ${ups.map((u) => u.title).join(", ")}`) : null);
    };
    $("t-list").replaceChildren(
      ...T.lines.map((c, i) => h("li", {}, `Lignée ${i + 1}, ${c.length} frises`,
        h("ol", {}, [...c].sort((a, b) => T.yr(a) - T.yr(b)).map(item)))),
      h("li", {}, `Frises seules, ${T.alone.length}`, h("ol", {}, T.alone.map(item))));
  }

  // ---------- navigation ----------
  // focus : sur le titre de la vue quand la vue change, sur la fiche quand elle s'ouvre, sur le jalon quand elle se ferme
  function focusView(id) { const e = $(id); e.setAttribute("tabindex", "-1"); e.focus({ preventScroll: false }); }
  let first = true;
  function route() {
    const was = { g: S.g, sel: S.sel, view: S.viewName }, initial = first; first = false;
    document.body.classList.remove("card-open");
    if (location.hash === "#/arbre") {
      S.g = null; S.sel = null; S.trail = []; S.viewName = "arbre";
      for (const k of ["home", "frise", "card", "trail"]) $(k).hidden = true;
      $("arbre").hidden = false;
      document.title = "Le grand arbre des frises";
      renderTree();
      if (!initial && was.view !== "arbre") focusView("t-title");
      return;
    }
    $("arbre").hidden = true;
    const m = location.hash.match(/^#\/g\/([\w-]+)(?:\/([\w-]+))?$/);
    const g = m && S.data.genealogies.find((x) => x.id === m[1]);
    if (!g) {
      S.g = null; S.sel = null; S.trail = []; S.viewName = "home";
      $("home").hidden = false; $("frise").hidden = true; $("card").hidden = true; $("trail").hidden = true;
      document.title = "Généalogies des découvertes et des inventions";
      renderHome();
      if (!initial && was.view !== "home") focusView("h-title");
      return;
    }
    S.viewName = "frise";
    if (S.g !== g) {
      if (S.g && !S.trail.includes(S.g.id)) S.trail.push(S.g.id);
      const i = S.trail.indexOf(g.id); if (i >= 0) S.trail.length = i;
      S.g = g; S.view = { k: 1, x: 0, y: 0 };
    }
    // un jalon de l'URL doit appartenir à la frise (cible, familles ou contributions associées)
    const own = new Set([g.target, ...g.branches.flatMap((b) => b.milestones), ...(g.associated || [])]);
    S.sel = m[2] && own.has(m[2]) ? m[2] : null;
    document.body.classList.toggle("card-open", !!S.sel);
    $("home").hidden = true; $("frise").hidden = false;
    if (was.g === g && was.view === "frise") {   // même frise : seule la sélection change
      renderFrise(); renderCard();
      if (S.sel) $("card").focus({ preventScroll: true });
      else if (was.sel) { const el = $("svg").querySelector(`[data-id="${was.sel}"]`); if (el) el.focus({ preventScroll: true }); }
      return;
    }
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
    const pl = $("plate");   // cadre plus étroit que la frise (mobile) : ouvrir sur le point d'arrivée, ses derniers jalons à gauche
    pl.scrollLeft = Math.max(0, (S.layout.tx * pl.scrollWidth) / S.W - pl.clientWidth * 0.6);
    if (S.sel) $("card").focus({ preventScroll: true });
    else if (!initial) focusView("g-title");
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
    $("tq").addEventListener("input", searchTree);
    // liens d'évitement : le routage par « # » ne doit pas les prendre pour une page
    document.querySelector(".skip").addEventListener("click", (e) => { e.preventDefault(); focusView("main"); });
    $("to-list").addEventListener("click", (e) => { e.preventDefault(); $("t-aslist").open = true; $("t-aslist").querySelector("summary").focus(); });
    let t; window.addEventListener("resize", () => { clearTimeout(t); t = setTimeout(() => { if (S.g) renderFrise(); else if (!$("arbre").hidden) renderTree(); }, 150); });
    window.addEventListener("hashchange", route);
    route();
  }
  main();
})();
