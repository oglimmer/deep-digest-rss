import type { FeedEntry } from '@/interfaces'
import { apiFetch } from './client'

export const fetchFeeds = (): Promise<FeedEntry[]> =>
  apiFetch<FeedEntry[]>('/api/v1/feed')

// Articles the scraper gave up on in the last 24 hours, per site, biggest first.
export const fetchFailedBySite = (): Promise<Record<string, number>> =>
  apiFetch<Record<string, number>>('/api/v1/feed-item-to-process/failed-by-site', {
    silentOn401: true,
  })
