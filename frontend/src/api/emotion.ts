import client from '@/api/client';
import type { EmotionResult, EmotionRecord } from '@/types';

export function analyzeText(text: string): Promise<EmotionResult> {
  return client.post('/emotions/analyze', { text });
}

export async function getTrend(days?: number): Promise<EmotionRecord[]> {
  const data: any = await client.get('/emotions/trend', { params: { days } });
  return data?.records ?? [];
}
