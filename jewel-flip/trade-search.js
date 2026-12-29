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

// 2. Wait about 8 seconds, then read the rows. Returns an array, because one long string is cut at 1,000 characters.
{
  const t = document.body.innerText, i = Math.max(t.indexOf('Showing'), t.indexOf('No results'));
  (i < 0 ? t.slice(0, 300) : t.slice(i)).split('Ignore Player').slice(0, 12).map(s =>
    s.replace(/Asking Price:|Travel to Hideout|Fee:\s*[\d,]+|\d+×[A-Za-z]+ Orb/g, '').replace(/\n\s*/g, ' / ').replace(/increased /g, '').slice(0, 330));
}
