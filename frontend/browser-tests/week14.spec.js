import { expect, test } from '@playwright/test';
import { randomUUID } from 'node:crypto';
import { mkdir, readFile } from 'node:fs/promises';
import { join } from 'node:path';

const API = 'http://127.0.0.1:8001/api';

test('Week 14 validates PDF contents through the upload form', async ({ page, request }) => {
  const fixtures = process.env.WEEK14_FIXTURES;
  const mode = process.env.MATERIAL_VALIDATOR_V3_MODE;
  test.skip(!fixtures || process.env.MATERIAL_VALIDATOR_V3_ENABLED !== 'true',
    'Run with generated Week 14 fixtures and V3 enabled');
  const email = `week14-${randomUUID()}@example.com`;
  const password = 'Local-week14-fixture-14!';
  expect((await request.post(`${API}/auth/register`, {
    data: { full_name: 'Week 14 Browser Fixture', email, password },
  })).status()).toBe(201);
  const catalog = (await (await request.get(`${API}/courses`)).json()).items;
  await page.addInitScript(() => localStorage.setItem('sme-language', 'en'));
  await page.goto('/#login');
  await page.locator('input[name=email]').fill(email);
  await page.locator('input[name=password]').fill(password);
  await page.locator('form button[type=submit], form button.primary').click();
  await expect(page.getByRole('button', { name: 'Log out' })).toBeVisible();
  await page.getByRole('button', { name: 'Upload', exact: true }).click();

  for (const [label, title, course, file, expected] of [
    ['matching', 'SQL joins', 'DB101', 'SQL joins.pdf', 201],
    ['wrong-course', 'SQL joins', 'PROG101', 'SQL joins.pdf', mode === 'enforce' ? 422 : 201],
    ['empty-text', 'SQL joins', 'DB101', 'Blank.pdf', 201],
    ['week12', 'pppAAASSSS', 'DB101', 'SQL joins.pdf', 422],
  ]) {
    await test.step(label, async () => {
      await page.locator('input[name=title]').fill(title);
      await page.locator('select[name=category_id]').selectOption({ label: 'Lecture Notes' });
      await page.locator('select[name=course_id]').selectOption(String(
        catalog.find(item => item.course_code === course).course_id,
      ));
      await page.locator('input[type=file]').setInputFiles({
        name: 'document_123.pdf',
        mimeType: 'application/pdf',
        buffer: await readFile(join(fixtures, file)),
      });
      const response = page.waitForResponse(res =>
        res.request().method() === 'POST' && res.url() === `${API}/materials`);
      await page.locator('form').getByRole('button', { name: 'Upload', exact: true }).click();
      expect((await response).status()).toBe(expected);
      await expect(page.locator(expected === 201 ? 'form [role=status]' : 'form [role=alert]')).toBeVisible();
      const evidence = process.env.WEEK14_BROWSER_EVIDENCE;
      if (evidence) {
        await mkdir(evidence, { recursive: true });
        await page.screenshot({ path: join(evidence, `${mode}-${label}.png`) });
      }
    });
  }
});
