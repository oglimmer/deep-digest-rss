import { computed, onMounted, ref } from 'vue'
import { fetchFeeds } from '@/api/feeds'
import { fetchNews } from '@/api/news'
import { fetchTagGroup } from '@/api/tagGroups'
import type { NewsEntry } from '@/interfaces'
import type { SiteConfig } from './sites'

/** Loads today's news for one site's feed plus the shared front-page derivations. */
export function useSiteNews(site: SiteConfig) {
  const news = ref<NewsEntry[]>([])
  const error = ref('')
  const loading = ref(true)
  const activeTag = ref<string | null>(null)
  const openId = ref<number | null>(null)
  const now = new Date()

  const dateLabel = now.toLocaleDateString('de-DE', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  })

  const kicker = (n: NewsEntry) => n.tags[0] ?? 'Aktuell'

  // Today's most used first tags become the section navigation.
  const navTags = computed(() => {
    const count = new Map<string, number>()
    for (const n of news.value) count.set(kicker(n), (count.get(kicker(n)) ?? 0) + 1)
    return [...count.entries()]
      .filter(([, c]) => c > 1)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 8)
      .map(([t]) => t)
  })

  const visible = computed(() =>
    activeTag.value ? news.value.filter((n) => n.tags.includes(activeTag.value!)) : news.value,
  )
  const lead = computed(() => visible.value[0])
  const second = computed(() => visible.value.slice(1, 3))

  // After the top stories: topic blocks for tags with 3+ stories, the rest as a plain list.
  const blocks = computed(() => {
    const rest = visible.value.slice(3)
    if (activeTag.value) return [{ title: activeTag.value, items: rest }]
    const groups = new Map<string, NewsEntry[]>()
    for (const n of rest) groups.set(kicker(n), [...(groups.get(kicker(n)) ?? []), n])
    const topics = [...groups.entries()].filter(([, items]) => items.length >= 3)
    const loose = rest.filter((n) => !topics.some(([t]) => t === kicker(n)))
    return [
      ...topics.map(([title, items]) => ({ title, items })),
      ...(loose.length ? [{ title: 'Weitere Meldungen', items: loose }] : []),
    ]
  })

  const ticker = computed(() => news.value.slice(0, 12))
  const important = computed(() =>
    news.value
      .filter((n) => n.impactScope === 'global' || n.impactScope === 'international')
      .slice(0, 6),
  )

  const ago = (iso: string) => {
    const min = Math.round((now.getTime() - new Date(iso).getTime()) / 60000)
    if (min < 60) return `vor ${Math.max(min, 1)} Min`
    return `vor ${Math.round(min / 60)} Std`
  }

  const clock = (iso: string) =>
    new Date(iso).toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' })

  const toggle = (id: number) => (openId.value = openId.value === id ? null : id)

  const pickTag = (t: string | null) => {
    activeTag.value = t
    window.scrollTo({ top: 0 })
  }

  onMounted(async () => {
    try {
      const feed = (await fetchFeeds()).find((f) => f.url.includes(site.feedMatch))
      if (!feed) {
        error.value = `Kein ${site.name}-Feed gefunden.`
        return
      }
      const [items, groups] = await Promise.all([
        fetchNews(now, [feed.id]),
        // Without tag groups we still show the news, only unfiltered.
        fetchTagGroup(now).catch(() => ({}) as Record<string, string[]>),
      ])
      const excluded = new Set(site.excludeTags.flatMap((t) => groups[t] ?? []))
      news.value = items
        .filter((n) => !n.advertising && !n.tags.some((t) => excluded.has(t)))
        .sort((a, b) => b.createdOn.localeCompare(a.createdOn))
    } catch {
      error.value = 'Nachrichten konnten nicht geladen werden.'
    } finally {
      loading.value = false
    }
  })

  return {
    news,
    error,
    loading,
    activeTag,
    openId,
    dateLabel,
    kicker,
    navTags,
    visible,
    lead,
    second,
    blocks,
    ticker,
    important,
    ago,
    clock,
    toggle,
    pickTag,
  }
}
