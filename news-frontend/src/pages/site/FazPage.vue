<script setup lang="ts">
import { renderMarkdown } from '@/composables/useMarkdownRenderer'
import { useAuthStore } from '@/stores/auth'
import { useSiteNews } from './useSiteNews'
import { SITES } from './sites'

const auth = useAuthStore()
const {
  error, loading, activeTag, openId, dateLabel, kicker, navTags, lead, visible,
  ticker, important, ago, clock, toggle, pickTag,
} = useSiteNews(SITES.faz)
</script>

<template>
  <div class="fz">
    <header class="fz-head">
      <div class="fz-wrap">
        <div class="fz-masthead">
          <button type="button" class="fz-logo" @click="pickTag(null)">
            Frankfurter Allgemeine
          </button>
          <div class="fz-sub">Zeitung für Deutschland</div>
          <div class="fz-actions">
            <RouterLink to="/" class="fz-mini">Alle Nachrichten</RouterLink>
            <button type="button" class="fz-mini" @click="auth.logout()">Abmelden</button>
          </div>
        </div>
        <nav class="fz-nav" aria-label="Ressorts">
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
          <span class="fz-date">{{ dateLabel }}</span>
        </nav>
      </div>
    </header>

    <div class="fz-wrap">
      <p v-if="loading" class="fz-info">Lädt …</p>
      <p v-else-if="error" class="fz-info">{{ error }}</p>
      <p v-else-if="!lead" class="fz-info">Heute noch keine Meldungen.</p>

      <div v-else class="fz-grid">
        <main class="fz-main">
          <article class="fz-lead">
            <span class="fz-kicker">{{ kicker(lead) }}</span>
            <h1>
              <a :href="lead.url" rel="noopener">{{ lead.title }}</a>
            </h1>
            <div class="fz-summary" v-html="renderMarkdown(lead.text)"></div>
            <span class="fz-time">{{ ago(lead.createdOn) }}</span>
          </article>

          <article v-for="n in visible.slice(1)" :key="n.id" class="fz-row">
            <button type="button" class="fz-row-head" @click="toggle(n.id)">
              <span class="fz-kicker fz-row-kicker">{{ kicker(n) }}</span>
              <h2 class="fz-row-title">
                <a :href="n.url" rel="noopener">{{ n.title }}</a>
              </h2>
              <span class="fz-time">{{ ago(n.createdOn) }}</span>
            </button>
            <div v-if="openId === n.id" class="fz-row-body">
              <div class="fz-summary" v-html="renderMarkdown(n.text)"></div>
              <a :href="n.url" rel="noopener" class="fz-more">Zum Artikel →</a>
            </div>
          </article>
        </main>

        <aside class="fz-side">
          <section v-if="important.length" class="fz-box">
            <h3 class="fz-box-title">Meistgelesen</h3>
            <ol class="fz-ranked">
              <li v-for="n in important" :key="n.id">
                <a :href="n.url" rel="noopener">{{ n.title }}</a>
              </li>
            </ol>
          </section>
          <section v-if="ticker.length" class="fz-box">
            <h3 class="fz-box-title">Neueste Meldungen</h3>
            <ol class="fz-list">
              <li v-for="n in ticker" :key="n.id">
                <span class="fz-clock">{{ clock(n.createdOn) }}</span>
                <a :href="n.url" rel="noopener">{{ n.title }}</a>
              </li>
            </ol>
          </section>
        </aside>
      </div>
    </div>

    <footer class="fz-foot">
      <div class="fz-wrap">{{ SITES.faz.footer }}</div>
    </footer>
  </div>
</template>

<style scoped>
/* faz.net front: centered black serif masthead over thin black rules,
   newspaper-style serif headlines, numbered "Meistgelesen", monochrome. */
.fz {
  --fz-ink: #000;
  --fz-muted: #6b6b6b;
  --fz-serif: Charter, 'Iowan Old Style', Georgia, serif;
  min-height: 100vh;
  background: #fff;
  color: var(--fz-ink);
  font-family: var(--fz-serif);
}

.fz h1,
.fz h2,
.fz h3 {
  color: var(--fz-ink);
}

.fz a {
  color: inherit;
  text-decoration: none;
}

.fz a:hover {
  text-decoration: underline;
}

.fz button {
  font: inherit;
  color: inherit;
  background: none;
  border: none;
  padding: 0;
  cursor: pointer;
  text-align: left;
}

.fz-wrap {
  max-width: 1080px;
  margin: 0 auto;
  padding: 0 1.25rem;
}

.fz-head {
  position: sticky;
  top: 0;
  z-index: 10;
  background: #fff;
  border-bottom: 3px double var(--fz-ink);
}

.fz-masthead {
  text-align: center;
  padding: 1.4rem 0 0.9rem;
  position: relative;
}

.fz-logo {
  font-family: var(--fz-serif);
  font-size: 2.4rem;
  font-weight: 800;
  letter-spacing: 0.01em;
  line-height: 1.1;
}

.fz-sub {
  font-family: system-ui, -apple-system, sans-serif;
  font-size: 0.72rem;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--fz-muted);
  margin-top: 0.3rem;
}

.fz-actions {
  position: absolute;
  right: 0;
  top: 1.2rem;
  display: flex;
  gap: 1.2rem;
}

.fz a.fz-mini,
.fz button.fz-mini {
  font-family: system-ui, -apple-system, sans-serif;
  font-size: 0.8rem;
  color: var(--fz-muted);
}

.fz a.fz-mini:hover,
.fz button.fz-mini:hover {
  color: var(--fz-ink);
}

.fz-nav {
  display: flex;
  align-items: center;
  gap: 1.2rem;
  min-height: 44px;
  overflow-x: auto;
  scrollbar-width: none;
  border-top: 1px solid var(--fz-ink);
}

.fz-nav button {
  white-space: nowrap;
  font-family: var(--fz-serif);
  font-size: 0.92rem;
}

.fz-nav button:hover {
  text-decoration: underline;
}

.fz-nav button.active {
  font-weight: 800;
}

.fz-date {
  margin-left: auto;
  font-family: system-ui, -apple-system, sans-serif;
  font-size: 0.75rem;
  color: var(--fz-muted);
  white-space: nowrap;
}

.fz-grid {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(0, 1fr);
  gap: 3rem;
  padding: 2rem 0 3rem;
}

.fz-kicker {
  display: block;
  font-family: system-ui, -apple-system, sans-serif;
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--fz-muted);
  margin-bottom: 0.45rem;
}

.fz-time {
  font-family: system-ui, -apple-system, sans-serif;
  font-size: 0.75rem;
  color: var(--fz-muted);
}

.fz-summary {
  font-family: var(--fz-serif);
  font-size: 1rem;
  line-height: 1.65;
  color: #333;
}

.fz-summary :deep(p) {
  margin: 0 0 0.5rem;
}

.fz-lead {
  padding-bottom: 1.4rem;
  border-bottom: 1px solid var(--fz-ink);
}

.fz-lead h1 {
  font-family: var(--fz-serif);
  font-size: 2.4rem;
  font-weight: 800;
  line-height: 1.12;
  margin: 0 0 0.7rem;
}

.fz-lead .fz-time {
  display: block;
  margin-top: 0.9rem;
}

.fz-row {
  border-bottom: 1px solid #d0d0d0;
}

.fz-row-head {
  display: block;
  width: 100%;
  padding: 0.9rem 0;
}

.fz-row-kicker {
  margin-bottom: 0.3rem;
}

.fz-row-title {
  font-family: var(--fz-serif);
  font-size: 1.2rem;
  font-weight: 700;
  line-height: 1.25;
  margin: 0 0 0.3rem;
}

.fz-row-body {
  padding: 0 0 1.2rem;
}

.fz-more {
  display: inline-block;
  font-family: system-ui, -apple-system, sans-serif;
  font-size: 0.85rem;
  font-weight: 700;
  margin-top: 0.5rem;
}

.fz-side {
  position: sticky;
  top: 190px;
  align-self: start;
  max-height: calc(100vh - 200px);
  overflow-y: auto;
}

.fz-box {
  margin-bottom: 2.5rem;
}

.fz-box-title {
  font-size: 0.95rem;
  font-weight: 800;
  margin: 0 0 0.6rem;
  padding-bottom: 0.35rem;
  border-bottom: 1px solid var(--fz-ink);
}

.fz-ranked,
.fz-list {
  list-style: none;
  margin: 0;
  padding: 0;
}

.fz-ranked {
  counter-reset: fz-rank;
}

.fz-ranked li {
  counter-increment: fz-rank;
  display: flex;
  gap: 0.7rem;
  padding: 0.55rem 0;
  border-bottom: 1px solid #d0d0d0;
}

.fz-ranked li::before {
  content: counter(fz-rank) '.';
  font-size: 1rem;
  font-weight: 800;
  min-width: 1.4rem;
}

.fz-ranked a,
.fz-list a {
  font-size: 0.9rem;
  font-weight: 700;
  line-height: 1.35;
}

.fz-list li {
  padding: 0.55rem 0;
  border-bottom: 1px solid #d0d0d0;
}

.fz-clock {
  display: block;
  font-family: system-ui, -apple-system, sans-serif;
  font-size: 0.72rem;
  color: var(--fz-muted);
  margin-bottom: 0.1rem;
}

.fz-info {
  color: var(--fz-muted);
  padding: 3rem 0;
}

.fz-foot {
  border-top: 1px solid var(--fz-ink);
  padding: 1.5rem 0 2.5rem;
  font-size: 0.75rem;
  color: var(--fz-muted);
}

@media (max-width: 820px) {
  .fz-grid {
    grid-template-columns: 1fr;
    gap: 1rem;
  }

  .fz-side {
    position: static;
    max-height: none;
  }

  .fz-lead h1 {
    font-size: 1.8rem;
  }

  .fz-logo {
    font-size: 1.7rem;
  }

  .fz-actions {
    position: static;
    justify-content: center;
    margin-top: 0.5rem;
  }

  .fz-date {
    display: none;
  }
}
</style>
