import lesson from './mockLesson.json';

const delay = (value) => new Promise((resolve) => setTimeout(() => resolve(value), 400));

export const mockLesson = () => delay(lesson);

export const mockLessons = () => delay([lesson]);

export const mockSession = (lessonId) =>
  delay({ session_id: 'mock-session', lesson_id: lessonId, current_section_id: lesson.sections[0].id });

export const mockChat = ({ session_id, section_id }) => {
  const section = lesson.sections.find((s) => s.id === section_id) || lesson.sections[0];
  return delay({
    session_id,
    answer: `(رد تجريبي) ${section.content} [1]`,
    grounded: true,
    citations: [
      { id: 1, source: section.source, page: section.page, section: section.title, snippet: section.content },
    ],
  });
};
