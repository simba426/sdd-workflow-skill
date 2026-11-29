import { beforeEach, describe, expect, it } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { useReleasesStore } from './releases'

describe('releases store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('creates, updates, rolls back, and archives release records', () => {
    const store = useReleasesStore()
    const initialCount = store.activeRecords.length

    const created = store.createRelease({
      service: 'order-routing-core',
      version: 'v1.3.0',
      environment: 'production',
      owner: '测试工程师',
      team: '核心交易组',
      changeRef: 'CHG-500',
      summary: '新增多活单元权重灰度切换校验'
    })
    expect(created.status).toBe('pending_approval')
    expect(store.activeRecords.length).toBe(initialCount + 1)

    expect(store.updateRelease(created.id, { summary: '更新后的变更范围说明' })).toBe(true)
    expect(store.findById(created.id)?.summary).toBe('更新后的变更范围说明')

    expect(store.rollbackRelease(created.id)).toBe(true)
    expect(store.findById(created.id)?.status).toBe('rolled_back')

    expect(store.archiveReleases([created.id])).toBe(1)
    expect(store.findById(created.id)).toBeUndefined()
  })

  it('tracks dirty governance settings and supports reset and save', () => {
    const store = useReleasesStore()
    expect(store.settingsDirty).toBe(false)
    store.draftSettings.productionApprovalCount = 3
    expect(store.settingsDirty).toBe(true)
    store.resetSettings()
    expect(store.settingsDirty).toBe(false)
    store.draftSettings.canaryObservationMinutes = 30
    store.saveSettings()
    expect(store.savedSettings.canaryObservationMinutes).toBe(30)
    expect(store.settingsDirty).toBe(false)
  })
})
