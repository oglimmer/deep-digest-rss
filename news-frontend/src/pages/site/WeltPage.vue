<script setup lang="ts">
import { renderMarkdown } from '@/composables/useMarkdownRenderer'
import { useAuthStore } from '@/stores/auth'
import { useSiteNews } from './useSiteNews'
import { SITES } from './sites'

const auth = useAuthStore()
const {
  error, loading, activeTag, openId, dateLabel, kicker, navTags, lead, second, visible,
  ticker, ago, clock, toggle, pickTag,
} = useSiteNews(SITES.welt)
</script>

<template>
  <div class="wl">
    <header class="wl-head">
      <div class="wl-bar">
        <div class="wl-wrap wl-toprow">
          <button type="button" class="wl-logo" @click="pickTag(null)">WELT</button>
          <div class="wl-actions">
            <RouterLink to="/" class="wl-mini">Alle Nachrichten</RouterLink>
            <button type="button" class="wl-mini" @click="auth.logout()">Abmelden</button>
          </div>
        </div>
      </div>
      <nav class="wl-nav" aria-label="Ressorts">
        <div class="wl-wrap wl-nav-row">
          <button type="button" :class="{ active: !activeTag }" @click="pickTag(null)">Home</button>
          <button
            v-for="t in navTags"
            :key="t"
            type="button"
            :class="{ active: activeTag === t }"
            @click="pickTag(t)"
          >
            {{ t }}
          </button>
          <span class="wl-date">{{ dateLabel }}</span>
        </div>
      </nav>
    </header>

    <div class="wl-wrap">
      <p v-if="loading" class="wl-info">Lädt …</p>
      <p v-else-if="error" class="wl-info">{{ error }}</p>
      <p v-else-if="!lead" class="wl-info">Heute noch keine Meldungen.</p>

      <div v-else class="wl-grid">
        <main class="wl-main">
          <article class="wl-lead">
            <span class="wl-kicker">{{ kicker(lead) }}</span>
            <h1>
              <a :href="lead.url" rel="noopener">{{ lead.title }}</a>
            </h1>
            <div class="wl-summary" v-html="renderMarkdown(lead.text)"></div>
            <span class="wl-time">{{ ago(lead.createdOn) }}</span>
          </article>

          <div class="wl-cards">
            <article v-for="n in second" :key="n.id" class="wl-card">
              <span class="wl-kicker">{{ kicker(n) }}</span>
              <h2>
                <a :href="n.url" rel="noopener">{{ n.title }}</a>
              </h2>
              <div class="wl-summary" v-html="renderMarkdown(n.text)"></div>
              <span class="wl-time">{{ ago(n.createdOn) }}</span>
            </article>
          </div>

          <section class="wl-list">
            <h3 class="wl-list-title">Weitere Meldungen</h3>
            <article v-for="n in visible.slice(3)" :key="n.id" class="wl-row">
              <button type="button" class="wl-row-head" @click="toggle(n.id)">
                <span class="wl-row-kicker">{{ kicker(n) }}</span>
                <span class="wl-row-title">{{ n.title }}</span>
                <span class="wl-time">{{ ago(n.createdOn) }}</span>
              </button>
              <div v-if="openId === n.id" class="wl-row-body">
                <div class="wl-summary" v-html="renderMarkdown(n.text)"></div>
                <a :href="n.url" rel="noopener" class="wl-more">Zum Artikel →</a>
              </div>
            </article>
          </section>
        </main>

        <aside class="wl-side">
          <section v-if="ticker.length" class="wl-box">
            <h3 class="wl-box-title">Newsticker</h3>
            <ol class="wl-ticklist">
              <li v-for="n in ticker" :key="n.id">
                <span class="wl-clock">{{ clock(n.createdOn) }} Uhr</span>
                <a :href="n.url" rel="noopener">{{ n.title }}</a>
              </li>
            </ol>
          </section>
        </aside>
      </div>
    </div>

    <footer class="wl-foot">
      <div class="wl-wrap">{{ SITES.welt.footer }}</div>
    </footer>
  </div>
</template>

<style scoped>
/* welt.de front: solid dark-blue masthead with white WELT wordmark, serif
   headlines, red accents, card grid. */
.wl {
  --wl-blue: #003a70;
  --wl-red: #d0021b;
  --wl-ink: #1a1a1a;
  --wl-muted: #686868;
  --wl-line: #e3e3e3;
  --wl-serif: Charter, 'Iowan Old Style', Georgia, serif;
  min-height: 100vh;
  background: #fff;
  color: var(--wl-ink);
  font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
}

.wl h1,
.wl h2,
.wl h3 {
  color: var(--wl-ink);
}

.wl a {
  color: inherit;
  text-decoration: none;
}

.wl a:hover {
  color: var(--wl-blue);
}

.wl button {
  font: inherit;
  color: inherit;
  background: none;
  border: none;
  padding: 0;
  cursor: pointer;
  text-align: left;
}

.wl-wrap {
  max-width: 1080px;
  margin: 0 auto;
  padding: 0 1.25rem;
}

.wl-head {
  position: sticky;
  top: 0;
  z-index: 10;
  background: #fff;
}

.wl-bar {
  background: var(--wl-blue);
}

.wl-toprow {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 60px;
}

.wl button.wl-logo {
  font-size: 1.7rem;
  font-weight: 800;
  letter-spacing: 0.06em;
  color: #fff;
}

.wl-actions {
  display: flex;
  gap: 1.4rem;
}

.wl a.wl-mini,
.wl button.wl-mini {
  font-size: 0.82rem;
  font-weight: 700;
  color: rgba(255, 255, 255, 0.85);
}

.wl a.wl-mini:hover,
.wl button.wl-mini:hover {
  color: #fff;
}

.wl-nav {
  border-bottom: 1px solid var(--wl-line);
}

.wl-nav-row {
  display: flex;
  align-items: center;
  gap: 1.3rem;
  min-height: 44px;
  overflow-x: auto;
  scrollbar-width: none;
}

.wl-nav-row button {
  white-space: nowrap;
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--wl-ink);
}

.wl-nav-row button:hover {
  color: var(--wl-blue);
}

.wl-nav-row button.active {
  color: var(--wl-blue);
  border-bottom: 2px solid var(--wl-blue);
  padding-bottom: 2px;
}

.wl-date {
  margin-left: auto;
  font-size: 0.75rem;
  color: var(--wl-muted);
  white-space: nowrap;
}

.wl-grid {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(0, 1fr);
  gap: 2.5rem;
  padding: 1.75rem 0 3rem;
}

.wl-kicker {
  display: block;
  font-size: 0.75rem;
  font-weight: 700;
  color: var(--wl-red);
  margin-bottom: 0.4rem;
}

.wl-time {
  font-size: 0.75rem;
  color: var(--wl-muted);
}

.wl-summary {
  font-size: 0.95rem;
  line-height: 1.6;
  color: #444;
}

.wl-summary :deep(p) {
  margin: 0 0 0.5rem;
}

.wl-lead {
  padding-bottom: 1.5rem;
  border-bottom: 1px solid var(--wl-line);
}

.wl-lead h1 {
  font-family: var(--wl-serif);
  font-size: 2.3rem;
  font-weight: 800;
  line-height: 1.1;
  margin: 0 0 0.7rem;
}

.wl-lead .wl-time {
  display: block;
  margin-top: 0.9rem;
}

.wl-cards {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem;
  padding: 1.5rem 0;
  border-bottom: 1px solid var(--wl-line);
}

.wl-card h2 {
  font-family: var(--wl-serif);
  font-size: 1.2rem;
  font-weight: 800;
  line-height: 1.25;
  margin: 0 0 0.45rem;
}

.wl-card .wl-time {
  display: block;
  margin-top: 0.6rem;
}

.wl-list-title {
  font-size: 1rem;
  font-weight: 800;
  margin: 1.75rem 0 0.25rem;
  padding-top: 0.4rem;
  border-top: 3px solid var(--wl-blue);
}

.wl-row {
  border-bottom: 1px solid var(--wl-line);
}

.wl .wl-row-head {
  display: block;
  width: 100%;
  padding: 0.8rem 0;
  line-height: 1.35;
}

.wl-row-kicker {
  color: var(--wl-red);
  font-weight: 700;
  margin-right: 0.4rem;
}

.wl-row-title {
  font-family: var(--wl-serif);
  font-weight: 700;
  margin-right: 0.5rem;
}

.wl-row-body {
  padding: 0 0 1rem;
}

.wl-more {
  display: inline-block;
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--wl-blue) !important;
  margin-top: 0.5rem;
}

.wl-side {
  position: sticky;
  top: 120px;
  align-self: start;
  max-height: calc(100vh - 130px);
  overflow-y: auto;
}

.wl-box-title {
  font-size: 0.95rem;
  font-weight: 800;
  margin: 0 0 0.5rem;
  padding-top: 0.4rem;
  border-top: 3px solid var(--wl-red);
}

.wl-ticklist {
  list-style: none;
  margin: 0;
  padding: 0;
}

.wl-ticklist li {
  padding: 0.6rem 0;
  border-bottom: 1px solid var(--wl-line);
}

.wl-ticklist a {
  display: block;
  font-size: 0.88rem;
  font-weight: 700;
  line-height: 1.35;
}

.wl-clock {
  display: block;
  font-size: 0.72rem;
  font-weight: 700;
  color: var(--wl-red);
  margin-bottom: 0.1rem;
}

.wl-info {
  color: var(--wl-muted);
  padding: 3rem 0;
}

.wl-foot {
  border-top: 1px solid var(--wl-line);
  padding: 1.5rem 0 2.5rem;
  font-size: 0.75rem;
  color: var(--wl-muted);
}

@media (max-width: 820px) {
  .wl-grid {
    grid-template-columns: 1fr;
    gap: 1rem;
  }

  .wl-side {
    position: static;
    max-height: none;
  }

  .wl-cards {
    grid-template-columns: 1fr;
  }

  .wl-date {
    display: none;
  }
}
</style>
