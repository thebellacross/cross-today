// One- and two-digit fragments in older links represented tracks.
const numberedEdition = /^#\d{3,}$/;

export function editionHash(edition) {
  const digits = String(edition.catalog || '').match(/\d+$/)?.[0];
  if (digits) return '#' + digits.padStart(3, '0');
  return Number.isSafeInteger(edition.number) && edition.number >= 0
    ? '#' + String(edition.number).padStart(3, '0') : '';
}

export function listeningURL(href, edition, {share = false} = {}) {
  const url = new URL(href);
  url.pathname = url.pathname.replace(/\/index\.html$/, '/');
  url.hash = editionHash(edition);
  if (share) url.search = '';
  else {
    url.searchParams.delete('album');
    url.searchParams.delete('track');
  }
  return url;
}

export async function loadPublicEdition(href, read, identify) {
  const url = new URL(href);
  const hash = numberedEdition.test(url.hash) ? url.hash : '';
  const legacyId = url.searchParams.get('album');
  if (!hash && !legacyId) {
    const current = await read('/public/current');
    identify?.(current);
    return current;
  }
  const catalogue = await read('/public/catalog');
  const entry = catalogue.find(item => hash ? editionHash(item) === hash : item.id === legacyId);
  if (!entry) throw new Error('This edition is unavailable. Open Music to hear the current edition.');
  identify?.(entry);
  const unavailable = new Error(`Edition ${entry.catalog} is unavailable. Open Music to hear the current edition.`);
  if (entry.available === false) throw unavailable;
  let edition;
  try {
    edition = await read('/public/album/' + encodeURIComponent(entry.id));
  } catch (error) {
    if (error.status === 404) throw unavailable;
    throw error;
  }
  if (edition.id !== entry.id || editionHash(edition) !== editionHash(entry)) throw unavailable;
  return edition;
}

export function watchEditionNavigation() {
  window.addEventListener('hashchange', () => {
    if (!location.hash || /^#\d+$/.test(location.hash)) location.reload();
  });
}
