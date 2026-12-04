const key = (lessonId) => `edupersona.session.${lessonId}`;

export function readSessionId(lessonId) {
  try {
    return localStorage.getItem(key(lessonId));
  } catch {
    return null;
  }
}

export function writeSessionId(lessonId, sessionId) {
  try {
    localStorage.setItem(key(lessonId), sessionId);
  } catch {
    // التخزين غير متاح: الجلسة تعيش حتى إغلاق الصفحة
  }
}

const chatKey = (lessonId) => `edupersona.chat.${lessonId}`;

export function readMessages(lessonId) {
  try {
    const saved = JSON.parse(localStorage.getItem(chatKey(lessonId)));
    return Array.isArray(saved) ? saved : [];
  } catch {
    return [];
  }
}

export function writeMessages(lessonId, messages) {
  try {
    localStorage.setItem(chatKey(lessonId), JSON.stringify(messages.slice(-40)));
  } catch {
    // التخزين غير متاح: المحادثة تبقى حتى إغلاق الصفحة
  }
}
