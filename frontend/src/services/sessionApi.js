import { request, USE_MOCK } from './apiClient.js';
import { mockSession } from './mocks.js';

export const createSession = (lessonId) =>
  USE_MOCK ? mockSession(lessonId) : request('/api/sessions', { method: 'POST', body: { lesson_id: lessonId } });

export const getSession = (sessionId) =>
  USE_MOCK ? mockSession('water-cycle') : request(`/api/sessions/${encodeURIComponent(sessionId)}`);

export const updateSession = (sessionId, sectionId) =>
  USE_MOCK
    ? Promise.resolve()
    : request(`/api/sessions/${encodeURIComponent(sessionId)}`, {
        method: 'PATCH',
        body: { current_section_id: sectionId },
      });
