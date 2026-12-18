<script setup lang="ts">
import { renderMarkdown } from '@/composables/useMarkdownRenderer'
import { useAuthStore } from '@/stores/auth'
import { useSiteNews } from './useSiteNews'
import { SITES } from './sites'

const auth = useAuthStore()
const {
  error, loading, activeTag, openId, dateLabel, kicker, navTags, lead, second, visible,
  ticker, ago, clock, toggle, pickTag,
} = useSiteNews(SITES.tagesschau)
</script>

<template>
  <div class="ts">
    <header class="ts-head">
      <div class="ts-wrap">
        <div class="ts-topline">
          <button type="button" class="ts-logo" @click="pickTag(null)">tagesschau</button>
          <div class="ts-actions">
            <RouterLink to="/" class="ts-mini">Alle Nachrichten</RouterLink>
            <button type="button" class="ts-mini" @click="auth.logout()">Abmelden</button>
          </div>
        </div>
      </div>
      <nav class="ts-nav" aria-label="Ressorts">
        <div class="ts-wrap ts-nav-row">
          <button type="button" :class="{ active: !activeTag }" @click="pickTag(null)">Startseite</button>
          <button
            v-for="t in navTags"
            :key="t"
            type="button"
            :class="{ active: activeTag === t }"
            @click="pickTag(t)"
          >
            {{ t }}
          </button>
          <span class="ts-date">{{ dateLabel }}</span>
        </div>
      </nav>
    </header>

    <div class="ts-wrap">
      <p v-if="loading" class="ts-info">Lädt …</p>
      <p v-else-if="error" class="ts-info">{{ error }}</p>
      <p v-else-if="!lead" class="ts-info">Heute noch keine Meldungen.</p>

      <div v-else class="ts-grid">
        <main class="ts-main">
          <article class="ts-lead">
            <span class="ts-kicker">{{ kicker(lead) }}</span>
            <h1>
              <a :href="lead.url" rel="noopener">{{ lead.title }}</a>
            </h1>
            <div class="ts-summary" v-html="renderMarkdown(lead.text)"></div>
            <span class="ts-time">{{ ago(lead.createdOn) }}</span>
          </article>

          <div class="ts-cards">
            <article v-for="n in second" :key="n.id" class="ts-card">
              <span class="ts-kicker">{{ kicker(n) }}</span>
              <h2>
                <a :href="n.url" rel="noopener">{{ n.title }}</a>
              </h2>
              <div class="ts-summary" v-html="renderMarkdown(n.text)"></div>
              <span class="ts-time">{{ ago(n.createdOn) }}</span>
            </article>
          </div>

          <section class="ts-list">
            <h3 class="ts-list-title">Weitere Meldungen</h3>
            <article v-for="n in visible.slice(3)" :key="n.id" class="ts-row">
              <button type="button" class="ts-row-head" @click="toggle(n.id)">
                <span class="ts-row-kicker">{{ kicker(n) }}</span>
                <span class="ts-row-title">{{ n.title }}</span>
                <span class="ts-time">{{ ago(n.createdOn) }}</span>
              </button>
              <div v-if="openId === n.id" class="ts-row-body">
                <div class="ts-summary" v-html="renderMarkdown(n.text)"></div>
                <a :href="n.url" rel="noopener" class="ts-more">Zum Artikel →</a>
              </div>
            </article>
          </section>
        </main>

        <aside class="ts-side">
          <section v-if="ticker.length" class="ts-box">
            <h3 class="ts-box-title">Neueste Meldungen</h3>
            <ol class="ts-ticklist">
              <li v-for="n in ticker" :key="n.id">
                <span class="ts-clock">{{ clock(n.createdOn) }}</span>
                <a :href="n.url" rel="noopener">{{ n.title }}</a>
              </li>
            </ol>
          </section>
        </aside>
      </div>
    </div>

    <footer class="ts-foot">
      <div class="ts-wrap">{{ SITES.tagesschau.footer }}</div>
    </footer>
  </div>
</template>

<style scoped>
/* tagesschau.de front: white masthead with navy lowercase wordmark, dark-blue nav
   bar, uppercase blue kickers, bold sans headlines, clean card grid. */
.ts {
  --ts-blue: #16386f;
  --ts-ink: #1a1a1a;
  --ts-muted: #686868;
  --ts-line: #e3e3e3;
  min-height: 100vh;
  background: #fff;
  color: var(--ts-ink);
  font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
}

.ts h1,
.ts h2,
.ts h3 {
  color: var(--ts-ink);
}

.ts a {
  color: inherit;
  text-decoration: none;
}

.ts a:hover {
  color: var(--ts-blue);
}

.ts button {
  font: inherit;
  color: inherit;
  background: none;
  border: none;
  padding: 0;
  cursor: pointer;
  text-align: left;
}

.ts-wrap {
  max-width: 1080px;
  margin: 0 auto;
  padding: 0 1.25rem;
}

.ts-head {
  position: sticky;
  top: 0;
  z-index: 10;
  background: #fff;
}

.ts-topline {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 72px;
}

.ts button.ts-logo {
  font-size: 1.7rem;
  font-weight: 800;
  color: var(--ts-blue);
  letter-spacing: -0.02em;
}

.ts-actions {
  display: flex;
  gap: 1.4rem;
}

.ts a.ts-mini,
.ts button.ts-mini {
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--ts-muted);
}

.ts a.ts-mini:hover,
.ts button.ts-mini:hover {
  color: var(--ts-blue);
}

.ts-nav {
  background: var(--ts-blue);
}

.ts-nav-row {
  display: flex;
  align-items: center;
  gap: 1.3rem;
  min-height: 44px;
  overflow-x: auto;
  scrollbar-width: none;
}

.ts-nav-row button {
  white-space: nowrap;
  font-size: 0.85rem;
  font-weight: 700;
  color: #fff;
  padding: 0.6rem 0;
  border-bottom: 2px solid transparent;
}

.ts-nav-row button.active {
  border-bottom-color: #fff;
}

.ts-date {
  margin-left: auto;
  font-size: 0.75rem;
  color: rgba(255, 255, 255, 0.8);
  white-space: nowrap;
}

.ts-grid {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(0, 1fr);
  gap: 2.5rem;
  padding: 1.75rem 0 3rem;
}

.ts-kicker {
  display: block;
  font-size: 0.72rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--ts-blue);
  margin-bottom: 0.4rem;
}

.ts-time {
  font-size: 0.75rem;
  color: var(--ts-muted);
}

.ts-summary {
  font-size: 0.95rem;
  line-height: 1.6;
  color: #444;
}

.ts-summary :deep(p) {
  margin: 0 0 0.5rem;
}

.ts-lead {
  padding-bottom: 1.5rem;
  border-bottom: 1px solid var(--ts-line);
}

.ts-lead h1 {
  font-size: 2.1rem;
  font-weight: 800;
  line-height: 1.15;
  letter-spacing: -0.01em;
  margin: 0 0 0.7rem;
}

.ts-lead .ts-time {
  display: block;
  margin-top: 0.9rem;
}

.ts-cards {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem;
  padding: 1.5rem 0;
  border-bottom: 1px solid var(--ts-line);
}

.ts-card h2 {
  font-size: 1.1rem;
  font-weight: 800;
  line-height: 1.3;
  margin: 0 0 0.45rem;
}

.ts-card .ts-time {
  display: block;
  margin-top: 0.6rem;
}

.ts-list-title {
  font-size: 1rem;
  font-weight: 800;
  margin: 1.75rem 0 0.25rem;
  padding-top: 0.4rem;
  border-top: 3px solid var(--ts-blue);
}

.ts-row {
  border-bottom: 1px solid var(--ts-line);
}

.ts .ts-row-head {
  display: block;
  width: 100%;
  padding: 0.8rem 0;
  line-height: 1.35;
}

.ts-row-kicker {
  font-size: 0.72rem;
  font-weight: 800;
  text-transform: uppercase;
  color: var(--ts-blue);
  margin-right: 0.4rem;
}

.ts-row-title {
  font-weight: 700;
  margin-right: 0.5rem;
}

.ts-row-body {
  padding: 0 0 1rem;
}

.ts-more {
  display: inline-block;
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--ts-blue) !important;
  margin-top: 0.5rem;
}

.ts-side {
  position: sticky;
  top: 130px;
  align-self: start;
  max-height: calc(100vh - 140px);
  overflow-y: auto;
}

.ts-box-title {
  font-size: 0.95rem;
  font-weight: 800;
  margin: 0 0 0.5rem;
  padding-top: 0.4rem;
  border-top: 3px solid var(--ts-blue);
}

.ts-ticklist {
  list-style: none;
  margin: 0;
  padding: 0;
}

.ts-ticklist li {
  padding: 0.6rem 0;
  border-bottom: 1px solid var(--ts-line);
}

.ts-ticklist a {
  display: block;
  font-size: 0.88rem;
  font-weight: 700;
  line-height: 1.35;
}

.ts-clock {
  display: block;
  font-size: 0.72rem;
  color: var(--ts-blue);
  font-weight: 700;
  margin-bottom: 0.1rem;
}

.ts-info {
  color: var(--ts-muted);
  padding: 3rem 0;
}

.ts-foot {
  border-top: 1px solid var(--ts-line);
  padding: 1.5rem 0 2.5rem;
  font-size: 0.75rem;
  color: var(--ts-muted);
}

@media (max-width: 820px) {
  .ts-grid {
    grid-template-columns: 1fr;
    gap: 1rem;
  }

  .ts-side {
    position: static;
    max-height: none;
  }

  .ts-cards {
    grid-template-columns: 1fr;
  }

  .ts-date {
    display: none;
  }
}
</style>
