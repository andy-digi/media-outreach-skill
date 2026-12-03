// Run in Claude in Chrome's javascript_tool on an article page, then save the returned
// string to a file and convert it with:
//   fetch_page.py --from-browser saved.json --requested ARTICLE_URL --outdir WORKDIR/pages
// It returns only the page's byline, date and title fields and a short text excerpt.
// Query strings are stripped, which the browser extension requires before it returns data.
(() => {
  const strip = s => (s || '').replace(/\?[^\s"']*/g, '');
  const keep = /author|title|site_name|published|date|byl|parsely|twitter:data|og:url/i;
  const meta = {};
  document.querySelectorAll('meta').forEach(m => {
    const k = m.getAttribute('property') || m.getAttribute('name') || m.getAttribute('itemprop') || '';
    const v = m.getAttribute('content');
    if (k && v && keep.test(k) && !(k in meta)) meta[k] = strip(v).slice(0, 300);
  });
  const ld = [];
  document.querySelectorAll('script[type="application/ld+json"]').forEach(s => {
    try {
      const walk = o => {
        if (!o || typeof o !== 'object') return;
        if (Array.isArray(o)) return o.forEach(walk);
        if (o.datePublished || o.author) ld.push({
          datePublished: o.datePublished || '',
          author: [].concat(o.author || []).map(a => typeof a === 'string' ? a : (a && a.name) || '').filter(Boolean)
        });
        Object.values(o).forEach(walk);
      };
      walk(JSON.parse(s.textContent));
    } catch (e) {}
  });
  const text = strip((document.querySelector('article') || document.body).innerText.slice(0, 600));
  return JSON.stringify({url: strip(location.href), title: document.title, meta, ld: ld.slice(0, 3), text});
})()
