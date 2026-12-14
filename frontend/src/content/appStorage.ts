export const appStorageKeys = {
  apiBase: 'opentrip.runtime.api_base_url',
  mapKey: 'opentrip.runtime.amap_web_js_key',
  googleKey: 'opentrip.runtime.google_maps_api_key',
  userId: 'opentrip.user_id',
  locale: 'opentrip-locale',
} as const

let migrated = false
export function migrateAppStorage() {
  if (migrated || typeof window === 'undefined') return
  // Read old browser preferences only to migrate them; don't reset the anonymous ID.
  const previousNamespace = 'tripstar'
  try {
    const store = window.localStorage
    for (const key of Object.values(appStorageKeys)) {
      const oldKey = key.replace(/^opentrip/, previousNamespace)
      const oldValue = store.getItem(oldKey)
      if (oldValue !== null) {
        if (store.getItem(key) === null) store.setItem(key, oldValue)
        store.removeItem(oldKey)
      }
    }
    migrated = true
  } catch {
    // Leave the old values intact if storage cannot be written.
  }
}
