// Search the official PoE2 trade site from its own page (Claude in Chrome: javascript_tool). Paste one part at a time.
// Stop when the site shows its human check; the user passes it by hand.

// 1. Open a search. Edit q, then run. "No open suffix" only works as a "not" group; max 0 finds nothing.
{
  const E = 'explicit.stat_';
  const q = {
    status: {option: 'securable'}, type: 'Emerald',
    stats: [
      {type: 'not', filters: [{id: 'pseudo.pseudo_number_of_empty_suffix_mods', value: {min: 1}}, {id: E + '681332047'}]},
      {type: 'weight', value: {min: 28}, filters: [{id: E + '1852872083', value: {weight: 1}}, {id: E + '2843214518', value: {weight: 1}}]}
    ],
    filters: {misc_filters: {filters: {corrupted: {option: 'false'}}}}
  };
  const bytes = new Uint8Array(await new Response(new Blob([JSON.stringify(q)]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer());
  const code = btoa(String.fromCharCode(...bytes)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  setTimeout(() => { location.href = 'https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/' + code; }, 300);
}

// 2. Wait about 8 seconds, then read the rows. "[C]" marks a mod that is already crafted: such a jewel cannot be crafted again.
//    (explicit.stat_ filters also match crafted mods, so check this before you buy a base.)
{
  const page = document.body.innerText;
  const head = (page.match(/Showing[^\n]*|No results[^\n]*/) || [document.title])[0];
  const rows = [...document.querySelectorAll('.item-popup__content')].slice(0, 12).map(p => {
    let r = p;
    while (r.parentElement && !/listed /.test(r.innerText)) r = r.parentElement;
    const t = r.innerText, find = re => (t.match(re) || [])[1] || '';
    const mods = [...p.querySelectorAll('.item-mod')].map(e =>
      (/crafted/.test(e.className) ? '[C]' : '') + e.innerText.replace(/\s+/g, ' ').replace('increased ', ''));
    return [t.trim().split('\n')[0], mods.join('; '), find(/~(?:b\/o|price) ([^\n]+)/), find(/listed ([^\n]+)/)].join(' | ').slice(0, 330);
  });
  [head, ...rows];
}
