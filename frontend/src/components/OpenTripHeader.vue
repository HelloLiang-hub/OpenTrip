<script setup lang="ts">
import { club, signOut } from '@/services/club'
import { useRoute } from 'vue-router'
const route = useRoute()
defineProps<{ overScenery?: boolean }>()
</script>

<template>
  <header class="ot-header">
    <div class="ot-headInner">
      <RouterLink class="ot-logo" to="/" aria-label="OpenTrip 旅行路书首页">
        <img class="ot-wordmark" :src="overScenery ? '/art/opentrip-wordmark-light.svg' : '/art/opentrip-wordmark.svg'" alt="" width="262" height="64">
      </RouterLink>
      <nav class="ot-head-end" aria-label="站点导航">
        <RouterLink class="ot-lite" to="/intro">产品介绍</RouterLink>
        <RouterLink v-if="!club.enabled || club.user" class="ot-lite" to="/#history" :aria-current-value="route.hash === '#history' ? 'page' : 'false'">历史行程</RouterLink>
        <RouterLink v-if="!club.enabled" class="ot-lite" to="/settings">运行配置</RouterLink>
        <RouterLink v-else-if="club.user?.role==='admin'" class="ot-lite" to="/admin">管理后台</RouterLink>
        <button v-if="club.enabled&&club.user" type="button" class="ot-lite" @click="signOut">退出</button>
        <RouterLink v-else-if="club.enabled&&route.path!=='/login'" class="ot-lite" to="/login">登录</RouterLink>
      </nav>
    </div>
  </header>
</template>
