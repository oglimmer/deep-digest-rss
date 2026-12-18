<script setup lang="ts">
import { renderMarkdown } from '@/composables/useMarkdownRenderer'
import { useAuthStore } from '@/stores/auth'
import { useSiteNews } from './useSiteNews'
import { SITES } from './sites'

const auth = useAuthStore()
const {
  error, loading, activeTag, openId, dateLabel, kicker, navTags, lead, second, visible,
  ticker, ago, clock, toggle, pickTag,
} = useSiteNews(SITES.heise)
</script>

<template>
  <div class="hs">
    <header class="hs-head">
      <div class="hs-wrap">
        <div class="hs-topline">
          <button type="button" class="hs-logo" @click="pickTag(null)">heise online</button>
          <div class="hs-actions">
            <RouterLink to="/" class="hs-mini">Alle Nachrichten</RouterLink>
            <button type="button" class="hs-mini" @click="auth.logout()">Abmelden</button>
          </div>
        </div>
      </div>
      <nav class="hs-nav" aria-label="Ressorts">
        <div class="hs-wrap hs-nav-row">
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
          <span class="hs-date">{{ dateLabel }}</span>
        </div>
      </nav>
    </header>

    <div class="hs-ticker">
      <div class="hs-wrap">
        <span class="hs-ticker-label">Newsticker</span>
        <span v-if="ticker[0]" class="hs-ticker-text">
          {{ clock(ticker[0].createdOn) }} Uhr ·
          <a :href="ticker[0].url" rel="noopener">{{ ticker[0].title }}</a>
        </span>
      </div>
    </div>

    <div class="hs-wrap">
      <p v-if="loading" class="hs-info">Lädt …</p>
      <p v-else-if="error" class="hs-info">{{ error }}</p>
      <p v-else-if="!lead" class="hs-info">Heute noch keine Meldungen.</p>

      <div v-else class="hs-grid">
        <main class="hs-main">
          <article class="hs-lead">
            <span class="hs-kicker">{{ kicker(lead) }}</span>
            <h1>
              <a :href="lead.url" rel="noopener">{{ lead.title }}</a>
            </h1>
            <div class="hs-summary" v-html="renderMarkdown(lead.text)"></div>
            <span class="hs-time">{{ ago(lead.createdOn) }}</span>
          </article>

          <div class="hs-cards">
            <article v-for="n in second" :key="n.id" class="hs-card">
              <span class="hs-kicker">{{ kicker(n) }}</span>
              <h2>
                <a :href="n.url" rel="noopener">{{ n.title }}</a>
              </h2>
              <div class="hs-summary" v-html="renderMarkdown(n.text)"></div>
              <span class="hs-time">{{ ago(n.createdOn) }}</span>
            </article>
          </div>

          <section class="hs-list">
            <h3 class="hs-list-title">Weitere News</h3>
            <article v-for="n in visible.slice(3)" :key="n.id" class="hs-row">
              <button type="button" class="hs-row-head" @click="toggle(n.id)">
                <span class="hs-row-kicker">{{ kicker(n) }}</span>
                <span class="hs-row-title">{{ n.title }}</span>
                <span class="hs-time">{{ ago(n.createdOn) }}</span>
              </button>
              <div v-if="openId === n.id" class="hs-row-body">
                <div class="hs-summary" v-html="renderMarkdown(n.text)"></div>
                <a :href="n.url" rel="noopener" class="hs-more">Zum Artikel →</a>
              </div>
            </article>
          </section>
        </main>

        <aside class="hs-side">
          <section v-if="ticker.length" class="hs-box">
            <h3 class="hs-box-title">Neueste Meldungen</h3>
            <ol class="hs-ticklist">
              <li v-for="n in ticker" :key="n.id">
                <a :href="n.url" rel="noopener">{{ n.title }}</a>
                <span class="hs-time">{{ clock(n.createdOn) }}</span>
              </li>
            </ol>
          </section>
        </aside>
      </div>
    </div>

    <footer class="hs-foot">
      <div class="hs-wrap">{{ SITES.heise.footer }}</div>
    </footer>
  </div>
</template>

<style scoped>
/* heise.de front: white masthead with dark-blue wordmark, solid blue nav bar,
   news ticker strip, bold sans headlines on cards, blue links. */
.hs {
  --hs-blue: #005a9b;
  --hs-ink: #1a1a1a;
  --hs-muted: #686868;
  --hs-line: #e5e5e5;
  min-height: 100vh;
  background: #fff;
  color: var(--hs-ink);
  font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
}

.hs h1,
.hs h2,
.hs h3 {
  color: var(--hs-ink);
}

.hs a {
  color: inherit;
  text-decoration: none;
}

.hs a:hover {
  color: var(--hs-blue);
}

.hs button {
  font: inherit;
  color: inherit;
  background: none;
  border: none;
  padding: 0;
  cursor: pointer;
  text-align: left;
}

.hs-wrap {
  max-width: 1080px;
  margin: 0 auto;
  padding: 0 1.25rem;
}

.hs-head {
  position: sticky;
  top: 0;
  z-index: 10;
  background: #fff;
}

.hs-topline {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 64px;
}

.hs button.hs-logo {
  font-size: 1.5rem;
  font-weight: 800;
  color: var(--hs-blue);
  letter-spacing: -0.02em;
}

.hs-actions {
  display: flex;
  gap: 1.4rem;
}

.hs a.hs-mini,
.hs button.hs-mini {
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--hs-blue);
}

.hs-nav {
  background: var(--hs-blue);
}

.hs-nav-row {
  display: flex;
  align-items: center;
  gap: 1.3rem;
  min-height: 42px;
  overflow-x: auto;
  scrollbar-width: none;
}

.hs-nav-row button {
  white-space: nowrap;
  font-size: 0.85rem;
  font-weight: 700;
  color: #fff;
  padding: 0.6rem 0;
  border-bottom: 2px solid transparent;
}

.hs-nav-row button.active {
  border-bottom-color: #fff;
}

.hs-date {
  margin-left: auto;
  font-size: 0.75rem;
  color: rgba(255, 255, 255, 0.8);
  white-space: nowrap;
}

/* Eilmeldung strip. */
.hs-ticker {
  background: #eef4f9;
  border-bottom: 1px solid var(--hs-line);
}

.hs-ticker .hs-wrap {
  display: flex;
  align-items: center;
  gap: 1rem;
  min-height: 36px;
}

.hs-ticker-label {
  font-size: 0.75rem;
  font-weight: 800;
  color: #fff;
  background: var(--hs-blue);
  padding: 0.2rem 0.5rem;
}

.hs-ticker-text {
  font-size: 0.82rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.hs-ticker-text a {
  color: var(--hs-blue);
}

.hs-grid {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(0, 1fr);
  gap: 2.5rem;
  padding: 1.75rem 0 3rem;
}

.hs-kicker {
  display: block;
  font-size: 0.75rem;
  font-weight: 700;
  color: var(--hs-blue);
  margin-bottom: 0.4rem;
}

.hs-time {
  font-size: 0.75rem;
  color: var(--hs-muted);
}

.hs-summary {
  font-size: 0.95rem;
  line-height: 1.6;
  color: #444;
}

.hs-summary :deep(p) {
  margin: 0 0 0.5rem;
}

.hs-lead {
  padding-bottom: 1.5rem;
  border-bottom: 1px solid var(--hs-line);
}

.hs-lead h1 {
  font-size: 2.1rem;
  font-weight: 800;
  line-height: 1.15;
  letter-spacing: -0.01em;
  margin: 0 0 0.7rem;
}

.hs-lead .hs-time {
  display: block;
  margin-top: 0.9rem;
}

.hs-cards {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem;
  padding: 1.5rem 0;
  border-bottom: 1px solid var(--hs-line);
}

.hs-card h2 {
  font-size: 1.15rem;
  font-weight: 700;
  line-height: 1.3;
  margin: 0 0 0.45rem;
}

.hs-card .hs-time {
  display: block;
  margin-top: 0.6rem;
}

.hs-list-title {
  font-size: 1rem;
  font-weight: 800;
  margin: 1.75rem 0 0.25rem;
  padding-top: 0.4rem;
  border-top: 3px solid var(--hs-blue);
}

.hs-row {
  border-bottom: 1px solid var(--hs-line);
}

.hs .hs-row-head {
  display: block;
  width: 100%;
  padding: 0.8rem 0;
  line-height: 1.35;
}

.hs-row-kicker {
  color: var(--hs-muted);
  margin-right: 0.3rem;
}

.hs-row-title {
  font-weight: 700;
  margin-right: 0.5rem;
}

.hs-row-body {
  padding: 0 0 1rem;
}

.hs-more {
  display: inline-block;
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--hs-blue) !important;
  margin-top: 0.5rem;
}

.hs-side {
  position: sticky;
  top: 150px;
  align-self: start;
  max-height: calc(100vh - 160px);
  overflow-y: auto;
}

.hs-box-title {
  font-size: 0.95rem;
  font-weight: 800;
  margin: 0 0 0.5rem;
  padding-top: 0.4rem;
  border-top: 3px solid var(--hs-blue);
}

.hs-ticklist {
  list-style: none;
  margin: 0;
  padding: 0;
}

.hs-ticklist li {
  padding: 0.6rem 0;
  border-bottom: 1px solid var(--hs-line);
}

.hs-ticklist a {
  display: block;
  font-size: 0.88rem;
  font-weight: 700;
  line-height: 1.35;
  color: var(--hs-blue);
  margin-bottom: 0.15rem;
}

.hs-info {
  color: var(--hs-muted);
  padding: 3rem 0;
}

.hs-foot {
  border-top: 1px solid var(--hs-line);
  padding: 1.5rem 0 2.5rem;
  font-size: 0.75rem;
  color: var(--hs-muted);
}

@media (max-width: 820px) {
  .hs-grid {
    grid-template-columns: 1fr;
    gap: 1rem;
  }

  .hs-side {
    position: static;
    max-height: none;
  }

  .hs-cards {
    grid-template-columns: 1fr;
  }

  .hs-date {
    display: none;
  }
}
</style>
