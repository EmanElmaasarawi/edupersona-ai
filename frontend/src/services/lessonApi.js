import { request, USE_MOCK } from './apiClient.js';
import { mockLesson, mockLessons } from './mocks.js';

export const getLesson = (lessonId) =>
  USE_MOCK ? mockLesson() : request(`/api/lessons/${encodeURIComponent(lessonId)}`);

export const getLessons = () => (USE_MOCK ? mockLessons() : request('/api/lessons'));
