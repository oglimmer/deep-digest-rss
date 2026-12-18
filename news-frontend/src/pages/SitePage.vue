<script setup lang="ts">
import { computed, defineAsyncComponent } from 'vue'
import { useRoute } from 'vue-router'

// One page per site, each rebuilt from the original's front page. The map key is
// the URL segment: /spiegel, /zeit, /heise, ...
const PAGES: Record<string, ReturnType<typeof defineAsyncComponent>> = {
  spiegel: defineAsyncComponent(() => import('./site/SpiegelPage.vue')),
  zeit: defineAsyncComponent(() => import('./site/ZeitPage.vue')),
  heise: defineAsyncComponent(() => import('./site/HeisePage.vue')),
  golem: defineAsyncComponent(() => import('./site/GolemPage.vue')),
  tagesschau: defineAsyncComponent(() => import('./site/TagesschauPage.vue')),
  welt: defineAsyncComponent(() => import('./site/WeltPage.vue')),
  faz: defineAsyncComponent(() => import('./site/FazPage.vue')),
}

const route = useRoute()
const page = computed(() => PAGES[String(route.params.site)] ?? null)
</script>

<template>
  <component :is="page" v-if="page" />
  <div v-else class="unknown">
    <p>Unbekannte Seite.</p>
    <RouterLink to="/">Zur Übersicht</RouterLink>
  </div>
</template>

<style scoped>
.unknown {
  min-height: 100vh;
  background: #fff;
  color: #000;
  display: grid;
  place-content: center;
  gap: 0.5rem;
  text-align: center;
  font-family: system-ui, sans-serif;
}

.unknown a {
  color: #005a9b;
}
</style>
