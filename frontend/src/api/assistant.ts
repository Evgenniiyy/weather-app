import { apiPost } from './client';
import type { AssistantAdvice, AssistantRequest } from '../types/assistant';

export function getAssistantAdvice(
  payload: AssistantRequest,
  signal?: AbortSignal,
): Promise<AssistantAdvice> {
  return apiPost<AssistantAdvice>('/v1/assistant', payload, signal);
}
