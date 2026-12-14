<template>
  <div class="ot ot-planning">
    <OpenTripHeader />
    <main class="ot-main">
      <div class="ot-home">
        <figure class="ot-destination ot-land-destination"><picture><source media="(max-width: 690px)" srcset="/art/landscape-plateau-portrait.webp"><img src="/art/landscape-plateau.webp" width="1536" height="1024" alt=""></picture>
          <svg class="ot-departure-trail" viewBox="0 0 172 82" width="172" height="82" aria-hidden="true" focusable="false">
            <path class="ot-trail-draw" pathLength="1" d="M9 66c32 8 43-40 72-33 17 5 20 21 38 10 12-7 19-18 31-28"/>
            <circle cx="9" cy="66" r="4"/><circle cx="151" cy="14" r="7"/><circle cx="151" cy="14" r="3"/>
          </svg>
          <figcaption><span>OpenTrip 旅行路书</span><strong>想去哪儿？</strong><small>高原草甸 · 生成风景</small></figcaption>
        </figure>
        <section id="plan" class="ot-planner" aria-labelledby="ot-planner-title">
          <header class="ot-planner-heading">
            <h1 id="ot-planner-title">旅行规划</h1>
            </header>
          <PlanningProgress v-if="loading" :stage="loadingStage" :percent="loadingProgress"
            :city="progressCity" :error="progressError" @back="resetProgress" />
          <form v-else class="ot-home-form" @submit.prevent="handleSubmit">
            <div class="ot-form-cities">
              <div v-for="(item, index) in formData.cities" :key="item.key" class="ot-form-city">
                <div v-if="index > 0" class="ot-city-head">
                  <span>第 {{ index + 1 }} 站</span>
                  <button class="ot-city-remove" type="button" :aria-label="'移除第 ' + (index + 1) + ' 个城市'" @click="removeCity(index)">移除</button>
                </div>
                <div class="ot-trip-fields" :class="{ 'ot-extra-city': index > 0 }">
                  <label class="ot-trip-field ot-city-field" :for="'city-' + item.key">目的地<input :id="'city-' + item.key" v-model.trim="item.city" @input="clearConfirmedHotel(item)" required placeholder="如：西安" maxlength="40"></label>
                  <label v-if="index === 0" class="ot-trip-field ot-departure-field" for="departure-date">
                    出发日期
                    <span class="ot-date-control">
                      <span class="ot-date-copy" :class="{ 'is-empty': !formData.start_date }" aria-hidden="true">
                        {{ formData.start_date ? dayjs(formData.start_date).format('YYYY/MM/DD') : '请选择日期' }}
                      </span>
                      <svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor"
                        stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                        <rect x="3.5" y="5" width="17" height="15" rx="2"/>
                        <path d="M7.5 3.5v3M16.5 3.5v3M3.5 10h17"/>
                      </svg>
                      <input id="departure-date" v-model="formData.start_date" type="date" required @click="openDeparturePicker">
                    </span>
                  </label>
                  <div class="ot-trip-field ot-days-field">
                    <label :for="'stay-' + item.key">停留天数</label>
                    <div class="ot-stepper">
                      <button type="button" aria-label="减少停留天数" :disabled="Number(item.days) <= 1" @click="stepDays(item, -1)">−</button>
                      <input :id="'stay-' + item.key" v-model.number="item.days" type="number" inputmode="numeric" required min="1" max="15">
                      <button type="button" aria-label="增加停留天数" :disabled="Number(item.days) >= 15" @click="stepDays(item, 1)">＋</button>
                    </div>
                  </div>
                </div>
                <div class="ot-booking-row">
                  <PlacePicker :input-id="'booked-hotel-' + item.key" :city="item.city" hotel
                    :model-value="item.booked_hotel || ''" :selected-id="item.booked_hotel_poi_id"
                    @update:model-value="item.booked_hotel = $event; item.booked_hotel_poi_id = undefined"
                    @select="item.booked_hotel = $event.name; item.booked_hotel_poi_id = $event.id" />
                </div>
              </div>
              <button v-if="formData.cities.length < 5" class="ot-add-city" type="button" @click="addCity">
                <span aria-hidden="true">＋</span> 添加城市
              </button>
            </div>

            <section class="ot-form-preferences" aria-labelledby="ot-preferences-title">
              <h2 id="ot-preferences-title">出行偏好</h2>
              <fieldset class="ot-option-field">
                <legend>交通方式</legend>
                <div class="ot-option-group ot-option-group--transport">
                  <label v-for="option in transportOptions" :key="option.value" class="ot-option">
                    <input v-model="formData.transportation" type="radio" name="transportation" :value="option.value">
                    <span>{{ option.label }}</span>
                  </label>
                </div>
              </fieldset>
              <fieldset class="ot-option-field">
                <legend>住宿偏好</legend>
                <div class="ot-option-group ot-option-group--stay">
                  <label v-for="option in accommodationOptions" :key="option.value" class="ot-option">
                    <input v-model="formData.accommodation" type="radio" name="accommodation" :value="option.value">
                    <span>{{ option.label }}</span>
                  </label>
                </div>
              </fieldset>
              <details class="ot-extra-prefs">
                <summary>
                  <span class="ot-extra-title">兴趣偏好</span>
                  <span>{{ formData.preferences.length ? '已选 ' + formData.preferences.length + ' 项' : '选填' }}</span>
                  <svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="m4 6 4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>
                </summary>
                <div class="ot-chip-list">
                  <button v-for="option in interestOptions" :key="option.value" class="ot-interest" type="button" :aria-pressed="formData.preferences.includes(option.value)" @click="togglePreference(option.value)">{{ t(option.labelKey) }}</button>
                </div>
              </details>
              <label class="ot-trip-notes" for="trip-notes">特殊需求 <span>选填</span><textarea id="trip-notes" v-model="formData.free_text_input" rows="2" placeholder="如：避开排队" maxlength="1200"></textarea></label>
            </section>
            <div class="ot-form-actions ot-submit-row">
              <div class="ot-plan-total" aria-live="polite">
                <span>共 <b>{{ totalDays }}</b> 天</span><small v-if="computedEndDate"> · {{ dayjs(formData.start_date).format('M月D日') }}至{{ computedEndDate.format('M月D日') }}</small>
              </div>
              <button class="ot-primary" type="submit">生成旅行计划 <span aria-hidden="true">›</span></button>
            </div>
          </form>
        </section>
        <section id="history" class="ot-history" aria-labelledby="ot-history-title">
          <h2 id="ot-history-title">历史行程</h2>
          <p v-if="historyLoading" class="ot-empty-copy">正在读取记录…</p>
          <p v-else-if="!historyPlans.length" class="ot-empty-copy">还没有行程。</p>
          <button v-for="plan in historyPlans" :key="plan.plan_id" type="button" class="ot-history-row" @click="openHistoryPlan(plan.plan_id)">
            <span class="ot-ticket-details"><b>{{ plan.city }} · {{ plan.travel_days }} 天</b><span>{{ plan.start_date }} 至 {{ plan.end_date }}</span></span>
            <span class="ot-open">查看路书 <i aria-hidden="true">›</i></span>
          </button>
        </section>
      </div>
    </main>
  </div>
</template>
<script setup lang="ts">
import { computed, nextTick, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { message } from 'ant-design-vue'
import { generateTripPlan, getTripHistory } from '@/services/api'
import { getCurrentLocale } from '@/i18n'
import OpenTripHeader from '@/components/OpenTripHeader.vue'
import PlacePicker from '@/components/PlacePicker.vue'
import PlanningProgress from '@/components/PlanningProgress.vue'
import type { TripFormData, TripProgressCity, TripTaskStage, TripHistoryItem, CityStay } from '@/types'
import dayjs from 'dayjs'

type FormCity = CityStay & { key: number }

type LandingFormData = {
  cities: FormCity[]
  start_date: string
  transportation: string
  accommodation: string
  preferences: string[]
  free_text_input: string
}

const router = useRouter()
const { t } = useI18n()

const loading = ref(false)
const loadingProgress = ref(0)
const loadingStage = ref<TripTaskStage>('submitted')
const progressCity = ref<TripProgressCity>()
const progressError = ref('')
const planCode = ref('')
const historyLoading = ref(false)
const historyPlans = ref<TripHistoryItem[]>([])

const resetProgress = () => {
  loading.value = false
  loadingStage.value = 'submitted'
  loadingProgress.value = 0
  progressCity.value = undefined
  progressError.value = ''
}

const transportOptions = [
  { value: '公共交通', label: '地铁与公交' },
  { value: '驾车', label: '自驾优先' },
  { value: '步行', label: '步行优先' },
]
const accommodationOptions = [
  { value: '经济型酒店', label: '经济型' },
  { value: '舒适型酒店', label: '舒适型' },
  { value: '高端酒店', label: '高端酒店' },
  { value: '民宿', label: '民宿' },
]

const interestOptions = [
  { value: '历史文化', labelKey: 'home.interests.history' },
  { value: '自然风光', labelKey: 'home.interests.nature' },
  { value: '美食', labelKey: 'home.interests.food' },
  { value: '购物', labelKey: 'home.interests.shopping' },
  { value: '艺术', labelKey: 'home.interests.art' },
  { value: '休闲', labelKey: 'home.interests.leisure' },
]

let nextCityKey = 1
const formData = reactive<LandingFormData>({
  cities: [{ key: 0, city: '', days: 2 }],
  start_date: '',
  transportation: '公共交通',
  accommodation: '经济型酒店',
  preferences: [],
  free_text_input: '',
})

const totalDays = computed(() => formData.cities.reduce((sum, cs) => sum + (cs.days || 1), 0))

const computedEndDate = computed(() => {
  if (!formData.start_date) return null
  return dayjs(formData.start_date).add(totalDays.value - 1, 'day')
})

const clearConfirmedHotel = (item: FormCity) => {
  if (!item.booked_hotel_poi_id) return
  item.booked_hotel = ''
  item.booked_hotel_poi_id = undefined
}

function openDeparturePicker(event: MouseEvent) {
  const field = event.currentTarget as HTMLInputElement
  try { field.showPicker?.() } catch { /* Fall back to the native tap behavior. */ }
}

const stepDays = (item: FormCity, delta: number) => {
  item.days = Math.min(15, Math.max(1, Math.round(Number(item.days) || 1) + delta))
}

const addCity = async () => {
  if (formData.cities.length >= 5) return
  const key = nextCityKey++
  formData.cities.push({ key, city: '', days: 2 })
  await nextTick()
  document.getElementById('city-' + key)?.focus()
}

const removeCity = (index: number) => {
  if (formData.cities.length <= 1) return
  formData.cities.splice(index, 1)
}

const togglePreference = (value: string) => {
  const index = formData.preferences.indexOf(value)
  if (index === -1) formData.preferences.push(value)
  else formData.preferences.splice(index, 1)
}

const openHistoryPlan = (planId: string) => {
  if (!planId) return
  sessionStorage.removeItem('tripPlan')
  sessionStorage.removeItem('graphData')
  sessionStorage.setItem('planId', planId)
  router.push({ path: '/result', query: { plan_id: planId } })
}

const loadHistoryPlans = async () => {
  historyLoading.value = true
  try {
    historyPlans.value = await getTripHistory(8)
  } catch (error: any) {
    historyPlans.value = []
    message.error(error.message || t('home.history.loadFailed'))
  } finally {
    historyLoading.value = false
  }
}

onMounted(loadHistoryPlans)

function getTravelerId() {
  const key = 'opentrip-traveler'
  const prior = localStorage.getItem(key)
  if (prior) return prior
  const id = globalThis.crypto?.randomUUID?.() || String(Date.now())
  localStorage.setItem(key, id)
  return id
}

const handleSubmit = async () => {
  // 校验：至少一个城市名非空
  const validCities = formData.cities.filter(cs => cs.city.trim())
  if (validCities.length !== formData.cities.length) {
    message.error(t('home.atLeastOneCity'))
    return
  }
  if (!formData.start_date) {
    message.error(t('home.messages.selectDate'))
    return
  }
  if (totalDays.value > 30) {
    message.warning(t('home.messages.travelDaysTooLong'))
    return
  }

  loading.value = true
  loadingProgress.value = 0
  loadingStage.value = 'submitted'
  progressCity.value = undefined
  progressError.value = ''
  planCode.value = ''

  try {
    sessionStorage.removeItem('tripPlan')
    sessionStorage.removeItem('graphData')
    sessionStorage.removeItem('planId')

    const citiesPayload: CityStay[] = validCities.map(cs => ({ city: cs.city.trim(), days: cs.days || 1, booked_hotel: cs.booked_hotel?.trim() || '', booked_hotel_poi_id: cs.booked_hotel_poi_id }))
    const endDate = computedEndDate.value!

    const requestData: TripFormData = {
      city: citiesPayload[0].city,
      cities: citiesPayload,
      start_date: formData.start_date,
      end_date: endDate.format('YYYY-MM-DD'),
      travel_days: totalDays.value,
      transportation: formData.transportation,
      accommodation: formData.accommodation,
      preferences: formData.preferences,
      free_text_input: formData.free_text_input,
      language: getCurrentLocale(),
      user_id: getTravelerId(),
    }

    const response = await generateTripPlan(requestData, {
      onTaskCreated: (task) => {
        planCode.value = task.plan_id || task.task_id
        loadingStage.value = 'initializing'
      },
      onTaskEvent: (event) => {
        if (event.plan_id) planCode.value = event.plan_id
        if (event.status !== 'failed') {
          loadingStage.value = event.stage
          progressCity.value = event.city_progress
          if (Number.isFinite(event.progress)) loadingProgress.value = Math.max(0, Math.min(100, event.progress))
        }
      }
    })

    if (response.success && response.data) {
      loadingProgress.value = 100
      loadingStage.value = 'completed'
      const planId = response.plan_id || planCode.value
      sessionStorage.setItem('tripPlan', JSON.stringify(response.data))
      if (response.graph_data) sessionStorage.setItem('graphData', JSON.stringify(response.graph_data))
      if (planId) sessionStorage.setItem('planId', planId)
      message.success(t('home.messages.generateSuccess'))
      setTimeout(() => {
        if (planId) {
          router.push({ path: '/result', query: { plan_id: planId } })
        } else {
          router.push('/result')
        }
      }, 500)
    } else {
      sessionStorage.removeItem('tripPlan')
      sessionStorage.removeItem('graphData')
      sessionStorage.removeItem('planId')
      progressError.value = response.message || t('home.messages.generateFailed')
    }
  } catch (error: any) {
    sessionStorage.removeItem('tripPlan')
    sessionStorage.removeItem('graphData')
    sessionStorage.removeItem('planId')
    progressError.value = error.message || t('home.messages.generateRetry')
  }
}
</script>

<style scoped>
.ot-home-form {
  container-type: inline-size;
  --form-ink: #19354f;
  --form-border: #c9dae8;
  --form-accent: #245d92;
  --form-tint: #eaf4fc;
  --trip-field-height: 44px;
}
.ot-home-form label, .ot-option-field legend { color: var(--form-ink); font-size: 14px; font-weight: 650; }
.ot-form-cities { display: grid; gap: 12px; }
.ot-home-form .ot-trip-fields { grid-template-columns: minmax(0, 1fr) minmax(136px, 1fr) minmax(108px, .74fr); gap: 10px; }
.ot-home-form .ot-extra-city { grid-template-columns: minmax(0, 1fr) minmax(108px, .39fr); margin-top: 0; }
.ot-home-form .ot-trip-fields .ot-city-field { grid-column: auto; }
.ot-home-form .ot-trip-fields .ot-trip-field {
  display: grid; align-content: start; align-items: start; gap: 6px; min-width: 0; line-height: 1.45;
}
.ot-home-form .ot-trip-field > :is(input, .ot-stepper, .ot-date-control) {
  display: block; width: 100%; min-width: 0; height: var(--trip-field-height);
  min-height: var(--trip-field-height); margin: 0;
}
.ot-home-form .ot-trip-field .ot-stepper { display: grid; }
/* The visible field owns the layout. iOS's native date widget only handles input;
   its intrinsic minimum size cannot stretch the form or overlay the day stepper. */
.ot-home-form .ot-departure-field .ot-date-control {
  position: relative; isolation: isolate; overflow: hidden;
  display: flex; align-items: center; justify-content: space-between; gap: 5px; padding-inline: 10px;
  border: 1px solid var(--form-border); border-radius: 8px; background: #fcfeff;
  color: var(--form-ink); cursor: pointer;
}
.ot-home-form .ot-date-copy {
  min-width: 0; font: 400 15px/1.25 var(--sans);
  font-variant-numeric: tabular-nums; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.ot-home-form .ot-date-copy.is-empty { color: #526b82; }
.ot-home-form .ot-date-control svg { flex-shrink: 0; color: #3a648a; pointer-events: none; }
.ot-home-form .ot-date-control input[type="date"] {
  position: absolute; inset: 0; z-index: 1; display: block;
  width: 100%; height: 100%; min-width: 0; min-height: 0; max-width: 100%; max-height: 100%;
  opacity: 0; margin: 0; padding: 0; border: 0; cursor: pointer;
}
.ot-home-form .ot-date-control:focus-within {
  border-color: #5791bc; outline: 2px solid #5791bc; outline-offset: -1px;
}
.ot-form-city + .ot-form-city { padding-top: 12px; border-top: 1px dashed var(--form-border); }
.ot-city-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 7px; color: var(--form-ink); font-size: 14px; font-weight: 700; }
.ot-city-remove { background: none; border: 0; border-radius: 6px; color: #526c84; min-height: 34px; padding: 4px 9px; font-size: 13px; }
.ot-city-remove:hover { background: var(--form-tint); }
.ot-home-form :is(input:not([type=radio]),textarea) {
  width: 100%; min-height: 44px; padding: 8px 10px; margin-top: 6px; border: 1px solid var(--form-border);
  border-radius: 8px; background: #fcfeff; box-shadow: none; color: var(--form-ink); font-size: 15px;
}
.ot-home-form :is(input,textarea)::placeholder { color: #667d91; opacity: 1; }
.ot-home-form :is(input:not([type=radio]), textarea):focus { border-color: #6e9cc2; }
.ot-booking-row { margin-top: 12px; }
.ot-home-form .ot-add-city {
  justify-self: start; min-height: 38px; margin: 0; padding: 4px 9px;
  border: 1px solid #cbddea; background: #f9fcff; color: var(--form-accent); font-weight: 650;
}
.ot-home-form .ot-add-city:hover { text-decoration: none; background: var(--form-tint); }
.ot-add-city span { margin-inline-end: 2px; }
.ot-stepper {
  display: grid; grid-template-columns: 32px minmax(0, 1fr) 32px; align-items: stretch;
  margin-top: 6px; min-height: 44px; background: #fcfeff; border: 1px solid var(--form-border); border-radius: 8px;
}
.ot-stepper button { padding: 0; border: 0; border-radius: 6px; background: transparent; color: var(--form-accent); font-size: 17px; line-height: 1; }
.ot-stepper button:hover:not(:disabled) { background: var(--form-tint); }
.ot-stepper button:disabled { color: #506b83; }
.ot-home-form .ot-stepper input[type=number] {
  appearance: textfield; -moz-appearance: textfield; padding: 0; margin: 0; border: 0; text-align: center; min-height: 0; height: 100%;
  font-variant-numeric: tabular-nums; background: transparent;
}
.ot-stepper input::-webkit-outer-spin-button, .ot-stepper input::-webkit-inner-spin-button { -webkit-appearance: none; margin: 0; }
.ot-form-preferences { display: grid; gap: 12px; border-top: 1px solid var(--form-border); margin-top: 17px; padding-top: 13px; }
.ot-form-preferences h2 { margin: 0; font-size: 17px; font-weight: 720; color: var(--form-ink); }
.ot-option-field legend { float: none; width: auto; margin: 0 0 6px; }
.ot-option-group { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; }
.ot-option-group--stay { grid-template-columns: repeat(4, minmax(0, 1fr)); }
.ot-option { position: relative; cursor: pointer; }
.ot-home-form .ot-option input {
  position: absolute; width: 1px; height: 1px; min-height: 0; padding: 0; margin: 0;
  border: 0; opacity: 0; clip-path: inset(50%);
}
.ot-option > span {
  display: flex; align-items: center; justify-content: center; padding: 5px 4px; min-height: 42px;
  border: 1px solid var(--form-border); border-radius: 8px; background: #fcfeff; text-align: center;
  font-size: 13px; font-weight: 550; line-height: 1.3; white-space: nowrap;
}
.ot-option > span::before {
  content: ''; display: inline-block; flex: none; width: 12px; height: 12px; margin-inline-end: 6px;
  border: 1px solid #8ea8bb; border-radius: 50%;
}
.ot-option:hover > span { background: #f2f8fd; }
.ot-option input:checked + span { border-color: #87b2d4; background: var(--form-tint); color: #194d79; font-weight: 720; }
.ot-option input:checked + span::before { border: 4px solid #3373a6; background: #fff; }
.ot-option input:focus-visible + span, .ot-home-form :is(button,summary,input,textarea):focus-visible {
  outline: 2px solid #28649b; outline-offset: 2px;
}
.ot-extra-prefs, .ot-trip-notes { margin: 0; }
.ot-extra-prefs summary {
  display: flex; align-items: center; gap: 6px; min-height: 38px; padding: 3px 0; border-radius: 5px; list-style: none;
}
.ot-extra-prefs summary::-webkit-details-marker { display: none; }
.ot-extra-prefs summary > .ot-extra-title { color: var(--form-ink); font-size: 14px; font-weight: 650; }
.ot-extra-prefs svg { margin-inline-start: auto; transition: transform 150ms ease; }
.ot-extra-prefs[open] svg { transform: rotate(180deg); }
.ot-chip-list { display: flex; flex-wrap: wrap; gap: 7px; margin: 4px 0 2px; }
.ot-interest {
  padding: 4px 10px; min-height: 36px; border: 1px solid var(--form-border); border-radius: 8px;
  background: #fcfeff; color: var(--form-ink); font-size: 13px;
}
.ot-interest:is(:hover,[aria-pressed=true]) { background: var(--form-tint); border-color: #87b2d4; }
.ot-interest[aria-pressed=true] { color: #194d79; font-weight: 700; }
.ot-home-form .ot-trip-notes textarea { display: block; min-height: 64px; resize: vertical; }
.ot-trip-notes > span { color: #4b647a; font-size: 12px; font-weight: 400; margin-inline-start: 3px; }
.ot-plan-total { line-height: 1.45; color: #3f5971; font-size: 14px; }
.ot-plan-total b { color: var(--form-ink); font-variant-numeric: tabular-nums; }
.ot-plan-total small { font-size: 12px; }
@container (max-width: 420px) {
  .ot-home-form .ot-trip-fields { grid-template-columns: minmax(0, 1fr) minmax(108px, .78fr); }
  .ot-home-form .ot-trip-fields:not(.ot-extra-city) .ot-city-field { grid-column: 1 / -1; }
  .ot-option > span::before { display: none; }
  .ot-option input:checked + span { box-shadow: inset 0 0 0 1px #87b2d4; }
  .ot-plan-total small { display: block; }
}
@container (max-width: 300px) {
  .ot-option-group--stay { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .ot-home-form .ot-trip-fields:not(.ot-extra-city) { grid-template-columns: minmax(0, 1fr) minmax(110px, .80fr); }
  .ot-home-form .ot-submit-row { flex-direction: column; align-items: stretch; }
  .ot-plan-total small { display: inline; }
}
@media (pointer: coarse) {
  .ot-home-form :is(input:not([type=radio]),textarea) { font-size: 16px; }
  .ot-home-form { --trip-field-height: 46px; }
  .ot-home-form .ot-date-copy { font-size: 16px; }
  .ot-stepper { grid-template-columns: 36px minmax(0, 1fr) 36px; }
  .ot-home-form :is(.ot-add-city,.ot-interest,.ot-city-remove), .ot-extra-prefs summary, .ot-option > span { min-height: 44px; }
}
@media (prefers-reduced-motion: reduce) {
  .ot-extra-prefs svg { transition: none; }
}
@media (forced-colors: active) {
  .ot-option input:checked + span { border-color: Highlight; }
  .ot-option input:checked + span::before { border-color: Highlight; }
}
</style>
