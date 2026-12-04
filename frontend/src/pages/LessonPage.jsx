import { useEffect } from 'react';
import ChatPanel from '../components/chat/ChatPanel.jsx';
import ErrorBanner from '../components/common/ErrorBanner.jsx';
import Loading from '../components/common/Loading.jsx';
import LessonContent from '../components/lesson/LessonContent.jsx';
import LessonNav from '../components/lesson/LessonNav.jsx';
import { useChat } from '../hooks/useChat.js';
import { useLesson } from '../hooks/useLesson.js';
import { useSession } from '../hooks/useSession.js';

export default function LessonPage({ lessonId, sectionId, onSectionChange, onRestore }) {
  const { lesson, error, retry } = useLesson(lessonId);
  const { ensureSession, saveSection } = useSession(lessonId);
  const chat = useChat(lessonId, ensureSession);

  // استرجاع آخر قسم محفوظ في الجلسة
  useEffect(() => {
    if (!lesson || sectionId) return;
    const first = lesson.sections[0].id;
    ensureSession()
      .then((session) => {
        const known = lesson.sections.some((s) => s.id === session.current_section_id);
        onRestore(lessonId, known ? session.current_section_id : first);
      })
      .catch(() => onRestore(lessonId, first));
  }, [lesson, sectionId, lessonId, ensureSession, onRestore]);

  useEffect(() => {
    if (lesson && sectionId) saveSection(sectionId);
  }, [lesson, sectionId, saveSection]);

  if (error) {
    return (
      <main className="center">
        <ErrorBanner message={error} onRetry={retry} />
      </main>
    );
  }
  if (!lesson) {
    return (
      <main className="center">
        <Loading label="جاري تحميل الدرس…" />
      </main>
    );
  }

  const index = Math.max(0, lesson.sections.findIndex((s) => s.id === sectionId));
  const section = lesson.sections[index];

  return (
    <main className="layout">
      <section className="lesson">
        <h1>{lesson.title}</h1>
        <p className="description">{lesson.description}</p>
        <progress value={index + 1} max={lesson.sections.length} aria-label="تقدمك في الدرس" />
        <LessonContent section={section} />
        <LessonNav
          index={index}
          total={lesson.sections.length}
          onChange={(next) => onSectionChange(lessonId, lesson.sections[next].id)}
        />
      </section>
      <ChatPanel
        messages={chat.messages}
        loading={chat.loading}
        error={chat.error}
        onSend={(question) => chat.send(question, section.id)}
        onRetry={chat.retry}
        onClear={chat.clear}
      />
    </main>
  );
}
