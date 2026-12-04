import { useCallback, useRef } from 'react';
import { createSession, getSession, updateSession } from '../services/sessionApi.js';
import { readSessionId, writeSessionId } from '../utils/storage.js';

export function useSession(lessonId) {
  const pending = useRef(null);

  // يعيد استخدام الجلسة المحفوظة، أو ينشئ واحدة جديدة
  const ensureSession = useCallback(
    (forceNew = false) => {
      if (forceNew || !pending.current) {
        const saved = forceNew ? null : readSessionId(lessonId);
        const create = () =>
          createSession(lessonId).then((session) => {
            writeSessionId(lessonId, session.session_id);
            return session;
          });
        pending.current = (
          saved
            ? getSession(saved).catch((error) => {
                if (error.code === 'session_not_found') return create();
                throw error;
              })
            : create()
        ).catch((error) => {
          pending.current = null;
          throw error;
        });
      }
      return pending.current;
    },
    [lessonId],
  );

  const saveSection = useCallback(
    (sectionId) => {
      ensureSession()
        .then((session) => updateSession(session.session_id, sectionId))
        .catch(() => {}); // حفظ الموضع غير ضروري لاستمرار الدرس
    },
    [ensureSession],
  );

  return { ensureSession, saveSection };
}
