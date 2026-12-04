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
Swagger: http://localhost:8007/docs

## تشغيل الـ Frontend (في Terminal تاني)
```bash
cd frontend
npm install
cp .env.example .env             # Windows: copy .env.example .env
npm run dev
```
افتحي http://localhost:5173

## تفعيل (Groq)
في `backend/.env`:
```
LLM_PROVIDER=groq
GROQ_API_KEY=مفتاحك
```

- محتوى درس دورة الماء تجريبي، استبدليه بمحتواكم ومصادره الحقيقية.
- الجلسات في الذاكرة (قاعدة البيانات TBD) وتُمسح عند إعادة تشغيل الخادم.
