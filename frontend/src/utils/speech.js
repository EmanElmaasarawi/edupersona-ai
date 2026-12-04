// قراءة النص بصوت المتصفح (Web Speech API) بدون أي خدمة خارجية في الكود
export const canSpeak = typeof window !== 'undefined' && 'speechSynthesis' in window;

export function stopSpeaking() {
  if (canSpeak) window.speechSynthesis.cancel();
}

export function speak(text, onEnd) {
  stopSpeaking();
  const clean = text.replace(/\[\d+\]/g, '').replace('(رد تجريبي)', '');
  // تقسيم النص لأن بعض المتصفحات تقطع القراءة الطويلة
  const parts = clean.match(/[^.؟!\n]+[.؟!]?/g)?.filter((p) => p.trim()) || [];
  if (!parts.length) return onEnd();
  const voice = window.speechSynthesis.getVoices().find((v) => v.lang.startsWith('ar'));
  parts.forEach((part, i) => {
    const utterance = new SpeechSynthesisUtterance(part);
    utterance.lang = voice?.lang || 'ar-SA';
    if (voice) utterance.voice = voice;
    if (i === parts.length - 1) utterance.onend = utterance.onerror = onEnd;
    window.speechSynthesis.speak(utterance);
  });
}
