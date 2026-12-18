<script setup lang="ts">
import { renderMarkdown } from '@/composables/useMarkdownRenderer'
import { useAuthStore } from '@/stores/auth'
import { useSiteNews } from './useSiteNews'
import { SITES } from './sites'

const auth = useAuthStore()
const {
  error, loading, activeTag, openId, dateLabel, kicker, navTags, lead, visible,
  ticker, ago, clock, toggle, pickTag,
} = useSiteNews(SITES.golem)
</script>

<template>
  <div class="gl">
    <header class="gl-head">
      <div class="gl-topbar">
        <div class="gl-wrap gl-toprow">
          <button type="button" class="gl-logo" @click="pickTag(null)">Golem.de</button>
          <div class="gl-actions">
            <RouterLink to="/" class="gl-mini">Alle Nachrichten</RouterLink>
            <button type="button" class="gl-mini" @click="auth.logout()">Abmelden</button>
          </div>
        </div>
      </div>
      <nav class="gl-nav" aria-label="Ressorts">
        <div class="gl-wrap gl-nav-row">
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
          <span class="gl-date">{{ dateLabel }}</span>
        </div>
      </nav>
    </header>

    <div class="gl-wrap">
      <p v-if="loading" class="gl-info">Lädt …</p>
      <p v-else-if="error" class="gl-info">{{ error }}</p>
      <p v-else-if="!lead" class="gl-info">Heute noch keine Meldungen.</p>

      <div v-else class="gl-grid">
        <main class="gl-main">
          <article class="gl-lead">
            <h1>
              <a :href="lead.url" rel="noopener">{{ lead.title }}</a>
            </h1>
            <p class="gl-meta">{{ kicker(lead) }} · {{ ago(lead.createdOn) }}</p>
            <div class="gl-summary" v-html="renderMarkdown(lead.text)"></div>
          </article>

          <section class="gl-list">
            <h3 class="gl-list-title">Aktuelle Artikel</h3>
            <article v-for="n in visible.slice(1)" :key="n.id" class="gl-row">
              <button type="button" class="gl-row-head" @click="toggle(n.id)">
                <h2 class="gl-row-title">
                  <a :href="n.url" rel="noopener">{{ n.title }}</a>
                </h2>
                <p class="gl-meta">{{ kicker(n) }} · {{ ago(n.createdOn) }}</p>
              </button>
              <div v-if="openId === n.id" class="gl-row-body">
                <div class="gl-summary" v-html="renderMarkdown(n.text)"></div>
                <a :href="n.url" rel="noopener" class="gl-more">Zum Artikel →</a>
              </div>
            </article>
          </section>
        </main>

        <aside class="gl-side">
          <section v-if="ticker.length" class="gl-box">
            <h3 class="gl-box-title">Neueste Meldungen</h3>
            <ol class="gl-ticklist">
              <li v-for="n in ticker" :key="n.id">
                <span class="gl-clock">{{ clock(n.createdOn) }} Uhr</span>
                <a :href="n.url" rel="noopener">{{ n.title }}</a>
              </li>
            </ol>
          </section>
        </aside>
      </div>
    </div>

    <footer class="gl-foot">
      <div class="gl-wrap">{{ SITES.golem.footer }}</div>
    </footer>
  </div>
</template>

<style scoped>
/* golem.de front: black top bar with white wordmark, light page, blue link
   headlines with gray meta lines, thin separators, sans throughout. */
.gl {
  --gl-blue: #0a5c9e;
  --gl-ink: #1a1a1a;
  --gl-muted: #7a7a7a;
  --gl-line: #e0e0e0;
  min-height: 100vh;
  background: #fff;
  color: var(--gl-ink);
  font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
}

.gl h1,
.gl h2,
.gl h3 {
  color: var(--gl-ink);
}

.gl a {
  color: inherit;
  text-decoration: none;
}

.gl a:hover {
  color: var(--gl-blue);
}

.gl button {
  font: inherit;
  color: inherit;
  background: none;
  border: none;
  padding: 0;
  cursor: pointer;
  text-align: left;
}

.gl-wrap {
  max-width: 1080px;
  margin: 0 auto;
  padding: 0 1.25rem;
}

.gl-head {
  position: sticky;
  top: 0;
  z-index: 10;
  background: #fff;
}

.gl-topbar {
  background: #1b1b1b;
}

.gl-toprow {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 52px;
}

.gl button.gl-logo {
  font-size: 1.35rem;
  font-weight: 800;
  color: #fff;
  letter-spacing: -0.01em;
}

.gl-actions {
  display: flex;
  gap: 1.4rem;
}

.gl a.gl-mini,
.gl button.gl-mini {
  font-size: 0.8rem;
  font-weight: 700;
  color: #cfcfcf;
}

.gl a.gl-mini:hover,
.gl button.gl-mini:hover {
  color: #fff;
}

.gl-nav {
  border-bottom: 1px solid var(--gl-line);
}

.gl-nav-row {
  display: flex;
  align-items: center;
  gap: 1.3rem;
  min-height: 44px;
  overflow-x: auto;
  scrollbar-width: none;
}

.gl-nav-row button {
  white-space: nowrap;
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--gl-blue);
}

.gl-nav-row button.active {
  color: var(--gl-ink);
  text-decoration: underline;
}

.gl-date {
  margin-left: auto;
  font-size: 0.75rem;
  color: var(--gl-muted);
  white-space: nowrap;
}

.gl-grid {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(0, 1fr);
  gap: 2.5rem;
  padding: 1.75rem 0 3rem;
}

.gl-meta {
  font-size: 0.78rem;
  color: var(--gl-muted);
  margin: 0;
}

.gl-summary {
  font-size: 0.95rem;
  line-height: 1.6;
  color: #444;
}

.gl-summary :deep(p) {
  margin: 0 0 0.5rem;
}

.gl-lead {
  padding-bottom: 1.5rem;
  border-bottom: 1px solid var(--gl-line);
}

.gl-lead h1 {
  font-size: 1.8rem;
  font-weight: 800;
  line-height: 1.2;
  margin: 0 0 0.5rem;
}

.gl-lead h1 a {
  color: var(--gl-blue);
}

.gl-lead .gl-summary {
  margin-top: 0.8rem;
}

.gl-list-title {
  font-size: 1rem;
  font-weight: 800;
  margin: 1.75rem 0 0.25rem;
  padding-top: 0.4rem;
  border-top: 2px solid var(--gl-ink);
}

.gl-row {
  border-bottom: 1px solid var(--gl-line);
}

.gl .gl-row-head {
  display: block;
  width: 100%;
  padding: 0.9rem 0;
}

.gl-row-title {
  font-size: 1.05rem;
  font-weight: 700;
  line-height: 1.3;
  margin: 0 0 0.2rem;
}

.gl-row-title a {
  color: var(--gl-blue);
}

.gl-row-body {
  padding: 0 0 1rem;
}

.gl-more {
  display: inline-block;
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--gl-blue) !important;
  margin-top: 0.5rem;
}

.gl-side {
  position: sticky;
  top: 110px;
  align-self: start;
  max-height: calc(100vh - 120px);
  overflow-y: auto;
}

.gl-box-title {
  font-size: 0.95rem;
  font-weight: 800;
  margin: 0 0 0.5rem;
  padding-top: 0.4rem;
  border-top: 2px solid var(--gl-ink);
}

.gl-ticklist {
  list-style: none;
  margin: 0;
  padding: 0;
}

.gl-ticklist li {
  padding: 0.6rem 0;
  border-bottom: 1px solid var(--gl-line);
}

.gl-ticklist a {
  display: block;
  font-size: 0.88rem;
  font-weight: 700;
  line-height: 1.35;
  color: var(--gl-blue);
}

.gl-clock {
  display: block;
  font-size: 0.72rem;
  color: var(--gl-muted);
  margin-bottom: 0.1rem;
}

.gl-info {
  color: var(--gl-muted);
  padding: 3rem 0;
}

.gl-foot {
  border-top: 1px solid var(--gl-line);
  padding: 1.5rem 0 2.5rem;
  font-size: 0.75rem;
  color: var(--gl-muted);
}

@media (max-width: 820px) {
  .gl-grid {
    grid-template-columns: 1fr;
    gap: 1rem;
  }

  .gl-side {
    position: static;
    max-height: none;
  }

  .gl-date {
    display: none;
  }
}
</style>
