export interface SiteConfig {
  /** Name shown in error messages. */
  name: string
  /** Substring matched against the feed URL to find this site's feed. */
  feedMatch: string
  /** Tag-group names whose articles are excluded on this site. */
  excludeTags: string[]
  /** Footer note. */
  footer: string
}

export const SITES = {
  spiegel: {
    name: 'Spiegel',
    feedMatch: 'spiegel.de',
    excludeTags: ['Sports'],
    footer:
      'Rückblick · Zusammenfassungen aus dem Spiegel-Feed von news.oglimmer.com · Kein Angebot des SPIEGEL',
  },
  zeit: {
    name: 'ZEIT ONLINE',
    feedMatch: 'zeit.de',
    excludeTags: [],
    footer:
      'Rückblick · Zusammenfassungen aus dem ZEIT-ONLINE-Feed von news.oglimmer.com · Kein Angebot der ZEIT',
  },
  heise: {
    name: 'heise online',
    feedMatch: 'heise.de',
    excludeTags: [],
    footer:
      'Rückblick · Zusammenfassungen aus dem heise-online-Feed von news.oglimmer.com · Kein Angebot von heise',
  },
  golem: {
    name: 'Golem.de',
    feedMatch: 'golem.de',
    excludeTags: [],
    footer:
      'Rückblick · Zusammenfassungen aus dem Golem-Feed von news.oglimmer.com · Kein Angebot von Golem.de',
  },
  tagesschau: {
    name: 'tagesschau',
    feedMatch: 'tagesschau.de',
    excludeTags: [],
    footer:
      'Rückblick · Zusammenfassungen aus dem tagesschau-Feed von news.oglimmer.com · Kein Angebot der tagesschau',
  },
  welt: {
    name: 'WELT',
    feedMatch: 'welt.de',
    excludeTags: [],
    footer:
      'Rückblick · Zusammenfassungen aus dem WELT-Feed von news.oglimmer.com · Kein Angebot der WELT',
  },
  faz: {
    name: 'F.A.Z.',
    feedMatch: 'faz.net',
    excludeTags: [],
    footer:
      'Rückblick · Zusammenfassungen aus dem FAZ-Feed von news.oglimmer.com · Kein Angebot der F.A.Z.',
  },
}
