# EduPersonaAI - Version 1

يحتاج: Python 3.10+ و Node.js 20.19+ (أو 22.12+)

## تشغيل الـ Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
uvicorn app.main:app --reload
```
Swagger: http://localhost:8000/docs

## تشغيل الـ Frontend (في Terminal تاني)
```bash
cd frontend
npm install
cp .env.example .env             # Windows: copy .env.example .env
npm run dev
```
افتحي http://localhost:5173

## تفعيل الإجابات الحقيقية (Groq)
في `backend/.env`:
```
LLM_PROVIDER=groq
GROQ_API_KEY=مفتاحك
```
ثم أعيدي تشغيل الـ Backend.

## البحث الدلالي (ChromaDB) - اختياري
`pip install -r requirements-chroma.txt` ثم `RETRIEVER=chroma`.

## الاختبارات
```bash
cd backend && pytest
cd frontend && npx playwright install chromium && npm test
```
(أوقفي `npm run dev` قبل `npm test`)

## إضافة درس
ضعي ملف JSON في `backend/data/lessons/` بنفس شكل `water-cycle.json`، وافتحي `?lesson=<id>`.

## القراءة من PDF
1. ضعي الملف في `backend/data/lessons/` باسم إنجليزي بدون مسافات، مثل `lesson1.pdf`.
2. `pip install -r requirements.txt` ثم أعيدي تشغيل الـ Backend.
3. افتحي http://localhost:5173/?lesson=lesson1

كل صفحة تصبح قسما. الملفات المصورة (scan) لا تعمل لأنها بدون نص.

## ملاحظات
- محتوى درس دورة الماء تجريبي، استبدليه بمحتواكم ومصادره الحقيقية.
- الجلسات في الذاكرة (قاعدة البيانات TBD) وتُمسح عند إعادة تشغيل الخادم.
