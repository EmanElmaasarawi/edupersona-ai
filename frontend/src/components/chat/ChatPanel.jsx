import { useEffect, useRef, useState } from 'react';
import { useSpeechInput } from '../../hooks/useSpeechInput.js';
import ErrorBanner from '../common/ErrorBanner.jsx';
import Loading from '../common/Loading.jsx';
import AssistantMessage from './AssistantMessage.jsx';
import UserMessage from './UserMessage.jsx';

export default function ChatPanel({ messages, loading, error, onSend, onRetry, onClear }) {
  const [draft, setDraft] = useState('');
  const list = useRef(null);
  const voice = useSpeechInput((text) => setDraft(text.slice(0, 500)));

  useEffect(() => {
    list.current.scrollTop = list.current.scrollHeight;
  }, [messages, loading, error]);

  const submit = (event) => {
    event.preventDefault();
    if (onSend(draft)) setDraft('');
  };

  return (
    <section className="chat" aria-label="الشات">
      {messages.length > 0 && (
        <button type="button" className="ghost clear" onClick={onClear} disabled={loading}>
          محادثة جديدة
        </button>
      )}
      <div className="messages" ref={list} aria-live="polite">
        {!messages.length && <p className="empty">اسأل أي سؤال عن الدرس.</p>}
        {messages.map((m, i) =>
          m.role === 'user' ? (
            <UserMessage key={i} text={m.text} />
          ) : (
            <AssistantMessage key={i} text={m.text} citations={m.citations} />
          ),
        )}
        {loading && <Loading label="جاري تجهيز الإجابة…" />}
        {error && <ErrorBanner message={error} onRetry={onRetry} />}
      </div>
      {voice.error && <p className="voice-error">{voice.error}</p>}
      <form onSubmit={submit}>
        {voice.supported && (
          <button
            type="button"
            className={voice.listening ? 'mic listening' : 'mic ghost'}
            onClick={voice.toggle}
            aria-label={voice.listening ? 'إيقاف التسجيل' : 'اسأل بصوتك'}
          >
            🎤
          </button>
        )}
        <input
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          maxLength={500}
          placeholder="اكتب سؤالك هنا"
          aria-label="سؤالك"
        />
        <button type="submit" disabled={loading || !draft.trim()}>
          إرسال
        </button>
      </form>
    </section>
  );
}
