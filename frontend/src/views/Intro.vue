<script setup lang="ts">
import { onMounted, onUnmounted, reactive, ref, watch } from 'vue'
import { landscapes } from '@/content/landscapes'
import OpenTripHeader from '@/components/OpenTripHeader.vue'
import IntroRouteStory from '@/components/IntroRouteStory.vue'
const scene = ref(0)
const previousScene = ref(-1)
const hero = ref<HTMLElement>()
const paused = ref(false)
const visible = ref(false)
const tabVisible = ref(false)
const loaded = reactive(new Set<number>())
const sceneInterval = 9000
let observer: IntersectionObserver | undefined
let motion: MediaQueryList | undefined
let timer: number | undefined
let requestedScene: number | undefined

function scheduleScene() {
  window.clearTimeout(timer)
  if (!visible.value || !tabVisible.value || paused.value || requestedScene !== undefined) return
  timer = window.setTimeout(() => {
    // Never fade to an unfinished image, even on a slow connection.
    for (let index = 1; index < landscapes.length; index++) {
      const next = (scene.value + index) % landscapes.length
      if (loaded.has(next)) {
        showScene(next)
        return
      }
    }
    scheduleScene()
  }, sceneInterval)
}

function showScene(index: number) {
  requestedScene = undefined
  if (scene.value !== index) {
    previousScene.value = scene.value
    scene.value = index
  }
  scheduleScene()
}

function chooseScene(index: number) {
  if (loaded.has(index) || index === scene.value) showScene(index)
  else {
    window.clearTimeout(timer)
    requestedScene = index
  }
}

function sceneReady(index: number) {
  loaded.add(index)
  if (requestedScene === index) showScene(index)
}

function sceneUnavailable(index: number) {
  loaded.delete(index)
  if (requestedScene === index) {
    requestedScene = undefined
    scheduleScene()
  }
}

function pauseForKeyboard(event: FocusEvent) {
  if (event.target instanceof HTMLElement && event.target.matches(':focus-visible')) paused.value = true
}
const updateVisibility = () => { tabVisible.value = !document.hidden }
const updateMotion = () => { if (motion?.matches) paused.value = true }

watch([visible, tabVisible, paused], scheduleScene)
onMounted(() => {
  updateVisibility()
  document.addEventListener('visibilitychange', updateVisibility)
  motion = window.matchMedia('(prefers-reduced-motion: reduce)')
  updateMotion()
  motion.addEventListener?.('change', updateMotion)
  if ('IntersectionObserver' in window && hero.value) {
    observer = new IntersectionObserver(([entry]) => { visible.value = entry.intersectionRatio >= .25 }, { threshold: .25 })
    observer.observe(hero.value)
  } else visible.value = true
})
onUnmounted(() => {
  window.clearTimeout(timer)
  observer?.disconnect()
  document.removeEventListener('visibilitychange', updateVisibility)
  motion?.removeEventListener?.('change', updateMotion)
})
</script>

<template>
  <div class="ot ot-intro">
    <a class="ot-intro-skip" href="#intro-main">跳到主要内容</a>
    <OpenTripHeader over-scenery />
    <main id="intro-main" tabindex="-1" class="ot-intro-main">
      <section ref="hero" class="ot-intro-hero ot-land-hero hero" aria-labelledby="intro-title" data-enter>
        <picture v-for="(item, i) in landscapes" :key="item.key" class="ot-land-picture"
          :class="{ 'is-current': scene === i, 'was-current': previousScene === i }"
          :data-scene="item.key" aria-hidden="true">
          <source media="(max-width: 780px) and (orientation: portrait)" :srcset="item.small">
          <img :src="item.src" alt="" :fetchpriority="i === 0 ? 'high' : 'low'" decoding="async"
            width="1536" height="1024" @load="sceneReady(i)" @error="sceneUnavailable(i)">
        </picture>
        <div class="ot-intro-wrap ot-intro-hero-copy wrap">
          <p class="ot-intro-label">OpenTrip 旅行路书</p>
          <h1 id="intro-title">把想去的地方，<br>串成一趟旅行。</h1>
          <p class="ot-intro-tagline">
            <span>AI 旅行规划</span>
            <small lang="en">AI travel planning</small>
          </p>
          <RouterLink class="ot-start" :to="{ name: 'Landing' }">Start <span aria-hidden="true">↗</span></RouterLink>
        </div>
        <div class="ot-scene-browser">
          <div class="ot-scene-controls" aria-label="封面风景" role="group">
            <button v-for="(item,i) in landscapes" :key="item.key" class="ot-scene-choice" type="button" :aria-pressed="scene === i"
              @focus="pauseForKeyboard" @click="chooseScene(i)">{{ item.name }}</button>
            <button class="ot-scene-playback" type="button"
              :aria-label="paused ? '播放背景轮播' : '暂停背景轮播'"
              :title="paused ? '播放背景轮播' : '暂停背景轮播'" @click="paused = !paused">
              <svg viewBox="0 0 16 16" width="15" height="15" fill="currentColor" aria-hidden="true">
                <path v-if="paused" d="M5 3.2v9.6a.7.7 0 0 0 1.1.6l6.8-4.8a.7.7 0 0 0 0-1.2L6.1 2.6a.7.7 0 0 0-1.1.6Z"/>
                <rect v-else x="4.5" y="3" width="2.4" height="10" rx="1.1"/>
                <rect v-if="!paused" x="9.1" y="3" width="2.4" height="10" rx="1.1"/>
              </svg>
            </button>
          </div>
          <small>生成风景 · 非实景</small>
        </div>
        <svg class="ot-intro-trail" viewBox="0 0 410 170" aria-hidden="true" focusable="false">
          <path pathLength="1" d="M16 148c91 8 132-78 203-48 57 24 92 5 123-28 14-15 23-24 52-38"/>
          <circle cx="394" cy="34" r="6"/>
        </svg>
      </section>
      <section class="ot-intro-demo" aria-labelledby="intro-demo-heading">
        <IntroRouteStory />
      </section>
    </main>
  </div>
</template>

<style scoped>
/* Bilingual line: brand-like sans, with a quieter English translation. */
.ot-intro-hero .ot-intro-hero-copy .ot-intro-tagline {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 4px clamp(8px, 1.2vw, 14px);
  margin: clamp(15px, 1.7vw, 24px) 0 0;
  max-width: 100%;
  color: #f1f8fd;
  font-family: var(--sans);
  text-shadow: 0 1px 8px #071a2c;
}
.ot-intro-tagline > span {
  font-size: clamp(13px, 3.55vw, 17px);
  font-weight: 690;
  line-height: 1.4;
  letter-spacing: .01em;
  white-space: nowrap;
}
.ot-intro-tagline small {
  color: #dceaf3;
  font-size: clamp(12px, 3.1vw, 14px);
  font-weight: 550;
  line-height: 1.4;
  letter-spacing: .005em;
  white-space: nowrap;
}
.ot-intro-tagline small::before {
  content: "";
  display: inline-block;
  height: .7em;
  margin-inline-end: clamp(8px, 1.2vw, 14px);
  border-inline-start: 1px solid #dceaf375;
}
@media (prefers-reduced-motion:no-preference) {
  .ot-intro-hero-copy {animation:intro-copy-in .54s cubic-bezier(.23,.75,.24,1) backwards}
  @keyframes intro-copy-in {from{opacity:0;transform:translateX(-16px)}to{opacity:1;transform:translateX(0)}}
}
</style>
