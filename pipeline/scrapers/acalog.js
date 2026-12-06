async () => {
  const p = new URLSearchParams(location.search);
  const cat = p.get('catoid');
  const main = document.querySelector('td.block_content') || document.body;
  // walk the list page in document order, remembering the latest heading as the program type
  const items = []; let heading = '';
  const walker = document.createTreeWalker(main, NodeFilter.SHOW_ELEMENT);
  while (walker.nextNode()) {
    const el = walker.currentNode;
    if (/^H[1-6]$/.test(el.tagName) || (el.tagName === 'STRONG' && !el.closest('a'))) {
      const t = el.textContent.trim(); if (t && t.length < 80) heading = t;
    }
    if (el.tagName === 'A') {
      const h = el.getAttribute('href') || '';
      const m = h.match(/preview_(program|entity)\.php\?catoid=\d+&(?:amp;)?(poid|ent_oid)=(\d+)/);
      if (m && !items.some(i => i.href === h)) items.push({name: el.textContent.trim(), heading, href: h});
    }
  }
  const parse = h => new DOMParser().parseFromString(h, 'text/html');
  // entity pages (CMC departments) link to the real program pages; expand them
  const expanded = [];
  for (const it of items) {
    if (!/preview_entity/.test(it.href)) { expanded.push(it); continue; }
    try {
      const d = parse(await (await fetch('/' + it.href.replace(/^\//, ''))).text());
      d.querySelectorAll('a[href*="preview_program.php"]').forEach(a => {
        const name = a.textContent.trim(), href = a.getAttribute('href');
        if (/^courses in/i.test(name) || expanded.some(x => x.href === href)) return;
        expanded.push({name, heading: it.heading, dept: it.name, href});
      });
    } catch (e) {}
    await new Promise(r => setTimeout(r, 200));
  }
  items.length = 0; items.push(...expanded);
  const CODE = /\b([A-Z]{2,5})\s?(\d{2,3}[A-Z]{0,2})\b/g;
  const out = [];
  for (const it of items) {
    try {
      const d = parse(await (await fetch(it.href.startsWith('http') ? it.href : '/' + it.href.replace(/^\//, ''))).text());
      const body = d.querySelector('td.block_content') || d.body;
      const text = (body.textContent || '').replace(/\s+/g, ' ');
      const codes = [];
      for (const m of text.matchAll(CODE)) { const c = `${m[1]} ${m[2]}`; if (!codes.includes(c)) codes.push(c); }
      out.push({name: it.name, heading: it.heading, dept: it.dept || '', url: new URL(it.href, location.href).href, codes: codes.slice(0, 200), text: text.slice(0, 12000)});
    } catch (e) { out.push({name: it.name, heading: it.heading, err: String(e)}); }
    await new Promise(r => setTimeout(r, 250));
  }
  return out;
}
