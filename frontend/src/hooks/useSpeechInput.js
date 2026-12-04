import { useEffect, useRef, useState } from 'react';
import { stopSpeaking } from '../utils/speech.js';

const Recognition = typeof window !== 'undefined' && (window.SpeechRecognition || window.webkitSpeechRecognition);

const MESSAGES = {
  'not-allowed': 'اسمح للمتصفح باستخدام الميكروفون.',
  'no-speech': 'لم أسمع شيئا، حاول مرة أخرى.',
  network: 'التعرف على الصوت يحتاج اتصالا بالإنترنت.',
};

export function useSpeechInput(onText) {
  const [listening, setListening] = useState(false);
  const [error, setError] = useState(null);
  const current = useRef(null);

  useEffect(() => () => current.current?.abort(), []);

  const toggle = () => {
    if (listening) return current.current?.stop();
    stopSpeaking();
    const recognition = new Recognition();
    recognition.lang = 'ar-EG';
    recognition.onresult = (event) => onText(event.results[0][0].transcript);
    recognition.onerror = (event) => setError(MESSAGES[event.error] || 'تعذر التعرف على الصوت.');
    recognition.onend = () => setListening(false);
    current.current = recognition;
    setError(null);
    setListening(true);
    recognition.start();
  };

  return { supported: Boolean(Recognition), listening, error, toggle };
}
