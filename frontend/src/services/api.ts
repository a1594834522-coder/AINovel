import axios from 'axios';
import { API_BASE } from './config';

const api = axios.create({ baseURL: API_BASE });

// Inspiration
export async function createInspiration(payload: {
  title: string;
  description: string;
  target_chapters: number;
  genre?: string[];
  style?: string;
  theme?: string;
  seeds?: any;
}) {
  const { data } = await api.post('/api/inspiration', payload);
  return data;
}

// Outline
export async function createOutline(payload: {
  inspiration_id: string;
  target_chapters: number;
  complexity?: 'simple' | 'medium' | 'complex';
  pacing?: 'slow' | 'balanced' | 'fast';
  additional_instructions?: string;
}) {
  const { data } = await api.post('/api/outline', payload);
  return data;
}

export async function createOutlineBatch(payload: { inspiration_id: string; start_chapter: number; count?: number; }) {
  const { data } = await api.post('/api/outline/batch', payload);
  return data;
}

// Chapter
export async function createChapter(novelId: string, payload: {
  outline_id: string;
  chapter_number: number;
  writing_style?: 'concise' | 'detailed' | 'literary' | 'conversational';
  include_global_lines?: boolean;
  additional_instructions?: string;
}) {
  const { data } = await api.post(`/api/novel/${novelId}/chapter`, payload);
  return data;
}

export async function listChapters(novelId: string) {
  const { data } = await api.get(`/api/novel/${novelId}/chapter`);
  return data;
}

export async function getOutlinesByInspiration(inspirationId: string) {
  const { data } = await api.get(`/api/outline/inspiration/${inspirationId}`);
  return data;
}

// Global Lines
export async function getGlobalLines(novelId: string) {
  const { data } = await api.get(`/api/novel/${novelId}/global-lines`);
  return data;
}

export async function putGlobalLines(novelId: string, payload: {
  worldline: any; characterline: any; relationshipline: any;
}) {
  const { data } = await api.put(`/api/novel/${novelId}/global-lines`, payload);
  return data;
}

export async function postGlobalLinesPrompt(
  novelId: string,
  payload: { prompt: string; target?: 'worldline'|'characterline'|'relationshipline' }
) {
  const { data } = await api.post(`/api/novel/${novelId}/global-lines/prompt`, payload);
  return data;
}

export async function patchCharacterStats(
  novelId: string,
  payload: {
    name: string;
    wealth_delta?: number; power_delta?: number; intelligence_delta?: number;
    set_wealth?: number; set_power?: number; set_intelligence?: number;
    add_items?: string[]; remove_items?: string[]; description?: string;
  }
) {
  const { data } = await api.patch(`/api/novel/${novelId}/global-lines/character-stats`, payload);
  return data;
}

export default api;
// Candidates (审核队列)
export async function listCandidates(novelId: string, type?: 'character'|'relationship') {
  const url = `/api/novel/${novelId}/global-lines/candidates` + (type? `?typ=${type}`: '');
  const { data } = await api.get(url);
  return data;
}

export async function approveCandidate(novelId: string, id: string) {
  const { data } = await api.post(`/api/novel/${novelId}/global-lines/candidates/${id}/approve`, {});
  return data;
}

export async function rejectCandidate(novelId: string, id: string, reason?: string) {
  const { data } = await api.post(`/api/novel/${novelId}/global-lines/candidates/${id}/reject`, { reason });
  return data;
}
