import { useState } from 'react';

export default function Sidebar({ lessons, lessonId, sectionId, onSelect }) {
  const [open, setOpen] = useState(false); // للموبايل فقط

  const choose = (lesson, section) => {
    onSelect(lesson, section);
    if (section) setOpen(false);
  };

  return (
    <aside className={open ? 'sidebar open' : 'sidebar'}>
      <button type="button" className="sidebar-toggle" aria-expanded={open} onClick={() => setOpen(!open)}>
        ☰ الدروس
      </button>
      <nav aria-label="الدروس والموضوعات">
        {lessons.map((lesson) => {
          const active = lesson.id === lessonId;
          return (
            <div key={lesson.id}>
              <button
                type="button"
                className={active ? 'lesson-link active' : 'lesson-link'}
                aria-expanded={active}
                onClick={() => !active && choose(lesson.id)}
              >
                {lesson.title}
              </button>
              {active && (
                <ul>
                  {lesson.sections.map((section, i) => (
                    <li key={section.id}>
                      <button
                        type="button"
                        className={section.id === sectionId ? 'topic active' : 'topic'}
                        aria-current={section.id === sectionId ? 'page' : undefined}
                        onClick={() => choose(lesson.id, section.id)}
                      >
                        {i + 1}. {section.title}
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          );
        })}
      </nav>
    </aside>
  );
}
