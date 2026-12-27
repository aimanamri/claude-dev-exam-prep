// Study notes: Markdown → sections for the notes pages. No dependencies.
// Supports what the notes files use: headings, lists (nested), tables, quotes, code blocks, links.
(function (global) {
  "use strict";

  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const FENCE = /^\s*```/;
  const LIST = /^(\s*)([-*]|\d+\.)\s+(.*)$/;
  const isTable = (lines, i) => /^\s*\|/.test(lines[i]) && /^\s*\|[\s:|-]+\|\s*$/.test(lines[i + 1] || "");

  /**
   * Convert inline Markdown to HTML. All other HTML is escaped.
   * @param {string} s
   * @param {(target: string) => (string|null)} [wiki] Gives the href for an Obsidian link, or null for plain text.
   * @returns {string}
   */
  function inline(s, wiki) {
    const held = [];
    const hold = (html) => "\u0000" + (held.push(html) - 1) + "\u0000";
    s = String(s)
      .replace(/`([^`]+)`/g, (m, c) => hold("<code>" + esc(c) + "</code>"))
      .replace(/\[\[([^\]|]+)(?:\|([^\]]+))?\]\]/g, (m, target, label) => {
        const href = wiki && wiki(target.trim());
        return href ? hold(`<a href="${esc(href)}">${esc(label || target)}</a>`) : label || target;
      })
      .replace(/\]\((https:\/\/[^\s)]+)\)/g, (m, url) => "]" + hold(esc(url)));
    s = esc(s)
      .replace(/\[([^\]]+)\]\u0000(\d+)\u0000/g, (m, label, i) => `<a href="${held[i]}" target="_blank" rel="noopener">${label}<span class="sr-only"> (opens in a new tab)</span></a>`)
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/(^|[^*\w])\*(?!\s)(.+?)\*(?!\w)/g, "$1<em>$2</em>");
    return s.replace(/\u0000(\d+)\u0000/g, (m, i) => held[i]);
  }

  function list(rows, wiki) {
    // rows: [{ indent, ordered, start, text }]. Deeper rows belong to the row above them.
    let out = "", i = 0;
    while (i < rows.length) {
      const { indent, ordered, start } = rows[i];
      const tag = ordered ? "ol" : "ul";
      out += ordered && start !== 1 ? `<ol start="${start}">` : `<${tag}>`;
      while (i < rows.length && rows[i].indent <= indent && rows[i].ordered === ordered) {
        const text = rows[i].text.replace(/^\[[ x]\]\s+/, "☐ ");
        const kids = [];
        i++;
        while (i < rows.length && rows[i].indent > indent) kids.push(rows[i++]);
        out += "<li>" + inline(text, wiki) + (kids.length ? list(kids, wiki) : "") + "</li>";
      }
      out += `</${tag}>`;
    }
    return out;
  }

  const cells = (line) => line.trim().replace(/^\||\|$/g, "").split("|").map((c) => c.trim());

  /**
   * Convert a block of Markdown to HTML.
   * @param {string[]} lines
   * @param {number} shift Levels to add to each heading, so that the page outline stays correct.
   * @param {(target: string) => (string|null)} [wiki]
   * @returns {string}
   */
  function blocks(lines, shift, wiki) {
    let out = "", para = [], i = 0;
    const flush = () => { if (para.length) out += "<p>" + para.map((p) => inline(p, wiki)).join("<br>") + "</p>"; para = []; };
    while (i < lines.length) {
      const l = lines[i];
      const h = l.match(/^(#{1,6})\s+(.*)$/);
      if (FENCE.test(l)) {
        flush(); const buf = []; i++;
        while (i < lines.length && !FENCE.test(lines[i])) buf.push(lines[i++]);
        i++; out += `<pre tabindex="0"><code>${esc(buf.join("\n"))}</code></pre>`;
      } else if (h) {
        flush(); const n = Math.min(6, h[1].length + shift);
        out += `<h${n}>${inline(h[2], wiki)}</h${n}>`; i++;
      } else if (/^\s*-{3,}\s*$/.test(l)) { flush(); i++; }
      else if (/^>/.test(l)) {
        flush(); const buf = [];
        while (i < lines.length && /^>/.test(lines[i])) buf.push(lines[i++].replace(/^>\s?/, ""));
        out += "<blockquote>" + blocks(buf, shift, wiki) + "</blockquote>";
      } else if (isTable(lines, i)) {
        flush(); const head = cells(l); i += 2;
        out += `<div class="table-wrap" tabindex="0" role="region" aria-label="Table"><table><thead><tr>${head.map((c) => `<th scope="col">${inline(c, wiki)}</th>`).join("")}</tr></thead><tbody>`;
        while (i < lines.length && /^\s*\|/.test(lines[i])) out += "<tr>" + cells(lines[i++]).map((c) => `<td>${inline(c, wiki)}</td>`).join("") + "</tr>";
        out += "</tbody></table></div>";
      } else if (LIST.test(l)) {
        flush(); const rows = [];
        while (i < lines.length) {
          const m = lines[i].match(LIST);
          if (m) rows.push({ indent: m[1].length, ordered: /\d/.test(m[2]), start: parseInt(m[2], 10) || 1, text: m[3] });
          else if (rows.length && /^\s+\S/.test(lines[i]) && !FENCE.test(lines[i])) rows[rows.length - 1].text += " " + lines[i].trim();
          else break;
          i++;
        }
        out += list(rows, wiki);
      } else if (!l.trim()) { flush(); i++; }
      else { para.push(l); i++; }
    }
    flush();
    return out;
  }

  /**
   * Split one notes file into an introduction and its sections.
   * A "#" heading with no text of its own (for example a module name) becomes a group label.
   * @param {string} content Markdown text.
   * @param {(target: string) => (string|null)} [wiki]
   * @returns {{intro: string, items: {group: boolean, title: string, html: string}[]}}
   */
  function parse(content, wiki) {
    const lines = content.replace(/\r/g, "").replace(/<!--[\s\S]*?-->/g, "").split("\n").filter((l) => !/^> ?(⬅️|🏠)/u.test(l));
    const parts = [{ level: 0, title: "", body: [] }];
    let code = false;
    lines.forEach((l) => {
      if (FENCE.test(l)) code = !code;
      const h = !code && l.match(/^(#{1,2})\s+(.*)$/);
      if (h) parts.push({ level: h[1].length, title: h[2], body: [] });
      else parts[parts.length - 1].body.push(l);
    });
    const hasText = (p) => p.body.some((l) => l.trim() && !/^\s*-{3,}\s*$/.test(l));
    // The first "#" heading is the page title; the page shows the title from quiz.config.json.
    const intro = parts.splice(0, parts[1] && parts[1].level === 1 ? 2 : 1).flatMap((p) => p.body);
    const shift = parts.some((p) => p.level === 1 && !hasText(p)) ? 1 : 0;
    return {
      intro: blocks(intro, 1, wiki),
      items: parts.map((p) => {
        const group = p.level === 1 && !hasText(p);
        return { group, level: group ? 2 : 2 + shift, title: inline(p.title, wiki), html: group ? "" : blocks(p.body, shift, wiki) };
      }),
    };
  }

  global.StudyNotes = { parse };
})(typeof window !== "undefined" ? window : globalThis);
