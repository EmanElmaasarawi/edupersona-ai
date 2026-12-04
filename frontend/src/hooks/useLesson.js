import { useCallback, useEffect, useState } from 'react';
import { getLesson } from '../services/lessonApi.js';

export function useLesson(lessonId) {
  const [state, setState] = useState({ lesson: null, error: null });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let active = true;
    setState({ lesson: null, error: null });
    getLesson(lessonId)
      .then((lesson) => active && setState({ lesson, error: null }))
      .catch((error) => active && setState({ lesson: null, error: error.message }));
    return () => {
      active = false;
    };
  }, [lessonId, attempt]);

  const retry = useCallback(() => setAttempt((n) => n + 1), []);
  return { ...state, retry };
}
