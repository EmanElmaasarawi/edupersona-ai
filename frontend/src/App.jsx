import { useCallback, useEffect, useState } from 'react';
import Header from './components/layout/Header.jsx';
import Sidebar from './components/layout/Sidebar.jsx';
import LessonPage from './pages/LessonPage.jsx';
import { getLessons } from './services/lessonApi.js';

const fromUrl = () => new URLSearchParams(window.location.search).get('lesson') || 'water-cycle';

export default function App() {
  const [lessons, setLessons] = useState([]);
  // sectionId = null يعني: استرجع آخر موضع محفوظ
  const [place, setPlace] = useState(() => ({ lessonId: fromUrl(), sectionId: null }));

  useEffect(() => {
    getLessons().then(setLessons).catch(() => {}); // الخطأ يظهر في صفحة الدرس
    const back = () => setPlace({ lessonId: fromUrl(), sectionId: null });
    window.addEventListener('popstate', back);
    return () => window.removeEventListener('popstate', back);
  }, []);

  const select = useCallback((lessonId, sectionId = null) => {
    if (lessonId !== fromUrl()) {
      window.history.pushState(null, '', `?lesson=${encodeURIComponent(lessonId)}`);
    }
    setPlace({ lessonId, sectionId });
  }, []);

  const restore = useCallback((lessonId, sectionId) => {
    setPlace((p) => (p.lessonId === lessonId && !p.sectionId ? { lessonId, sectionId } : p));
  }, []);

  return (
    <>
      <Header />
      <div className="shell">
        <Sidebar lessons={lessons} lessonId={place.lessonId} sectionId={place.sectionId} onSelect={select} />
        <LessonPage
          key={place.lessonId}
          lessonId={place.lessonId}
          sectionId={place.sectionId}
          onSectionChange={select}
          onRestore={restore}
        />
      </div>
    </>
  );
}
