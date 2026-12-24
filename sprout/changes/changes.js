/* Draws the change log from sprout/changes.json, the one file the apps and this page share (see sprout/CHANGES.md). */
(function () {
  const el = (tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; };
  const day = (iso) => {
    const d = new Date(iso + 'T00:00:00Z');
    return isNaN(d) ? iso : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
  };
  function section(release) {
    const id = 'v' + String(release.version).replace(/[^0-9A-Za-z]+/g, '-');
    const s = el('section', null, 'policy-section');
    s.id = id;
    const h = el('h2', 'Version ' + release.version);
    h.id = 'h-' + id;
    s.setAttribute('aria-labelledby', h.id);
    s.append(h);
    const when = el('p', null, 'policy-updated');
    if (release.date) { const t = el('time', day(release.date)); t.dateTime = release.date; when.append(t); }
    else when.textContent = 'Coming in the next update';
    s.append(when);
    // The main changes that have a picture of their own ("image:Name" is sprout/changes/img/Name.jpg; the app's drawn scenes have none here).
    const pictured = (release.highlights || []).filter((h) => /^image:[A-Za-z0-9_-]+$/.test(h.picture || ''));
    if (pictured.length) {
      const list = el('ul', null, 'changes-highlights');
      for (const h of pictured) {
        const figure = el('figure', null, 'changes-highlight');
        const img = el('img');
        img.src = 'sprout/changes/img/' + h.picture.slice(6) + '.jpg';
        img.alt = '';
        img.loading = 'lazy';
        img.width = 1360;
        img.height = 800;
        const caption = el('figcaption');
        caption.append(el('strong', h.title), el('span', h.body));
        figure.append(img, caption);
        const item = el('li');
        item.append(figure);
        list.append(item);
      }
      s.append(list);
    }
    for (const group of release.changes || []) {
      if (group.heading) s.append(el('h3', group.heading));
      const list = el('ul');
      for (const item of group.items || []) {
        const li = el('li');
        if (item.title) li.append(el('strong', item.title), ' ');
        li.append(item.text || '');
        list.append(li);
      }
      s.append(list);
    }
    return s;
  }
  document.addEventListener('DOMContentLoaded', async () => {
    const holder = document.getElementById('releases'), status = document.getElementById('releases-status');
    try {
      const answer = await fetch('sprout/changes.json', { cache: 'no-cache' });
      if (!answer.ok) throw new Error(answer.status);
      const releases = (await answer.json()).releases || [];
      if (!releases.length) { status.textContent = 'Nothing here yet.'; return; }
      status.remove();
      for (const release of releases) holder.append(section(release));
      // An address that ends in a version (…/changes/#v1-1) goes to it once it exists.
      if (location.hash.length > 1) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
    } catch (problem) {
      status.textContent = 'The change log could not be loaded. Please try again.';
    }
  });
})();
