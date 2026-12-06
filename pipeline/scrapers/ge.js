async () => {
  const pages = {
    CM: 'https://catalog.claremontmckenna.edu/content.php?catoid=43&navoid=9136',
    SC: 'https://catalog.scrippscollege.edu/content.php?catoid=37&navoid=4665',
    HM: 'https://catalog.hmc.edu/content.php?catoid=28&navoid=1446',
    PZ: 'https://catalog.pitzer.edu/content.php?catoid=36&navoid=2521'
  };
  const out = {};
  for (const [k, u] of Object.entries(pages)) {
    try {
      const h = await (await fetch(u, {credentials: 'include'})).text();
      const d = new DOMParser().parseFromString(h, 'text/html');
      out[k] = ((d.querySelector('td.block_content') || d.body).textContent || '').replace(/\s+/g, ' ').slice(0, 30000);
    } catch (e) { out[k] = 'ERR ' + e; }
  }
  return out;
}
