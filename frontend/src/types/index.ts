export interface Song {
  id: number;
  original_filename: string;
  stored_filename: string;
  duration: number | null;
  sample_rate: number | null;
  file_format: string | null;
  file_size: number | null;
  uploaded_at: string;
}

export interface SongAnalysis {
  id: number;
  song_id: number;
  bpm: number | null;
  estimated_key: string | null;
  energy_score: number | null;
  beat_positions: number[];
  analysis_metadata: Record<string, unknown> | null;
  created_at: string;
}

export interface SongWithAnalysis extends Song {
  analysis?: SongAnalysis;
}

export interface PairScore {
  song_a_id: number;
  song_b_id: number;
  bpm_score: number;
  key_score: number;
  energy_score: number;
  transition_score: number;
  total_score: number;
}

export interface Permutation {
  order: number[];
  score: number;
  pair_scores: Record<string, number>;
}

export interface CompatibilityResult {
  recommended_order: number[];
  overall_score: number;
  pair_scores: PairScore[];
  all_permutations: Permutation[];
}

export interface MixTransition {
  id: number;
  mix_id: number;
  source_song_id: number;
  target_song_id: number;
  transition_start: number | null;
  transition_duration: number | null;
  tempo_adjustment: number | null;
  transition_type: string | null;
}

export interface Mix {
  id: number;
  mix_name: string | null;
  mixing_style: string;
  song_order: number[] | null;
  compatibility_score: number | null;
  status: 'pending' | 'processing' | 'done' | 'failed';
  progress: number;
  output_format: string | null;
  duration: number | null;
  error_message: string | null;
  created_at: string;
  transitions: MixTransition[];
}

export interface User {
  id: number;
  name: string;
  email: string;
  created_at: string;
}

export interface WsProgressMessage {
  progress?: number;
  stage?: string;
  keepalive?: boolean;
  pong?: boolean;
}

export type MixingStyle = 'party' | 'smooth' | 'club';
