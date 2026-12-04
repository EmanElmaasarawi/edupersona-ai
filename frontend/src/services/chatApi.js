import { request, USE_MOCK } from './apiClient.js';
import { mockChat } from './mocks.js';

export const sendQuestion = (payload) =>
  USE_MOCK ? mockChat(payload) : request('/api/chat', { method: 'POST', body: payload });
