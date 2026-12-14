import type { RouteLeg } from '@/types'

const modeNames = { transit: '公交 / 地铁', walking: '步行', driving: '驾车' }

export function routeModeText(leg: RouteLeg): string {
  if (leg.requested_mode === 'transit' && leg.mode === 'driving') return '驾车备选'
  return modeNames[leg.mode] || '路线'
}
