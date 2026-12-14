<script setup lang="ts">
import type { Attraction, DayPlan } from '@/types'
import { computed, reactive, watch } from 'vue'
import SpotPhotoStack from '@/components/SpotPhotoStack.vue'
import { spotPhotoChoices } from '@/content/spotPhotoChoices'
import { routeModeText } from '@/content/routeModeText'
const props = defineProps<{ day: DayPlan; city?: string; mapLinkPrefix?: string; descriptionDrafts?: string[]; saving?: boolean; photos: (spot: Attraction, index: number, city: string)=>string }>()
const emit = defineEmits<{ map: [target: number | 'end', event: MouseEvent]; description: [index: number, text: string] }>()
const stopLegs = computed(() => props.day.route_legs ?? [])
const startName = computed(() => props.day.custom_anchors ? props.day.start_anchor?.name
  : !props.day.is_transfer_day ? props.day.hotel?.name : undefined)
const endName = computed(() => props.day.custom_anchors ? props.day.end_anchor?.name : props.day.hotel?.name)
const legBetween = (origin: string | undefined, destination: string | undefined, position: number) => {
  if (!origin || !destination) return undefined
  const ordered = stopLegs.value[position]
  return ordered?.origin === origin && ordered.destination === destination ? ordered
    : stopLegs.value.find(leg => leg.origin === origin && leg.destination === destination)
}
const morningLeg = computed(() => legBetween(startName.value, props.day.attractions[0]?.name, 0))
const outboundLegs = computed(() => props.day.attractions.map((spot, index) =>
  legBetween(spot.name, props.day.attractions[index+1]?.name || endName.value, index + (startName.value ? 1 : 0))))
const minutes = (seconds: number) => Math.ceil(seconds / 60)
const missing = reactive(new Set<string>())
watch(() => props.day, () => missing.clear())
const cityName = () => props.city || props.day.city || ''
const galleries = computed(() => props.day.attractions.map((spot,index) =>
  spotPhotoChoices(spot, cityName(), props.photos(spot,index,cityName())).filter(item => !missing.has(item.url))
))
</script>

<template>
  <p v-if="day.hotel" class="ot-stay">{{ day.custom_anchors ? '住宿' : day.is_transfer_day ? '当晚住宿' : '起点与终点' }} · <b>{{ day.hotel.name }}</b><span v-if="day.hotel.source === 'recommended'"> · 推荐，未预订</span><span v-if="day.hotel_status === 'unresolved_location'"> · 地址待核对</span><span v-if="day.hotel.avg_spend_cny && day.hotel.avg_spend_cny > 0" class="ot-hotel-spend"> · 高德人均消费参考 ¥{{ day.hotel.avg_spend_cny.toLocaleString('zh-CN') }}</span><small v-if="day.hotel_reason && day.hotel.source === 'recommended'" class="ot-hotel-reason">{{ day.hotel_reason }}</small></p>
  <p v-else-if="!day.hotel && day.hotel_status && !day.custom_anchors" class="ot-stay">酒店待确认</p>
  <p v-if="day.custom_anchors && (day.start_anchor || day.end_anchor)" class="ot-stay">起点 · <b>{{ day.start_anchor?.name || day.attractions[0]?.name || '未设置' }}</b>　终点 · <b>{{ day.end_anchor?.name || day.attractions[day.attractions.length - 1]?.name || '未设置' }}</b></p>
  <div v-if="morningLeg" class="ot-x-transfer ot-morning-leg">
    <div><strong>{{ morningLeg.origin }} → {{ morningLeg.destination }}</strong>
      <span>{{ routeModeText(morningLeg) }} · {{ morningLeg.status === 'verified' && morningLeg.duration_s != null ? '约 ' + minutes(morningLeg.duration_s) + ' 分钟' : '暂无已核验路线' }}</span>
      <span v-if="morningLeg.schedule_conflict" class="ot-leg-caution">时间偏紧</span></div>
    <button type="button" class="ot-link ot-map-jump" :id="mapLinkPrefix && mapLinkPrefix+'-departure'" @click="emit('map', 0, $event)">查看路线</button>
  </div>
  <ol v-if="day.attractions.length" class="ot-x-story">
    <li v-for="(spot, index) in day.attractions" :key="index" class="ot-x-stop">
      <div class="ot-x-time"><span>第 {{ index + 1 }} 站</span><time v-if="spot.start_time">{{ spot.start_time }}</time></div>
      <div class="ot-x-storyBody">
        <article class="ot-x-spot" :class="{ 'ot-has-photo': galleries[index]?.length }">
          <SpotPhotoStack v-if="galleries[index]?.length" :items="galleries[index]!" :place="spot.name"
            :approximate="spot.location_match === 'provider_first'" @unavailable="missing.add($event)" />
          <div class="ot-x-spotcopy">
            <div class="ot-x-kicker">建议停留 {{ spot.visit_duration }} 分钟</div>
            <h3>{{ spot.name }}</h3>
            <label v-if="descriptionDrafts" class="ot-notes-field ot-spot-note">
              <span><b>景点说明</b></span>
              <textarea rows="3" :value="descriptionDrafts[index]" :aria-label="spot.name+'的景点说明'"
                :maxlength="Math.max(3000, spot.description?.length || 0)" :disabled="saving"
                @input="emit('description', index, ($event.target as HTMLTextAreaElement).value)"></textarea>
            </label>
            <p v-else-if="spot.description" class="ot-saved-description">{{ spot.description }}</p>
            <p v-if="spot.address" class="ot-spot-address">{{ spot.address }}</p>
            <p v-if="spot.reservation_required" class="ot-x-warn">预约提醒：{{ spot.reservation_tips || '请提前核实' }}</p>
          </div>
        </article>
        <div v-for="leg in outboundLegs[index] ? [outboundLegs[index]!] : []" :key="index" class="ot-x-transfer">
          <div><strong>{{ leg.origin }} → {{ leg.destination }}</strong>
            <span>{{ routeModeText(leg) }} · {{ leg.status === 'verified' && leg.duration_s != null ? '约 ' + minutes(leg.duration_s) + ' 分钟' : '暂无已核验路线' }}</span>
            <span v-if="leg.schedule_conflict" class="ot-leg-caution">时间偏紧</span></div>
          <button type="button" class="ot-link ot-map-jump" :id="mapLinkPrefix && mapLinkPrefix+'-leg-'+index"
            @click="emit('map', index+1 < day.attractions.length ? index+1 : 'end', $event)">查看路线</button>
        </div>
      </div>
    </li>
  </ol>
  <p v-else class="ot-x-empty-text">当天暂未安排景点。</p>
  <p v-if="day.meals.length" class="ot-stay">餐饮 · {{ day.meals.map(m=>m.name).join(' · ') }}</p>
</template>
