import { useCallback, useEffect, useRef, useState } from 'react';
import { sendQuestion } from '../services/chatApi.js';
import { readMessages, writeMessages } from '../utils/storage.js';

export function useChat(lessonId, ensureSession) {
  const [messages, setMessages] = useState(() => readMessages(lessonId));
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const busy = useRef(false);
  const lastRequest = useRef(null);

  useEffect(() => writeMessages(lessonId, messages), [lessonId, messages]);

  const run = useCallback(
    async ({ question, sectionId }) => {
      busy.current = true;
      setLoading(true);
      setError(null);
      const ask = (session) =>
        sendQuestion({
          session_id: session.session_id,
          lesson_id: lessonId,
          section_id: sectionId,
          question,
        });
      try {
        let reply;
        try {
          reply = await ask(await ensureSession());
        } catch (failure) {
          if (failure.code !== 'session_not_found') throw failure;
          reply = await ask(await ensureSession(true));
        }
        setMessages((list) => [...list, { role: 'assistant', text: reply.answer, citations: reply.citations }]);
      } catch (failure) {
        setError(failure.message);
      } finally {
        busy.current = false;
        setLoading(false);
      }
    },
    [lessonId, ensureSession],
  );

  const send = useCallback(
    (question, sectionId) => {
      const text = question.trim();
      if (!text || busy.current) return false;
      lastRequest.current = { question: text, sectionId };
      setMessages((list) => [...list, { role: 'user', text }]);
      run(lastRequest.current);
      return true;
    },
    [run],
  );

  const retry = useCallback(() => {
    if (lastRequest.current && !busy.current) run(lastRequest.current);
  }, [run]);

  // محادثة جديدة = جلسة جديدة حتى لا يتذكر الخادم الأسئلة القديمة
  const clear = useCallback(() => {
    if (busy.current) return;
    lastRequest.current = null;
    setMessages([]);
    setError(null);
    ensureSession(true).catch(() => {});
  }, [ensureSession]);

  return { messages, loading, error, send, retry, clear };
}
