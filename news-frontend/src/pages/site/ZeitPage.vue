<script setup lang="ts">
import { renderMarkdown } from '@/composables/useMarkdownRenderer'
import { useAuthStore } from '@/stores/auth'
import { useSiteNews } from './useSiteNews'
import { SITES } from './sites'

const auth = useAuthStore()
const {
  error, loading, activeTag, openId, dateLabel, kicker, navTags, lead, visible,
  ticker, important, ago, clock, toggle, pickTag,
} = useSiteNews(SITES.zeit)
</script>

<template>
  <div class="zt">
    <header class="zt-head">
      <div class="zt-wrap">
        <div class="zt-topline">
          <button type="button" class="zt-logo" @click="pickTag(null)">ZEIT ONLINE</button>
          <div class="zt-actions">
            <RouterLink to="/" class="zt-mini">Alle Nachrichten</RouterLink>
            <button type="button" class="zt-mini" @click="auth.logout()">Abmelden</button>
          </div>
        </div>
        <nav class="zt-nav" aria-label="Ressorts">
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
          <span class="zt-date">{{ dateLabel }}</span>
        </nav>
      </div>
    </header>

    <div class="zt-wrap">
      <p v-if="loading" class="zt-info">Lädt …</p>
      <p v-else-if="error" class="zt-info">{{ error }}</p>
      <p v-else-if="!lead" class="zt-info">Heute noch keine Meldungen.</p>

      <div v-else class="zt-grid">
        <main class="zt-main">
          <article class="zt-lead">
            <span class="zt-kicker">{{ kicker(lead) }}</span>
            <h1>
              <a :href="lead.url" rel="noopener">{{ lead.title }}</a>
            </h1>
            <div class="zt-summary" v-html="renderMarkdown(lead.text)"></div>
            <span class="zt-time">{{ ago(lead.createdOn) }}</span>
          </article>

          <article v-for="n in visible.slice(1)" :key="n.id" class="zt-row">
            <button type="button" class="zt-row-head" @click="toggle(n.id)">
              <span class="zt-kicker zt-row-kicker">{{ kicker(n) }}</span>
              <h2 class="zt-row-title">
                <a :href="n.url" rel="noopener">{{ n.title }}</a>
              </h2>
              <span class="zt-time">{{ ago(n.createdOn) }}</span>
            </button>
            <div v-if="openId === n.id" class="zt-row-body">
              <div class="zt-summary" v-html="renderMarkdown(n.text)"></div>
              <a :href="n.url" rel="noopener" class="zt-more">Zum Artikel →</a>
            </div>
          </article>
        </main>

        <aside class="zt-side">
          <section v-if="important.length" class="zt-box">
            <h3 class="zt-box-title">Meistgelesen</h3>
            <ol class="zt-ranked">
              <li v-for="n in important" :key="n.id">
                <a :href="n.url" rel="noopener">{{ n.title }}</a>
              </li>
            </ol>
          </section>
          <section v-if="ticker.length" class="zt-box">
            <h3 class="zt-box-title">Neueste Meldungen</h3>
            <ol class="zt-list">
              <li v-for="n in ticker" :key="n.id">
                <span class="zt-clock">{{ clock(n.createdOn) }}</span>
                <a :href="n.url" rel="noopener">{{ n.title }}</a>
              </li>
            </ol>
          </section>
        </aside>
      </div>
    </div>

    <footer class="zt-foot">
      <div class="zt-wrap">{{ SITES.zeit.footer }}</div>
    </footer>
  </div>
</template>

<style scoped>
/* zeit.de front: pure white, black serif wordmark and headlines, gray kickers,
   thin light rules, numbered "Meistgelesen" rail. */
.zt {
  --zt-ink: #000;
  --zt-muted: #707070;
  --zt-line: #dcdcdc;
  --zt-serif: Charter, 'Iowan Old Style', Georgia, serif;
  min-height: 100vh;
  background: #fff;
  color: var(--zt-ink);
  font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
}

.zt h1,
.zt h2,
.zt h3 {
  color: var(--zt-ink);
}

.zt a {
  color: inherit;
  text-decoration: none;
}

.zt a:hover {
  color: #a1002e;
}

.zt button {
  font: inherit;
  color: inherit;
  background: none;
  border: none;
  padding: 0;
  cursor: pointer;
  text-align: left;
}

.zt-wrap {
  max-width: 1080px;
  margin: 0 auto;
  padding: 0 1.25rem;
}

.zt-head {
  position: sticky;
  top: 0;
  z-index: 10;
  background: #fff;
  border-bottom: 1px solid var(--zt-line);
}

.zt-topline {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  padding: 1rem 0 0.8rem;
  border-bottom: 3px double var(--zt-ink);
}

.zt-logo {
  font-family: var(--zt-serif);
  font-size: 1.6rem;
  font-weight: 800;
  letter-spacing: 0.02em;
}

.zt-actions {
  display: flex;
  gap: 1.4rem;
}

.zt a.zt-mini,
.zt button.zt-mini {
  font-size: 0.82rem;
  color: var(--zt-muted);
}

.zt a.zt-mini:hover,
.zt button.zt-mini:hover {
  color: var(--zt-ink);
}

.zt-nav {
  display: flex;
  align-items: center;
  gap: 1.25rem;
  min-height: 48px;
  overflow-x: auto;
  scrollbar-width: none;
}

.zt-nav button {
  white-space: nowrap;
  font-size: 0.86rem;
  color: var(--zt-ink);
}

.zt-nav button:hover {
  text-decoration: underline;
}

.zt-nav button.active {
  font-weight: 700;
}

.zt-date {
  margin-left: auto;
  font-size: 0.75rem;
  color: var(--zt-muted);
  white-space: nowrap;
}

.zt-grid {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(0, 1fr);
  gap: 3rem;
  padding: 2rem 0 3rem;
}

.zt-kicker {
  display: block;
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--zt-muted);
  margin-bottom: 0.45rem;
}

.zt-time {
  font-size: 0.75rem;
  color: var(--zt-muted);
}

.zt-summary {
  font-size: 1rem;
  line-height: 1.65;
  color: #333;
}

.zt-summary :deep(p) {
  margin: 0 0 0.5rem;
}

/* Lead: big serif headline, no rule above. */
.zt-lead {
  padding-bottom: 1.5rem;
}

.zt-lead h1 {
  font-family: var(--zt-serif);
  font-size: 2.5rem;
  font-weight: 800;
  line-height: 1.08;
  letter-spacing: -0.01em;
  margin: 0 0 0.8rem;
}

.zt-lead .zt-time {
  display: block;
  margin-top: 0.9rem;
}

/* Article rows: thin top rules, small serif headlines. */
.zt-row {
  border-top: 1px solid var(--zt-line);
}

.zt-row-head {
  display: block;
  width: 100%;
  padding: 1rem 0;
}

.zt-row-kicker {
  margin-bottom: 0.3rem;
}

.zt-row-title {
  font-family: var(--zt-serif);
  font-size: 1.25rem;
  font-weight: 700;
  line-height: 1.25;
  margin: 0 0 0.35rem;
}

.zt-row-body {
  padding: 0 0 1.25rem;
}

.zt-more {
  display: inline-block;
  font-size: 0.85rem;
  font-weight: 700;
  color: #a1002e !important;
  margin-top: 0.5rem;
}

.zt-side {
  position: sticky;
  top: 128px;
  align-self: start;
  max-height: calc(100vh - 140px);
  overflow-y: auto;
}

.zt-box {
  margin-bottom: 2.5rem;
}

.zt-box-title {
  font-size: 0.9rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin: 0 0 0.75rem;
  padding-bottom: 0.4rem;
  border-bottom: 3px double var(--zt-ink);
}

.zt-ranked,
.zt-list {
  list-style: none;
  margin: 0;
  padding: 0;
}

.zt-ranked {
  counter-reset: zt-rank;
}

.zt-ranked li {
  counter-increment: zt-rank;
  display: flex;
  gap: 0.8rem;
  padding: 0.55rem 0;
  border-bottom: 1px solid var(--zt-line);
}

.zt-ranked li::before {
  content: counter(zt-rank);
  font-family: var(--zt-serif);
  font-size: 1.4rem;
  font-weight: 800;
  color: var(--zt-muted);
  min-width: 1.2rem;
}

.zt-ranked a,
.zt-list a {
  font-size: 0.9rem;
  font-weight: 600;
  line-height: 1.35;
}

.zt-list li {
  padding: 0.55rem 0;
  border-bottom: 1px solid var(--zt-line);
}

.zt-clock {
  display: block;
  font-size: 0.72rem;
  color: var(--zt-muted);
  margin-bottom: 0.1rem;
}

.zt-info {
  color: var(--zt-muted);
  padding: 3rem 0;
}

.zt-foot {
  border-top: 1px solid var(--zt-line);
  padding: 1.5rem 0 2.5rem;
  font-size: 0.75rem;
  color: var(--zt-muted);
}

@media (max-width: 820px) {
  .zt-grid {
    grid-template-columns: 1fr;
    gap: 1rem;
  }

  .zt-side {
    position: static;
    max-height: none;
  }

  .zt-lead h1 {
    font-size: 1.8rem;
  }

  .zt-date {
    display: none;
  }
}
</style>
