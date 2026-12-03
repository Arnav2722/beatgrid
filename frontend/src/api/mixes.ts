import apiClient, { API_BASE } from './client';
import type { CompatibilityResult, Mix, MixingStyle } from '../types';

export async function getCompatibility(songIds: number[]): Promise<CompatibilityResult> {
  const res = await apiClient.post<CompatibilityResult>('/api/mixes/compatibility', {
    song_ids: songIds,
  });
  return res.data;
}

export interface GenerateMixParams {
  song_order: number[];
  mixing_style: MixingStyle;
  mix_name?: string;
  user_id?: number;
}

export async function generateMix(params: GenerateMixParams): Promise<Mix> {
  const res = await apiClient.post<Mix>('/api/mixes/generate', {
    song_ids: params.song_order,
    song_order: params.song_order,
    mixing_style: params.mixing_style,
    mix_name: params.mix_name,
    user_id: params.user_id,
  });
  return res.data;
}

export async function getMixStatus(mixId: number): Promise<Mix> {
  const res = await apiClient.get<Mix>(`/api/mixes/${mixId}`);
  return res.data;
}

export function getMixDownloadUrl(mixId: number, format: 'mp3' | 'wav' = 'mp3'): string {
  return `${API_BASE}/api/mixes/${mixId}/download?format=${format}`;
}
