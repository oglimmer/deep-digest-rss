<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { fetchFeeds } from '@/api/feeds'
import { fetchNews } from '@/api/news'
import { fetchTagGroup } from '@/api/tagGroups'
import { renderMarkdown } from '@/composables/useMarkdownRenderer'
import type { NewsEntry } from '@/interfaces'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()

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
    const feed = (await fetchFeeds()).find((f) => f.url.includes('spiegel.de'))
    if (!feed) {
      error.value = 'Kein Spiegel-Feed gefunden.'
      return
    }
    const [items, groups] = await Promise.all([
      fetchNews(now, [feed.id]),
      // Without tag groups we still show the news, only unfiltered.
      fetchTagGroup(now).catch(() => ({}) as Record<string, string[]>),
    ])
    const excluded = new Set(groups['Sports'] ?? [])
    news.value = items
      .filter((n) => !n.advertising && !n.tags.some((t) => excluded.has(t)))
      .sort((a, b) => b.createdOn.localeCompare(a.createdOn))
  } catch {
    error.value = 'Nachrichten konnten nicht geladen werden.'
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="rb">
    <header class="rb-head">
      <div class="rb-bar">
        <div class="rb-wrap rb-masthead">
          <button class="rb-logo" type="button" @click="pickTag(null)">SPIEGEL</button>
          <div class="rb-actions">
            <RouterLink to="/" class="rb-link">Alle Nachrichten</RouterLink>
            <button type="button" class="rb-btn" @click="auth.logout()">Abmelden</button>
          </div>
        </div>
      </div>
      <nav class="rb-nav" aria-label="Ressorts">
        <div class="rb-wrap rb-nav-row">
          <button type="button" :class="{ active: !activeTag }" @click="pickTag(null)">
            Startseite
          </button>
          <button
            v-for="t in navTags"
            :key="t"
            type="button"
            :class="{ active: activeTag === t }"
            @click="pickTag(t)"
          >
            {{ t }}
          </button>
          <span class="rb-date">{{ dateLabel }}</span>
        </div>
      </nav>
    </header>

    <div class="rb-wrap">
      <p v-if="loading" class="rb-info">Lädt …</p>
      <p v-else-if="error" class="rb-info">{{ error }}</p>
      <p v-else-if="!lead" class="rb-info">Heute noch keine Meldungen.</p>

      <div v-else class="rb-grid">
        <main class="rb-main">
          <article class="rb-lead">
            <span class="rb-kicker">{{ kicker(lead) }}</span>
            <h1>
              <a :href="lead.url" rel="noopener">{{ lead.title }}</a>
            </h1>
            <div class="rb-summary" v-html="renderMarkdown(lead.text)"></div>
            <span class="rb-time">{{ ago(lead.createdOn) }}</span>
          </article>

          <div class="rb-pair">
            <article v-for="n in second" :key="n.id" class="rb-card">
              <span class="rb-kicker">{{ kicker(n) }}</span>
              <h2>
                <a :href="n.url" rel="noopener">{{ n.title }}</a>
              </h2>
              <div class="rb-summary rb-clamp" v-html="renderMarkdown(n.text)"></div>
              <span class="rb-time">{{ ago(n.createdOn) }}</span>
            </article>
          </div>

          <section v-for="b in blocks" :key="b.title" class="rb-block">
            <h3 class="rb-block-title">{{ b.title }}</h3>
            <article v-for="n in b.items" :key="n.id" class="rb-row">
              <button type="button" class="rb-row-head" @click="toggle(n.id)">
                <span class="rb-row-kicker">{{ kicker(n) }}:</span>
                <span class="rb-row-title">{{ n.title }}</span>
                <span class="rb-time">{{ ago(n.createdOn) }}</span>
              </button>
              <div v-if="openId === n.id" class="rb-row-body">
                <div class="rb-summary" v-html="renderMarkdown(n.text)"></div>
                <a :href="n.url" rel="noopener" class="rb-more">Zum Artikel →</a>
              </div>
            </article>
          </section>
        </main>

        <aside class="rb-side">
          <section class="rb-box rb-ticker-box">
            <h3 class="rb-ticker-title">Neueste Meldungen</h3>
            <ol class="rb-ticker">
              <li v-for="n in ticker" :key="n.id">
                <span class="rb-clock">{{ clock(n.createdOn) }}</span>
                <a :href="n.url" rel="noopener">{{ n.title }}</a>
              </li>
            </ol>
          </section>
          <section v-if="important.length" class="rb-box">
            <h3 class="rb-box-title">Weltweit wichtig</h3>
            <ol class="rb-ranked">
              <li v-for="n in important" :key="n.id">
                <a :href="n.url" rel="noopener">{{ n.title }}</a>
              </li>
            </ol>
          </section>
        </aside>
      </div>
    </div>

    <footer class="rb-foot">
      <div class="rb-wrap">
        Rückblick · Zusammenfassungen aus dem Spiegel-Feed von news.oglimmer.com · Kein Angebot des
        SPIEGEL
      </div>
    </footer>
  </div>
</template>

<style scoped>
/* Look follows spiegel.de's front page: red masthead (#e64415), black serif
   headlines, gray kickers, sans teasers, red sticky headline ticker. */
.rb {
  --rb-accent: #e64415;
  --rb-ink: #000;
  --rb-muted: #6b6a69;
  --rb-line: #e4e4e4;
  /* Fallbacks for SpiegelSans / SpiegelSerif / SpiegelSlab. */
  --rb-sans: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
  --rb-serif: Charter, 'Iowan Old Style', Georgia, serif;
  min-height: 100vh;
  background: #fff;
  color: var(--rb-ink);
  font-family: var(--rb-sans);
}

/* Own light layout: don't take heading colors from the app's dark theme. */
.rb h1,
.rb h2,
.rb h3 {
  color: var(--rb-ink);
}

.rb a {
  color: inherit;
  text-decoration: none;
}

.rb a:hover {
  opacity: 0.7;
}

.rb button {
  font: inherit;
  color: inherit;
  background: none;
  border: none;
  padding: 0;
  cursor: pointer;
  text-align: left;
}

.rb-wrap {
  max-width: 1080px;
  margin: 0 auto;
  padding: 0 1.25rem;
}

/* Masthead: red bar, white wordmark, white bold links and button. */
.rb-head {
  position: sticky;
  top: 0;
  z-index: 10;
  background: #fff;
}

.rb-bar {
  background: var(--rb-accent);
}

.rb-masthead {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 80px;
}

.rb .rb-logo {
  font-family: var(--rb-serif);
  font-size: 2.2rem;
  font-weight: 800;
  letter-spacing: -0.04em;
  line-height: 1;
  color: #fff;
}

.rb-actions {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}

.rb .rb-link {
  font-size: 0.9rem;
  font-weight: 700;
  color: #fff;
  padding-bottom: 2px;
  border-bottom: 2px solid #fff;
}

.rb .rb-link:hover {
  opacity: 0.8;
}

.rb .rb-btn {
  background: #fff;
  color: var(--rb-accent);
  font-size: 0.85rem;
  font-weight: 700;
  padding: 0.55rem 0.95rem;
}

.rb .rb-btn:hover {
  opacity: 0.85;
}

/* Section nav: white bar, small black links, black underline when active. */
.rb-nav {
  background: #fff;
  border-bottom: 1px solid var(--rb-line);
}

.rb-nav-row {
  display: flex;
  align-items: center;
  gap: 1.25rem;
  min-height: 56px;
  overflow-x: auto;
  scrollbar-width: none;
}

.rb-nav-row button {
  white-space: nowrap;
  font-size: 0.88rem;
  font-weight: 500;
  padding: 1rem 0 0.85rem;
  border-bottom: 3px solid transparent;
}

.rb-nav-row button:hover {
  border-bottom-color: #bbb9b7;
}

.rb-nav-row button.active {
  border-bottom-color: var(--rb-ink);
}

.rb-date {
  margin-left: auto;
  align-self: center;
  white-space: nowrap;
  font-size: 0.78rem;
  color: var(--rb-muted);
}

/* Layout */
.rb-grid {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(0, 1fr);
  gap: 2.5rem;
  padding: 1.75rem 0 3rem;
}

/* Kickers are gray, headlines black serif, teasers sans — like the original. */
.rb-kicker {
  display: block;
  font-size: 0.78rem;
  font-weight: 700;
  color: var(--rb-muted);
  margin-bottom: 0.35rem;
}

.rb-time {
  font-size: 0.75rem;
  color: var(--rb-muted);
  white-space: nowrap;
}

.rb-summary {
  font-family: var(--rb-sans);
  font-size: 1.02rem;
  line-height: 1.7;
  color: #262626;
}

.rb-summary :deep(p) {
  margin: 0 0 0.5rem;
}

.rb-clamp {
  display: -webkit-box;
  -webkit-line-clamp: 4;
  line-clamp: 4;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* Lead story: huge extrabold serif headline. */
.rb-lead {
  padding-bottom: 1.5rem;
  border-bottom: 1px solid var(--rb-line);
}

.rb-lead h1 {
  font-family: var(--rb-serif);
  font-size: 2.8rem;
  font-weight: 800;
  line-height: 1.06;
  letter-spacing: -0.01em;
  margin: 0 0 0.9rem;
}

.rb-lead .rb-time {
  display: block;
  margin-top: 0.9rem;
}

.rb-pair {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.75rem;
  padding: 1.5rem 0;
  border-bottom: 1px solid var(--rb-line);
}

.rb-card h2 {
  font-family: var(--rb-serif);
  font-size: 1.45rem;
  font-weight: 800;
  line-height: 1.2;
  margin: 0 0 0.5rem;
}

.rb-card .rb-time {
  display: block;
  margin-top: 0.6rem;
}

/* Topic blocks: dense one-line teasers, bold black serif title. */
.rb-block {
  margin-top: 2rem;
}

.rb-block-title {
  font-family: var(--rb-serif);
  font-size: 1.1rem;
  font-weight: 800;
  margin: 0 0 0.25rem;
  padding-top: 0.4rem;
  border-top: 3px solid var(--rb-ink);
}

.rb-row {
  border-bottom: 1px solid var(--rb-line);
}

.rb .rb-row-head {
  display: block;
  width: 100%;
  padding: 0.75rem 0;
  line-height: 1.35;
}

.rb-row-kicker {
  color: var(--rb-muted);
  font-weight: 400;
  margin-right: 0.3rem;
}

.rb-row-title {
  font-weight: 700;
  margin-right: 0.5rem;
}

.rb-row-head .rb-time {
  font-weight: 400;
}

.rb-row-body {
  padding: 0 0 1rem;
}

.rb-more {
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--rb-accent) !important;
}

/* Sidebar: the whole column sticks, so both boxes move together. */
.rb-side {
  position: sticky;
  top: 148px; /* masthead 80px + nav 56px + gap */
  align-self: start;
  max-height: calc(100vh - 160px);
  overflow-y: auto;
}

.rb-box {
  margin-bottom: 2rem;
}

/* Red headline ticker, like the original "Schlagzeilen" bar. */
.rb-ticker-box {
  background: var(--rb-accent);
  color: #fff;
  padding: 1rem 1rem 1.25rem;
}

.rb-ticker-title {
  font-size: 0.88rem;
  font-weight: 800;
  color: #fff;
  margin: 0 0 0.75rem;
  padding-bottom: 0.75rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.4);
}

.rb-ticker li {
  font-size: 0.88rem;
  font-weight: 700;
  line-height: 1.35;
  padding: 0.6rem 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.35);
}

.rb-ticker li:last-child {
  border-bottom: none;
  padding-bottom: 0.1rem;
}

.rb-ticker .rb-clock {
  color: rgba(255, 255, 255, 0.8);
}

.rb-box-title {
  font-size: 0.95rem;
  font-weight: 800;
  margin: 0 0 0.5rem;
  padding-top: 0.4rem;
  border-top: 3px solid var(--rb-accent);
}

.rb-ticker,
.rb-ranked {
  list-style: none;
  margin: 0;
  padding: 0;
}

.rb-ranked li {
  font-size: 0.9rem;
  font-weight: 600;
  line-height: 1.35;
  padding: 0.6rem 0;
  border-bottom: 1px solid var(--rb-line);
}

.rb-clock {
  display: block;
  font-size: 0.75rem;
  font-weight: 700;
  color: var(--rb-accent);
}

.rb-ranked {
  counter-reset: rank;
}

.rb-ranked li {
  display: flex;
  gap: 0.75rem;
}

.rb-ranked li::before {
  counter-increment: rank;
  content: counter(rank);
  font-family: var(--rb-serif);
  font-size: 1.6rem;
  font-weight: 800;
  line-height: 1;
  color: var(--rb-accent);
  min-width: 1.2rem;
}

.rb-info {
  color: var(--rb-muted);
  padding: 3rem 0;
}

.rb-foot {
  border-top: 1px solid var(--rb-line);
  padding: 1.5rem 0 2.5rem;
  font-size: 0.75rem;
  color: var(--rb-muted);
}

@media (max-width: 820px) {
  .rb-masthead {
    min-height: 64px;
  }

  .rb-side {
    position: static;
    max-height: none;
    overflow: visible;
  }

  .rb-grid {
    grid-template-columns: 1fr;
    gap: 1rem;
  }

  .rb-lead h1 {
    font-size: 1.9rem;
  }

  .rb-pair {
    grid-template-columns: 1fr;
  }

  .rb-date {
    display: none;
  }
}
</style>
