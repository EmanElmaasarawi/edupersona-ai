import { readFileSync } from 'node:fs';
import { expect, test } from '@playwright/test';

const lesson = JSON.parse(
  readFileSync(new URL('../../backend/data/lessons/water-cycle.json', import.meta.url), 'utf8'),
);

// نحاكي الـ Backend على مستوى الشبكة حسب عقود الـ API
async function mockApi(page, { chatStatus = 200, expireOnce = false } = {}) {
  const calls = { sessions: 0, chat: [] };
  let expired = expireOnce;
  await page.route('http://localhost:8000/**', async (route) => {
    const req = route.request();
    const path = new URL(req.url()).pathname;
    const reply = (body, status = 200) =>
      route.fulfill({ status, json: body, headers: { 'Access-Control-Allow-Origin': '*' } });
    if (req.method() === 'OPTIONS') {
      return route.fulfill({
        status: 204,
        headers: {
          'Access-Control-Allow-Origin': '*',
          'Access-Control-Allow-Methods': '*',
          'Access-Control-Allow-Headers': '*',
        },
      });
    }
    if (path === '/api/lessons') {
      return reply([lesson, { ...lesson, id: 'second', title: 'درس ثان' }]);
    }
    if (path.startsWith('/api/lessons/')) {
      return reply(path.endsWith('/second') ? { ...lesson, id: 'second', title: 'درس ثان' } : lesson);
    }
    if (path === '/api/sessions') {
      calls.sessions += 1;
      return reply({ session_id: `s${calls.sessions}`, lesson_id: lesson.id, current_section_id: 'intro' }, 201);
    }
    if (path.startsWith('/api/sessions/')) {
      return reply({ session_id: path.split('/').pop(), lesson_id: lesson.id, current_section_id: 'intro' });
    }
    calls.chat.push(req.postDataJSON());
    if (expired) {
      expired = false;
      return reply({ error: { code: 'session_not_found', message: 'انتهت' } }, 404);
    }
    if (chatStatus !== 200) {
      return reply({ error: { code: 'llm_unavailable', message: 'الخدمة غير متاحة' } }, chatStatus);
    }
    return reply({
      session_id: 's1',
      answer: 'التبخر هو تحول الماء إلى بخار [1]',
      grounded: true,
      citations: [{ id: 1, source: 'مصدر الاختبار', page: 2, section: 'التبخر', snippet: 'مقتطف' }],
    });
  });
  return calls;
}

const ask = async (page) => {
  await page.getByLabel('سؤالك').fill('ما هو التبخر؟');
  await page.getByRole('button', { name: 'إرسال' }).click();
};

test('التنقل بين الأقسام', async ({ page }) => {
  await mockApi(page);
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'مقدمة' })).toBeVisible();
  await expect(page.getByRole('button', { name: 'السابق' })).toBeDisabled();
  await page.getByRole('button', { name: 'التالي' }).click();
  await expect(page.getByRole('heading', { name: 'التبخر والنتح' })).toBeVisible();
  await page.getByRole('button', { name: 'السابق' }).click();
  await expect(page.getByRole('heading', { name: 'مقدمة' })).toBeVisible();
});

test('الشات والاستشهادات وحفظ الجلسة', async ({ page }) => {
  const calls = await mockApi(page);
  await page.goto('/');
  await page.getByRole('button', { name: 'التالي' }).click();
  await ask(page);
  await expect(page.getByText('التبخر هو تحول الماء إلى بخار [1]')).toBeVisible();
  await expect(page.getByText('مصدر الاختبار: التبخر، صفحة 2')).toBeVisible();
  expect(calls.chat[0]).toMatchObject({ session_id: 's1', section_id: 'evaporation' });
  await page.reload();
  await ask(page);
  await expect(page.getByText('التبخر هو تحول الماء إلى بخار [1]')).toHaveCount(2);
  expect(calls.sessions).toBe(1);
});

test('تجديد الجلسة المنتهية', async ({ page }) => {
  const calls = await mockApi(page, { expireOnce: true });
  await page.goto('/');
  await ask(page);
  await expect(page.getByText('التبخر هو تحول الماء إلى بخار [1]')).toBeVisible();
  expect(calls.chat.map((c) => c.session_id)).toEqual(['s1', 's2']);
});

test('رسالة خطأ عند فشل الخدمة', async ({ page }) => {
  await mockApi(page, { chatStatus: 503 });
  await page.goto('/');
  await ask(page);
  await expect(page.getByRole('alert')).toContainText('الخدمة غير متاحة');
  await expect(page.getByRole('button', { name: 'إعادة المحاولة' })).toBeVisible();
});

test('لا يوجد تمرير أفقي على الموبايل', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 740 });
  await mockApi(page);
  await page.goto('/');
  await ask(page);
  await expect(page.getByText('مصدر الاختبار', { exact: false })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(375);
});

test('التنقل من القائمة بين الدروس والموضوعات', async ({ page }) => {
  await mockApi(page);
  await page.goto('/');
  const menu = page.getByRole('navigation', { name: 'الدروس والموضوعات' });
  await menu.getByRole('button', { name: /الهطول/ }).click();
  await expect(page.getByRole('heading', { name: 'الهطول' })).toBeVisible();
  await menu.getByRole('button', { name: 'درس ثان' }).click();
  await expect(page.getByRole('heading', { name: 'درس ثان' })).toBeVisible();
  await expect(page).toHaveURL(/lesson=second/);
  await page.goBack();
  await expect(page.getByRole('heading', { name: lesson.title })).toBeVisible();
});
