import { useEffect, useRef, useState } from 'react';
import { canSpeak, speak, stopSpeaking } from '../../utils/speech.js';

export default function SpeakButton({ text }) {
  const [speaking, setSpeaking] = useState(false);
  const active = useRef(false);

  // إيقاف الصوت عند تغيير النص أو مغادرة الصفحة
  useEffect(
    () => () => {
      if (active.current) stopSpeaking();
      active.current = false;
      setSpeaking(false);
    },
    [text],
  );

  if (!canSpeak) return null;

  const done = () => {
    active.current = false;
    setSpeaking(false);
  };
  const toggle = () => {
    if (speaking) {
      stopSpeaking();
      return done();
    }
    speak(text, done);
    active.current = true;
    setSpeaking(true);
  };

  return (
    <button type="button" className="ghost" onClick={toggle}>
      {speaking ? '⏹ إيقاف' : '🔊 استمع'}
    </button>
  );
}
