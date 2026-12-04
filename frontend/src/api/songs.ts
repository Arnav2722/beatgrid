// import apiClient from './client';
// import type { Song, SongAnalysis } from '../types';

// export async function uploadSongs(files: File[], userId?: number): Promise<Song[]> {
//   const formData = new FormData();
//   files.forEach((f) => formData.append('files', f));
//   if (userId) formData.append('user_id', String(userId));
//   const res = await apiClient.post<Song[]>('/api/songs/upload', formData);
//   return res.data;
// }

// export async function analyzeSong(songId: number): Promise<SongAnalysis> {
//   const res = await apiClient.post<SongAnalysis>('/api/songs/analyze', null, {
//     params: { song_id: songId },
//   });
//   return res.data;
// }

// export async function getSongAnalysis(songId: number): Promise<SongAnalysis> {
//   const res = await apiClient.get<SongAnalysis>(`/api/songs/${songId}/analysis`);
//   return res.data;
// }

import apiClient from "./client";
import type { Song, SongAnalysis } from "../types";

export async function uploadSongs(
  files: File[],
  userId?: number,
): Promise<Song[]> {
  const formData = new FormData();
  files.forEach((f) => formData.append("files", f));
  if (userId !== undefined && userId !== null) {
    formData.append("user_id", String(userId));
  }

  const res = await apiClient.post<Song[]>("/api/songs/upload", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
    timeout: 0,
  });
  return res.data;
}

export async function analyzeSong(songId: number): Promise<SongAnalysis> {
  const res = await apiClient.post<SongAnalysis>("/api/songs/analyze", null, {
    params: { song_id: songId },
    timeout: 0,
  });
  return res.data;
}

export async function getSongAnalysis(songId: number): Promise<SongAnalysis> {
  const res = await apiClient.get<SongAnalysis>(
    `/api/songs/${songId}/analysis`,
  );
  return res.data;
}