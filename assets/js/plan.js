/* Database Plans · renderer kartu (satu file untuk semua plan) · ID/EN */
(function () {
  "use strict";
  var P = window.PLAN, CAT = window.CATALOG || [], GROUPS = window.GROUPS || {};
  if (!P) return;
  var root = (document.querySelector("meta[name=dbp-root]") || {}).content || "../";
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  function byId(id) { for (var i = 0; i < CAT.length; i++) if (CAT[i].id === id) return CAT[i]; return null; }
  function href(id) { var c = byId(id); return c ? root + "plans/" + c.slug + ".html" : "#"; }

  /* ---------- bahasa ---------- */
  var LANG = store("dbp-lang") === "en" ? "en" : "id";
  function tr(x) { if (x && typeof x === "object" && !Array.isArray(x) && ("id" in x)) return x[LANG] != null ? x[LANG] : x.id; return x; }
  var U = {
    id: { week: "Minggu", lv: { Dasar: "Dasar", Inti: "Inti", Lanjut: "Lanjut" }, watch: "lihat", steps: "langkah", code: "kode", pits: "jebakan", tryit: "coba", cmp: "bandingkan",
      watchS: "trace langkah demi langkah", stepsS: "berlaku di tool mana pun", pitsS: "kesalahan yang paling sering muncul", trySub: "tanpa AI · tebak dulu, baru klik", cmpS: "plan yang mirip, pertanyaan berbeda",
      run: "Contoh berjalan:", copy: "salin", copied: "tersalin ✓", back: "◀ mundur", next: "maju ▶", play: "▶▶ putar", pause: "⏸ jeda", step: "langkah",
      hint: "Tombol panah ← → juga bisa dipakai. Tebak dulu hasil langkah berikutnya sebelum menekan maju.", silent: "tanpa error", good: "✓ kebiasaan baik", ex: "Latihan", show: "Lihat satu jawaban yang benar",
      me: "kartu ini", on: "dibangun di atas", to: "mengarah ke", prev: "← sebelumnya", nextc: "berikutnya", yes: "Tepat.", no: "Belum tepat.", score: "skor", sAll: " · siap lanjut ke plan berikutnya.", sSome: " · putar ulang trace, lalu baca bagian jebakan.",
      sheet: "lembar kerja", design: "lembar desain", aspect: "hal", notation: "notasi", pick: "Pilih contoh", parts: "Bagian kartu", dial: "dialek", lang: "bahasa", start: "Awal (Home)" },
    en: { week: "Week", lv: { Dasar: "Basic", Inti: "Core", Lanjut: "Advanced" }, watch: "watch", steps: "steps", code: "code", pits: "pitfalls", tryit: "try it", cmp: "compare",
      watchS: "step-by-step trace", stepsS: "works in any tool", pitsS: "the most common mistakes", trySub: "no AI · predict first, then click", cmpS: "similar plans, different questions",
      run: "Running example:", copy: "copy", copied: "copied ✓", back: "◀ back", next: "next ▶", play: "▶▶ play", pause: "⏸ pause", step: "step",
      hint: "The ← → arrow keys work too. Predict the next step before you press next.", silent: "no error", good: "✓ good habit", ex: "Exercise", show: "Show one correct answer",
      me: "this card", on: "builds on", to: "leads to", prev: "← previous", nextc: "next", yes: "Correct.", no: "Not quite.", score: "score", sAll: " · ready for the next plan.", sSome: " · replay the trace, then read the pitfalls.",
      sheet: "worksheet", design: "design sheet", aspect: "aspect", notation: "notation", pick: "Choose an example", parts: "Card sections", dial: "dialect", lang: "language", start: "Start (Home)" }
  };
  function u(k) { return U[LANG][k]; }

  /* ---------- syntax highlight ---------- */
  var SQLKW = "SELECT|FROM|WHERE|AND|OR|NOT|NULL|IS|IN|EXISTS|LEFT|RIGHT|INNER|OUTER|FULL|CROSS|NATURAL|JOIN|ON|USING|AS|GROUP|BY|HAVING|ORDER|ASC|DESC|LIMIT|OFFSET|FETCH|FIRST|ROWS|ONLY|DISTINCT|UNION|ALL|EXCEPT|MINUS|INSERT|INTO|VALUES|UPDATE|SET|DELETE|CREATE|TABLE|ALTER|DROP|ADD|MODIFY|COLUMN|RENAME|TO|PRIMARY|KEY|FOREIGN|REFERENCES|CONSTRAINT|UNIQUE|CHECK|DEFAULT|CASCADE|RESTRICT|NO|ACTION|BETWEEN|LIKE|CASE|WHEN|THEN|ELSE|END|BEGIN|DECLARE|IF|ELSEIF|RETURN|RETURNS|PROCEDURE|FUNCTION|TRIGGER|BEFORE|AFTER|FOR|EACH|ROW|NEW|OLD|CALL|OUT|INOUT|SIGNAL|SQLSTATE|MESSAGE_TEXT|DELIMITER|GRANT|REVOKE|PRIVILEGES|USER|ROLE|IDENTIFIED|WITH|OPTION|SHOW|GRANTS|EXECUTE|COMMIT|ROLLBACK|START|TRANSACTION|INT|INTEGER|VARCHAR|VARCHAR2|CHAR|DATE|DECIMAL|NUMBER|TEXT|ENUM|AUTO_INCREMENT|IDENTITY|GENERATED|ALWAYS|ENGINE|USE|DATABASE|INDEX|VIEW|REPLACE|RAISE_APPLICATION_ERROR|EXCEPTION|LOOP|WHILE|DO|ELSIF|COUNT|SUM|AVG|MIN|MAX|COALESCE|IFNULL|NVL|ROUND|CURDATE|SYSDATE|NOW|DUAL|LOCK|TABLES";
  var reSQL = new RegExp("\\b(" + SQLKW + ")\\b", "g");
  function inString(s, idx) { var q = null; for (var i = 0; i < idx; i++) { var c = s[i]; if (q) { if (c === q) q = null; } else if (c === "'" || c === '"') q = c; } return !!q; }
  function markText(h) {
    return h.replace(/\[\[?\s?([A-Za-z_ ]+?)\s?\]?\]/g, function (m) { return '<span class="ent">' + m + "</span>"; })
            .replace(/(^|[\s(,])_([^_\s][^\n]*?)_(?=[\s),.*-]|$)/g, '$1<span class="pk">$2</span>')
            .replace(/(^|\s)\/([a-z][^\/\n]*?)\/(?=[\s,.]|$)/g, '$1<span class="rel">$2</span>')
            .replace(/\(\(([^()]+)\)\)/g, '<span class="drv">(($1))</span>')
            .replace(/([A-Za-z_]+)\*/g, '<span class="fk">$1</span>*');
  }
  var reDAX = /\b(VAR|RETURN|CALCULATE|SUM|SUMX|AVERAGE|AVERAGEX|DIVIDE|FILTER|ALL|ALLEXCEPT|ALLSELECTED|VALUES|DISTINCTCOUNT|COUNTROWS|RELATED|SAMEPERIODLASTYEAR|DATEADD|TOTALYTD|DATESYTD|RANKX|TOPN|IF|BLANK|SELECTEDVALUE|KEEPFILTERS|REMOVEFILTERS|MAX|MIN|EVALUATE|SUMMARIZECOLUMNS|DEFINE|MEASURE|ORDER|BY|DESC|ASC|TRUE|FALSE|AND|OR|NOT)\b/g;
  function hl(line, lang) {
    if (lang === "text") return markText(esc(line));
    if (lang === "dax") {
      var ci = line.indexOf("//"), dc = "", dl = line; if (ci >= 0) { dc = line.slice(ci); dl = line.slice(0, ci); }
      return esc(dl).replace(/('[^']*'|&quot;[^&]*&quot;)/g, '<span class="st">$1</span>').replace(/(\[[^\]]+\])/g, '<span class="fn">$1</span>').replace(reDAX, '<span class="kw">$1</span>').replace(/(^|[^\w.$#])(\d+(?:\.\d+)?)\b/g, '$1<span class="num">$2</span>') + (dc ? '<span class="cm">' + esc(dc) + "</span>" : "");
    }
    var cmt = "", code = line, i, cmark = lang === "mongo" ? "//" : "--";
    i = code.indexOf(cmark);
    if (i >= 0 && !inString(code, i)) { cmt = code.slice(i); code = code.slice(0, i); }
    var parts = [], re = /('[^']*'|"[^"]*")/g, last = 0, m;
    while ((m = re.exec(code))) { parts.push([0, code.slice(last, m.index)]); parts.push([1, m[0]]); last = m.index + m[0].length; }
    parts.push([0, code.slice(last)]);
    var out = parts.map(function (p) {
      if (p[0]) return '<span class="st">' + esc(p[1]) + "</span>";
      var s = esc(p[1]);
      if (lang === "mongo") {
        return s.replace(/(\$[A-Za-z]+)/g, '<span class="op">$1</span>')
          .replace(/\b(db)\.([A-Za-z_]+)/g, '<span class="kw">$1</span>.<span class="fn">$2</span>')
          .replace(/\.(find|findOne|insertOne|insertMany|updateOne|updateMany|deleteOne|deleteMany|aggregate|countDocuments|sort|limit)\(/g, '.<span class="fn">$1</span>(')
          .replace(/\b(true|false|null|ObjectId|ISODate)\b/g, '<span class="nl">$1</span>')
          .replace(/(^|[^\w.$#])(\d+(?:\.\d+)?)\b/g, '$1<span class="num">$2</span>');
      }
      return s.replace(reSQL, function (k) { return k === "NULL" ? '<span class="nl">NULL</span>' : '<span class="kw">' + k + "</span>"; })
              .replace(/(^|[^\w.$#'])(\d+(?:\.\d+)?)\b/g, '$1<span class="num">$2</span>');
    }).join("");
    return out + (cmt ? '<span class="cm">' + esc(cmt) + "</span>" : "");
  }
  function codeLang(k) { return k === "mongo" ? "mongo" : (k === "text" || k === "pdi") ? "text" : k === "dax" ? "dax" : "sql"; }
  var mainLang = P.code && P.code.mongo ? "mongo" : (P.code && P.code.text && !P.code.mysql ? "text" : (P.code && P.code.dax && !P.code.mysql ? "dax" : "sql"));

  /* ---------- dialek ---------- */
  var codeKeys = Object.keys(P.code || {});
  function dname(k) { return { mysql: "MySQL", pg: "PostgreSQL", pdi: "Pentaho PDI", dax: "Power BI · DAX", text: u("notation") }[k] || k; }
  var DK = codeKeys.filter(function (k) { return k === "mysql" || k === "pg"; });
  var dialect = store("dwp-dialect");
  if (codeKeys.indexOf(dialect) < 0) dialect = codeKeys.indexOf("mysql") >= 0 ? "mysql" : codeKeys[0];
  function sqlDia() { return dialect === "pg" ? "pg" : (DK.indexOf(store("dwp-dialect")) >= 0 ? store("dwp-dialect") : "mysql"); }

  /* ---------- panel: tabel ASCII (konsol) atau tabel lembar kerja ---------- */
  function cell(v) { return v === null || v === undefined ? "NULL" : String(v); }
  function pad(s, w) { s = String(s); return s + new Array(Math.max(0, w - Array.from(s).length) + 1).join(" "); }
  var MK = { cur: "◀", match: "↔", keep: "✓", drop: "✗", bad: "✗", err: "✗", "new": "✎" };
  function capHTML(p, paper) {
    return '<div class="cap">' + (paper ? "" : "-- ") + "<b>" + esc(tr(p.t) || "") + "</b>" + (p.tag ? '<span class="tg ' + (p.tc || "") + '">' + esc(tr(p.tag)) + "</span>" : "") + "</div>";
  }
  function panelHTML(p, paper) {
    var mk = p.mk || [], rn = p.rn || {};
    if (p.erd) return '<div class="pn pn-erd">' + capHTML(p, paper) + erdSVG(p) + "</div>";
    if (p.flow) return '<div class="pn pn-flow">' + capHTML(p, paper) + flowSVG(p) + "</div>";
    if (p.bars) return '<div class="pn pn-bars">' + capHTML(p, paper) + barsSVG(p) + (p.foot ? '<div class="foot">' + esc(tr(p.foot)) + "</div>" : "") + "</div>";
    if (p.text != null) {
      var lines = String(tr(p.text)).split("\n");
      return '<div class="pn">' + capHTML(p, paper) + "<pre>" + lines.map(function (l, i) {
        var note = rn[i] ? '  <span class="mkr">' + esc(tr(rn[i])) + "</span>" : "";
        return '<span class="rw ' + (mk[i] || "") + '">' + (hl(l, p.hl || "text") || " ") + note + "</span>";
      }).join("") + "</pre></div>";
    }
    var cols = (p.cols || []).map(tr), rows = (p.rows || []).map(function (r) { return r.map(function (v) { return v === null || v === undefined ? v : tr(v); }); });
    if (paper) {
      var h = '<table class="sheet"><thead><tr>' + cols.map(function (c) { return "<th>" + esc(c) + "</th>"; }).join("") + (Object.keys(rn).length ? "<th></th>" : "") + "</tr></thead><tbody>";
      rows.forEach(function (r, i) {
        h += '<tr class="' + (mk[i] || "") + '">' + r.map(function (v) { return v === null || v === undefined ? '<td class="nul">NULL</td>' : "<td>" + esc(v) + "</td>"; }).join("") +
          (Object.keys(rn).length ? '<td class="note">' + (MK[mk[i]] ? MK[mk[i]] + " " : "") + esc(tr(rn[i]) || "") + "</td>" : "") + "</tr>";
      });
      h += "</tbody></table>";
      return '<div class="pn">' + capHTML(p, true) + '<div class="sheetwrap">' + h + "</div>" + (p.foot ? '<div class="foot">' + esc(tr(p.foot)) + "</div>" : "") + "</div>";
    }
    var w = cols.map(function (c, j) { var m = Array.from(String(c)).length; rows.forEach(function (r) { m = Math.max(m, Array.from(cell(r[j])).length); }); return m; });
    var sep = "+" + w.map(function (x) { return new Array(x + 3).join("-"); }).join("+") + "+";
    var head = "|" + cols.map(function (c, j) { return " " + esc(pad(c, w[j])) + " "; }).join("|") + "|";
    var body = rows.map(function (r, i) {
      var m = mk[i] || "";
      var line = "|" + r.map(function (v, j) { var s = esc(pad(cell(v), w[j])); return " " + (v === null || v === undefined ? '<span class="nul">' + s + "</span>" : s) + " "; }).join("|") + "|";
      var tail = (MK[m] ? " " + MK[m] : "") + (rn[i] ? " " + esc(tr(rn[i])) : "");
      return '<span class="rw ' + m + '">' + line + (tail ? '<span class="mkr">' + tail + "</span>" : "") + "</span>";
    }).join("");
    var foot = p.foot === false ? "" : '<span class="foot">' + esc(tr(p.foot) || (rows.length ? rows.length + (rows.length === 1 ? " row" : " rows") + " in set" : "Empty set")) + "</span>";
    return '<div class="pn">' + capHTML(p, false) + "<pre>" + sep + "\n" + head + "\n" + sep + "\n" + body + (rows.length ? sep + "\n" : "") + foot + "</pre></div>";
  }

  /* ---------- ERD notasi Chen (SVG) ---------- */
  function tw(s, px) { return Array.from(String(s)).length * (px || 7.3); }
  function shape(it) {
    if (it.k === "E") { var w = Math.max(96, tw(it.n, 8.6) + 30); return { w: w, h: 38 }; }
    if (it.k === "R") { var w2 = Math.max(110, tw(it.n, 7.6) + 54); return { w: w2, h: 52 }; }
    if (it.k === "A") { var w3 = Math.max(64, tw(it.n, 7.2) + 26); return { w: w3, h: 30 }; }
    return { w: tw(it.n), h: 16 };
  }
  function erdSVG(p) {
    var E = p.erd, items = E.items || [], map = {}, cls = {};
    items.forEach(function (it) { map[it.id] = it; });
    ["hi", "dim", "bad", "ok", "new"].forEach(function (k) { (p[k] || []).forEach(function (id) { cls[id] = k; }); });
    var lines = "", shapes = "", labels = "";
    function edge(a, b, cardAt, card, id, dbl) {
      var A = map[a], B = map[b]; if (!A || !B) return;
      var c = cls[id] || (cls[a] === "dim" || cls[b] === "dim" ? "dim" : "");
      var x1 = A.x, y1 = A.y, x2 = B.x, y2 = B.y;
      lines += '<line class="ln2 ' + c + '" x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '"' + (dbl ? ' stroke-width="4.5"' : "") + "/>" + (dbl ? '<line class="ln2 gap" x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '"/>' : "");
      if (card) {
        var t = 0.34, dx = x2 - x1, dy = y2 - y1, L = Math.sqrt(dx * dx + dy * dy) || 1;
        var px = x1 + dx * t - dy / L * 11, py = y1 + dy * t + dx / L * 11;
        labels += '<text class="card ' + c + '" x="' + px.toFixed(1) + '" y="' + (py + 4).toFixed(1) + '">' + esc(card) + "</text>";
      }
    }
    items.forEach(function (it) {
      if (it.k === "A" && it.of) edge(it.of, it.id, null, null, it.id);
      if (it.k === "L") edge(it.a, it.b, it.a, it.card, it.id, it.total);
    });
    items.forEach(function (it) {
      if (it.k === "L" || it.k === "P") return;
      var s = shape(it), c = cls[it.id] || "", x = it.x, y = it.y, g = "";
      if (it.k === "E") {
        g += '<rect x="' + (x - s.w / 2) + '" y="' + (y - s.h / 2) + '" width="' + s.w + '" height="' + s.h + '" rx="3"/>';
        if (it.weak) g += '<rect class="inner" x="' + (x - s.w / 2 + 4) + '" y="' + (y - s.h / 2 + 4) + '" width="' + (s.w - 8) + '" height="' + (s.h - 8) + '" rx="2"/>';
        g += '<text class="en" x="' + x + '" y="' + (y + 5) + '">' + esc(it.n) + "</text>";
      } else if (it.k === "R") {
        var pts = function (k) { return [x, y - s.h / 2 + k, x + s.w / 2 - k * 1.8, y, x, y + s.h / 2 - k, x - s.w / 2 + k * 1.8, y].join(","); };
        g += '<polygon points="' + pts(0) + '"/>' + (it.ident ? '<polygon class="inner" points="' + pts(5) + '"/>' : "");
        g += '<text class="rn" x="' + x + '" y="' + (y + 4) + '">' + esc(it.n) + "</text>";
      } else if (it.k === "A") {
        g += '<ellipse ' + (it.t === "derived" ? 'class="dash" ' : "") + 'cx="' + x + '" cy="' + y + '" rx="' + s.w / 2 + '" ry="' + s.h / 2 + '"/>';
        if (it.t === "multi") g += '<ellipse class="inner" cx="' + x + '" cy="' + y + '" rx="' + (s.w / 2 - 4) + '" ry="' + (s.h / 2 - 4) + '"/>';
        g += '<text class="an" x="' + x + '" y="' + (y + 4) + '">' + esc(it.n) + "</text>";
        if (it.t === "key" || it.t === "partial") { var uw = tw(it.n, 6.9) / 2; g += '<line class="ul' + (it.t === "partial" ? " dash" : "") + '" x1="' + (x - uw) + '" y1="' + (y + 8) + '" x2="' + (x + uw) + '" y2="' + (y + 8) + '"/>'; }
      } else if (it.k === "T") {
        g += '<text class="nt" x="' + x + '" y="' + y + '">' + esc(tr(it.n)) + "</text>";
      }
      shapes += '<g class="it ' + it.k + " " + c + '">' + g + "</g>";
    });
    return '<svg class="erd" viewBox="0 0 ' + E.w + " " + E.h + '" style="max-width:' + E.w + 'px" role="img" aria-label="ERD">' + lines + shapes + labels + "</svg>";
  }

  /* ---------- alur transformasi Pentaho (SVG) ---------- */
  var TY = { in: ["IN", "input"], tf: ["TF", "transform"], lk: ["LK", "lookup"], out: ["OUT", "output"], err: ["ERR", "reject"], dq: ["DQ", "validasi"], js: ["JS", "json"], csv: ["CSV", "csv"], db: ["DB", "table"] };
  function flowSVG(p) {
    var F = p.flow, nodes = F.nodes || [], map = {}, cls = {}, W = 168, H = 54, GX = 196, GY = 86;
    ["hi", "dim", "bad", "ok"].forEach(function (k) { (p[k] || []).forEach(function (id) { cls[id] = k; }); });
    var maxc = 0, maxr = 0;
    nodes.forEach(function (n) { n._x = 14 + n.c * GX; n._y = 14 + n.r * GY; map[n.id] = n; maxc = Math.max(maxc, n.c); maxr = Math.max(maxr, n.r); });
    var w = 14 + maxc * GX + W + 14, h = 14 + maxr * GY + H + 14, ed = "", nd = "";
    (F.edges || []).forEach(function (e) {
      var A = map[e[0]], B = map[e[1]]; if (!A || !B) return;
      var kind = e[3] || "", c = (cls[e[0]] === "dim" || cls[e[1]] === "dim") ? "dim" : (cls[e[0]] && cls[e[1]] && cls[e[1]] !== "dim" ? "hi" : "");
      var x1, y1, x2, y2, path, lx, ly, anc = "middle";
      if (B.r === A.r) { x1 = A.c < B.c ? A._x + W : A._x; y1 = A._y + H / 2; x2 = A.c < B.c ? B._x : B._x + W; y2 = y1; path = "M" + x1 + " " + y1 + " L" + x2 + " " + y2; lx = (x1 + x2) / 2; ly = y1 - 7; }
      else if (B.c === A.c) { x1 = A._x + W / 2; y1 = B.r > A.r ? A._y + H : A._y; x2 = x1; y2 = B.r > A.r ? B._y : B._y + H; path = "M" + x1 + " " + y1 + " L" + x2 + " " + y2; lx = x1 + 6; ly = (y1 + y2) / 2 + 4; anc = "start"; }
      else { x1 = A._x + W / 2; y1 = B.r > A.r ? A._y + H : A._y; y2 = B._y + H / 2; x2 = B.c > A.c ? B._x : B._x + W; path = "M" + x1 + " " + y1 + " L" + x1 + " " + y2 + " L" + x2 + " " + y2; lx = x1 + 8; ly = y2 - 7; anc = "start"; }
      ed += '<path class="ed ' + kind + " " + c + '" d="' + path + '" marker-end="url(#ar' + (kind === "err" ? "e" : "") + ')"/>';
      if (e[2]) ed += '<text class="el ' + kind + '" x="' + lx + '" y="' + ly + '" style="text-anchor:' + anc + '">' + esc(tr(e[2])) + "</text>";
    });
    nodes.forEach(function (n) {
      var t = TY[n.t] || ["·", n.t || ""], c = cls[n.id] || "";
      nd += '<g class="nd ' + c + '"><rect x="' + n._x + '" y="' + n._y + '" width="' + W + '" height="' + H + '" rx="8"/>' +
        '<rect class="ic" x="' + (n._x + 6) + '" y="' + (n._y + 6) + '" width="30" height="' + (H - 12) + '" rx="5"/><text class="il" x="' + (n._x + 21) + '" y="' + (n._y + H / 2 + 4) + '">' + t[0] + "</text>" +
        '<text x="' + (n._x + 102) + '" y="' + (n._y + 23) + '">' + esc(tr(n.n)) + '</text><text class="ty" x="' + (n._x + 102) + '" y="' + (n._y + 40) + '">' + esc(tr(n.s || t[1])) + "</text></g>";
    });
    var defs = '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#6f859c"/></marker><marker id="are" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#ff6b7f"/></marker></defs>';
    return '<svg class="flow" viewBox="0 0 ' + w + " " + h + '" style="max-width:' + w + 'px" role="img" aria-label="Pentaho">' + defs + ed + nd + "</svg>";
  }
  function fmtNum(v) { return typeof v === "number" ? v.toLocaleString("id-ID") : String(v); }
  function barsSVG(p) {
    var B = p.bars, rows = B.rows || [], mk = p.mk || [], max = 0, LW = B.lw || 150, BW = 300, RH = 26;
    rows.forEach(function (r) { max = Math.max(max, Math.abs(+r[1] || 0)); });
    var w = LW + BW + 110, h = rows.length * RH + 10, g = "";
    rows.forEach(function (r, i) {
      var v = +r[1] || 0, bw = max ? Math.max(2, BW * Math.abs(v) / max) : 0, y = 6 + i * RH;
      g += '<g class="' + (mk[i] || "") + '"><text class="lb" x="' + (LW - 8) + '" y="' + (y + 15) + '">' + esc(tr(r[0])) + '</text><rect x="' + LW + '" y="' + (y + 3) + '" width="' + bw.toFixed(1) + '" height="' + (RH - 9) + '" rx="3"/><text class="vl" x="' + (LW + bw + 8) + '" y="' + (y + 15) + '">' + esc(r[2] != null ? tr(r[2]) : fmtNum(v)) + "</text></g>";
    });
    return '<svg class="bars" viewBox="0 0 ' + w + " " + h + '" style="max-width:' + w + 'px" role="img"><line class="ax" x1="' + LW + '" y1="2" x2="' + LW + '" y2="' + (h - 2) + '"/>' + g + "</svg>";
  }

  /* ---------- baris sumber (prompt atau lembar) ---------- */
  function promptLines(src, lang, on, dia, db) {
    var lines = String(src).split("\n");
    return lines.map(function (l, i) {
      var pr;
      if (lang === "mongo") { var dp = (db || "perpustakaan") + "> "; pr = i ? pad("...", dp.length) : dp; }
      else if (lang === "text") pr = String(i + 1).padStart(2, " ") + "  ";
      else if (dia === "pg") pr = i ? "dwh-# " : "dwh=# ";
      else pr = i ? "    -> " : "mysql> ";
      var isOn = on && on.indexOf(i + 1) >= 0;
      return '<div class="ln' + (isOn ? " on" : "") + '"><span class="pr">' + esc(pr) + "</span><span>" + (hl(l, lang === "text" ? "text" : lang === "mongo" ? "mongo" : "sql") || " ") + "</span></div>";
    }).join("");
  }

  /* ---------- halaman ---------- */
  var vi = 0, step = 0, timer = null, score = 0, done = 0;
  var app = $("#app");
  function T() { return P.trace[vi]; }
  function srcFor(t) { return tr(sqlDia() === "pg" && t.srcPg ? t.srcPg : t.src); }
  function isPaper(t) { return t.lang === "text" || t.lang === "pdi"; }
  var isDesign = P.trace.every(isPaper);

  function page() {
    var g = GROUPS[P.group] || {}, html = "";
    document.documentElement.lang = LANG;
    document.title = P.id + " · " + tr(P.title) + " · DWBI Plans";
    html += '<div class="wrap"><div class="hero">';
    if (isDesign) html += '<div class="prompt"><b>✎</b> ' + esc(u("design")) + " · <i>" + u("week").toLowerCase() + "_" + (P.week < 10 ? "0" : "") + P.week + "</i> <span style='color:#5d7186'>· " + esc(P.group + " · " + tr(g.name || "")) + "</span></div>";
    else html += '<div class="prompt"><b>mysql&gt;</b> USE <i>dwh_segar</i>; <span style=\'color:#5d7186\'>-- ' + u("week").toLowerCase() + " " + P.week + " · " + esc(P.group + " · " + tr(g.name || "")) + "</span></div>";
    html += '<h1><span class="id">' + esc(P.id) + "</span>" + esc(tr(P.title)) + "</h1>";
    html += '<p class="sum">' + tr(P.sum) + "</p>";
    html += '<div class="meta"><span class="pill">' + u("week") + " " + P.week + '</span><span class="pill lv">' + esc(u("lv")[P.level] || P.level) + "</span>";
    (P.clues || []).forEach(function (c) { html += '<span class="clue">' + esc(tr(c)) + "</span>"; });
    html += "</div>";
    html += '<nav class="toc" aria-label="' + u("parts") + '"><a href="#lihat">01 ' + u("watch") + '</a><a href="#langkah">02 ' + u("steps") + '</a><a href="#kode">03 ' + u("code") + '</a><a href="#jebakan">04 ' + u("pits") + '</a><a href="#coba">05 ' + u("tryit") + '</a><a href="#banding">06 ' + u("cmp") + "</a></nav></div>";

    html += '<section class="s" id="lihat"><h2>01 · ' + u("watch") + " <span>" + u("watchS") + "</span></h2>";
    html += '<p class="runq" id="runq"></p>';
    if (P.trace.length > 1) html += '<div class="variants" role="group" aria-label="' + u("pick") + '">' + P.trace.map(function (t, i) { return '<button data-v="' + i + '" class="' + (t.bug ? "bug" : "") + '" aria-pressed="' + (i === vi) + '">' + esc(tr(t.label)) + "</button>"; }).join("") + "</div>";
    html += '<div class="term" id="term"><div class="bar"><span class="dots"><i></i><i></i><i></i></span><span class="ttl" id="ttl"></span><button data-copy="trace">' + u("copy") + "</button></div>";
    html += '<div class="body"><div class="q" id="tq"></div><div class="panels" id="tp"></div></div>';
    html += '<div class="narr" id="narr" aria-live="polite"><span class="k" id="nk">0</span><span id="nt"></span></div>';
    html += '<div class="ctl"><button id="b0" title="' + u("start") + '">⏮</button><button id="bp">' + u("back") + '</button><button id="bn" class="pri">' + u("next") + '</button><button id="bplay">' + u("play") + '</button><span class="cnt" id="cnt"></span><span class="bar2"><i id="prog"></i></span></div></div>';
    html += '<p class="hint">' + (P.traceNote ? tr(P.traceNote) + " " : "") + u("hint") + "</p></section>";

    html += '<section class="s" id="langkah"><h2>02 · ' + u("steps") + " <span>" + u("stepsS") + '</span></h2><div class="grid2"><ol class="st">';
    (P.steps || []).forEach(function (s) { html += "<li><b>" + tr(s[0]) + "</b><span>" + (tr(s[1]) || "") + "</span></li>"; });
    html += '</ol><div class="roles">';
    (P.roles || []).forEach(function (r) { html += '<div class="role"><span class="n">' + esc(tr(r[0])) + '</span><span class="t">' + esc(tr(r[1])) + "</span><div>" + tr(r[2]) + "</div></div>"; });
    if (P.aside) html += '<div class="box"><h3>' + esc(tr(P.aside[0])) + "</h3>" + tr(P.aside[1]) + "</div>";
    html += "</div></div></section>";

    html += '<section class="s" id="kode"><h2>03 · ' + u("code") + " <span>" + codeKeys.map(dname).join(" · ") + "</span></h2>";
    if (P.codeNote) html += '<p class="sub">' + tr(P.codeNote) + "</p>";
    html += '<div class="term code' + (codeKeys.length === 1 && codeKeys[0] === "text" ? " paper" : "") + '"><div class="bar"><span class="dots"><i></i><i></i><i></i></span><span class="ttl" id="cttl"></span>';
    if (codeKeys.length > 1) html += '<span class="tog" id="ctog">' + codeKeys.map(function (k) { return '<button data-d="' + k + '" aria-pressed="false">' + dname(k) + "</button>"; }).join("") + "</span>";
    html += '<button data-copy="code">' + u("copy") + '</button></div><div class="body" id="cbody"></div></div>';
    if (P.dialect && P.dialect.length) html += '<table class="dl"><thead><tr><th>' + u("aspect") + "</th><th>MySQL / MariaDB</th><th>PostgreSQL</th></tr></thead><tbody>" + P.dialect.map(function (r) { return "<tr><td>" + tr(r[0]) + '</td><td data-c="mysql">' + tr(r[1]) + '</td><td data-c="pg">' + tr(r[2]) + "</td></tr>"; }).join("") + "</tbody></table>";
    html += "</section>";

    html += '<section class="s" id="jebakan"><h2>04 · ' + u("pits") + " <span>" + u("pitsS") + '</span></h2><div class="pits">';
    (P.pits || []).forEach(function (p, i) {
      html += '<div class="pit">' + (p.silent ? '<span class="sil">' + u("silent") + "</span>" : "") + '<div class="no">#' + (i + 1) + "</div><h3>" + esc(tr(p.t)) + "</h3><p>" + tr(p.d) + "</p>" + (p.c ? "<pre>" + String(tr(p.c)).split("\n").map(function (l) { return hl(l, mainLang === "text" ? "sql" : mainLang); }).join("\n") + "</pre>" : "") + (p.f ? '<div class="fix">' + tr(p.f) + "</div>" : "") + "</div>";
    });
    if (P.good) html += '<div class="pit ok"><div class="no">' + u("good") + '</div><p style="margin-top:6px">' + tr(P.good) + "</p></div>";
    html += "</div></section>";

    html += '<section class="s" id="coba"><h2>05 · ' + u("tryit") + " <span>" + u("trySub") + '</span></h2><div class="qz" id="qz"></div><div class="score" id="score"></div>';
    if (P.ex) html += '<div class="box ex"><h3>' + u("ex") + '</h3><div style="color:var(--soft)">' + tr(P.ex[0]) + "</div><details><summary>" + u("show") + "</summary><pre>" + String(tr(P.ex[1])).split("\n").map(function (l) { return hl(l, mainLang); }).join("\n") + "</pre></details></div>";
    html += "</section>";

    html += '<section class="s" id="banding"><h2>06 · ' + u("cmp") + " <span>" + u("cmpS") + '</span></h2><div class="cmp">';
    (P.cmp || []).forEach(function (c) {
      var me = c.id === P.id, tag = me || !byId(c.id) ? "div" : "a";
      html += "<" + tag + ' class="cc' + (me ? " me" : "") + '"' + (tag === "a" ? ' href="' + href(c.id) + '"' : "") + '><div class="i">' + esc(c.id) + (me ? " · " + u("me") : "") + "</div><h3>" + esc(tr(c.t)) + "</h3>" + (c.c ? "<pre>" + esc(tr(c.c)) + "</pre>" : "") + "<p>" + tr(c.p) + "</p></" + tag + ">";
    });
    html += "</div>";
    var chain = "";
    function lnk(id) { var c = byId(id); return '<a href="' + href(id) + '">' + esc(id) + (c ? " " + esc(tr(c.title)) : "") + "</a>"; }
    if ((P.prev || []).length) chain += '<span class="lab">' + u("on") + "</span>" + P.prev.map(lnk).join("");
    chain += '<span class="me">' + esc(P.id) + "</span>";
    if ((P.next || []).length) chain += '<span class="lab">' + u("to") + "</span>" + P.next.map(lnk).join("");
    html += '<div class="chain">' + chain + "</div>";
    var idx = -1; CAT.forEach(function (c, i) { if (c.id === P.id) idx = i; });
    html += '<div class="pager">' + (idx > 0 ? '<a href="' + root + "plans/" + CAT[idx - 1].slug + '.html"><small>' + u("prev") + " · " + esc(CAT[idx - 1].id) + "</small>" + esc(tr(CAT[idx - 1].title)) + "</a>" : "<span></span>") + (idx >= 0 && idx < CAT.length - 1 ? '<a class="nx" href="' + root + "plans/" + CAT[idx + 1].slug + '.html"><small>' + u("nextc") + " · " + esc(CAT[idx + 1].id) + " →</small>" + esc(tr(CAT[idx + 1].title)) + "</a>" : "") + "</div>";
    html += "</section></div>";
    app.innerHTML = html;
    bind();
    drawCode(); drawTrace(); drawQuiz();
  }

  function drawTrace() {
    var t = T(), s = t.steps[step] || { l: [], m: "", p: [] }, paper = isPaper(t);
    $("#term").classList.toggle("paper", paper);
    $("#runq").innerHTML = u("run") + " <b>" + esc(tr(t.q)) + "</b>";
    $("#ttl").textContent = (t.lang === "pdi" ? "Spoon · " + (t.file || P.slug + ".ktr") : paper ? u("sheet") + " · " + (t.file || P.slug) : (sqlDia() === "pg" ? "psql · " + (t.db || "dwh_segar") : "mysql · " + (t.db || "dwh_segar") + "@localhost")) + "  ·  " + P.id;
    $("#tq").innerHTML = promptLines(srcFor(t), t.lang === "pdi" ? "text" : (t.lang || "sql"), s.l, sqlDia(), t.db);
    $("#tp").innerHTML = (s.p || []).map(function (p) { return panelHTML(p, paper); }).join("");
    $("#tp").style.display = (s.p || []).length ? "" : "none";
    $("#nt").innerHTML = tr(s.m); $("#nk").textContent = step + "/" + (t.steps.length - 1);
    $("#narr").classList.toggle("bad", !!s.bad);
    $("#cnt").textContent = u("step") + " " + step + " / " + (t.steps.length - 1);
    $("#prog").style.width = (t.steps.length > 1 ? (100 * step / (t.steps.length - 1)) : 100) + "%";
    $("#b0").disabled = $("#bp").disabled = step === 0;
    $("#bn").disabled = step >= t.steps.length - 1;
  }
  function go(n) { var L = T().steps.length; step = Math.max(0, Math.min(L - 1, n)); drawTrace(); }
  function stop() { if (timer) { clearInterval(timer); timer = null; var b = $("#bplay"); if (b) b.textContent = u("play"); } }

  function drawCode() {
    var src = tr(P.code[dialect]) || "", lang = codeLang(dialect);
    $("#cbody").innerHTML = String(src).split("\n").map(function (l, i) { return '<div class="ln"><span class="no">' + (i + 1) + "</span><span>" + (hl(l, lang) || " ") + "</span></div>"; }).join("");
    $("#cttl").textContent = P.slug + ({ text: ".txt", pdi: ".ktr.txt", dax: ".dax", pg: ".pg.sql", mysql: ".mysql.sql" }[dialect] || ".sql");
    $$("#ctog button,#dtog button").forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.d === dialect); });
    $$("table.dl td[data-c]").forEach(function (td) { td.classList.toggle("on", td.dataset.c === dialect); });
  }
  function setDialect(d) { if (codeKeys.indexOf(d) < 0) return; dialect = d; if (d === "mysql" || d === "pg") store("dwp-dialect", d); drawCode(); drawTrace(); }

  function drawQuiz() {
    var Q = P.quiz || []; score = 0; done = 0;
    $("#qz").innerHTML = Q.map(function (q, i) {
      return '<div class="qq" data-i="' + i + '"><div class="qt">' + (i + 1) + ". " + tr(q.q) + "</div>" + (q.c ? "<pre>" + String(tr(q.c)).split("\n").map(function (l) { return hl(l, mainLang); }).join("\n") + "</pre>" : "") + '<div class="opts">' + q.o.map(function (o, j) { return '<button data-j="' + j + '"><span class="L">' + "ABCD"[j] + "</span>" + esc(tr(o)) + "</button>"; }).join("") + '</div><div class="fb"></div></div>';
    }).join("");
    $$(".qq").forEach(function (d) {
      var q = Q[+d.dataset.i];
      $$(".opts button", d).forEach(function (b) {
        b.onclick = function () {
          var j = +b.dataset.j, ok = j === q.a;
          $$(".opts button", d).forEach(function (x, k) { x.disabled = true; if (k === q.a) x.classList.add("ok"); });
          if (!ok) b.classList.add("no");
          var fb = $(".fb", d); fb.innerHTML = '<b class="' + (ok ? "ok" : "no") + '">' + (ok ? (tr(q.yes) || u("yes")) : (tr(q.no) || u("no"))) + "</b> " + tr(q.ex); fb.classList.add("on");
          done++; if (ok) score++;
          if (done === Q.length) $("#score").textContent = u("score") + ": " + score + "/" + Q.length + (score === Q.length ? u("sAll") : u("sSome"));
        };
      });
    });
  }

  function bind() {
    $("#b0").onclick = function () { stop(); go(0); };
    $("#bp").onclick = function () { stop(); go(step - 1); };
    $("#bn").onclick = function () { stop(); go(step + 1); };
    $("#bplay").onclick = function () {
      if (timer) { stop(); return; }
      if (step >= T().steps.length - 1) go(0);
      $("#bplay").textContent = u("pause");
      timer = setInterval(function () { if (step >= T().steps.length - 1) { stop(); return; } go(step + 1); }, 1800);
    };
    $$(".variants button").forEach(function (b) {
      b.onclick = function () { stop(); $$(".variants button").forEach(function (x) { x.setAttribute("aria-pressed", x === b); }); vi = +b.dataset.v; go(0); };
    });
    $$("#ctog button").forEach(function (b) { b.onclick = function () { setDialect(b.dataset.d); }; });
    $$("[data-copy]").forEach(function (b) {
      b.onclick = function () {
        var txt = b.dataset.copy === "trace" ? srcFor(T()) : (tr(P.code[dialect]) || "");
        try { navigator.clipboard.writeText(txt).then(function () { b.textContent = u("copied"); setTimeout(function () { b.textContent = u("copy"); }, 1200); }, function () {}); } catch (e) {}
      };
    });
  }

  /* ---------- bilah atas: dialek dan bahasa ---------- */
  function topbar() {
    var dt = $("#dtog");
    if (dt) {
      if (DK.length > 1) {
        dt.innerHTML = DK.map(function (k) { return '<button data-d="' + k + '" aria-pressed="' + (k === dialect) + '">' + dname(k) + "</button>"; }).join("");
        $$("#dtog button").forEach(function (b) { b.onclick = function () { setDialect(b.dataset.d); }; });
        var lab = $("#dlab"); if (lab) lab.textContent = u("dial");
      } else { dt.parentNode.style.display = "none"; }
    }
    var lt = $("#ltog");
    if (lt) {
      lt.innerHTML = ["id", "en"].map(function (k) { return '<button data-l="' + k + '" aria-pressed="' + (k === LANG) + '">' + k.toUpperCase() + "</button>"; }).join("");
      $$("#ltog button").forEach(function (b) {
        b.onclick = function () { if (b.dataset.l === LANG) return; LANG = b.dataset.l; store("dbp-lang", LANG); stop(); page(); topbar(); i18nStatic(); };
      });
    }
  }
  function i18nStatic() { $$("[data-i18n]").forEach(function (el) { var v = el.getAttribute("data-" + LANG); if (v != null) el.innerHTML = v; }); }

  document.addEventListener("keydown", function (e) {
    if (e.target.closest && e.target.closest("input,textarea,select")) return;
    var tm = $("#term"); if (!tm) return;
    var r = tm.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) return;
    if (e.key === "ArrowRight") { stop(); go(step + 1); } else if (e.key === "ArrowLeft") { stop(); go(step - 1); } else if (e.key === "Home") { stop(); go(0); }
  });

  page(); topbar(); i18nStatic();
})();
