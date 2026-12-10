import { test } from 'node:test';
import assert from 'node:assert/strict';
import { categoryLabel, createTranslator, errorKey, formatDate, messages, pickLanguage } from '../src/locales/messages.js';
import { formatUploadedAt } from '../src/features/materials/format.js';
import { formatDay } from '../src/features/gamification/format.js';

const { en, ru } = messages;
const sample = { from: 1, to: 2, total: 3, id: 4, date: 'x', service: 'x', status: 'x', details: 'x', title: 'x', count: 1 };

test('English and Russian define the same keys', () => {
  assert.deepEqual(Object.keys(ru).sort(), Object.keys(en).sort());
});

test('dynamic text stays dynamic in both languages', () => {
  assert.deepEqual(Object.keys(en).filter(key => typeof en[key] !== typeof ru[key]), []);
});

test('Russian text is really translated', () => {
  const untranslated = Object.keys(ru).filter(key => key !== 'locale')
    .filter(key => !/[А-Яа-я]/.test(typeof ru[key] === 'function' ? ru[key](sample) : ru[key]));
  assert.deepEqual(untranslated, []);
});

test('a translator fills values into dynamic text', () => {
  assert.equal(createTranslator('ru')('materials.summary', { from: 21, to: 40, total: 45 }), 'Показано 21–40 из 45');
  assert.equal(createTranslator('en')('materials.summary', { from: 1, to: 1, total: 1 }), 'Showing 1–1 of 1 material');
});

test('an unsupported language falls back to English and an unknown key shows itself', () => {
  assert.equal(createTranslator('de')('home'), 'Home');
  assert.equal(createTranslator('en')('missing.key'), 'missing.key');
});

test('pickLanguage accepts only supported languages', () => {
  assert.equal(pickLanguage('ru'), 'ru');
  assert.equal(pickLanguage(null), 'en');
  assert.equal(pickLanguage('__proto__'), 'en');
});

test('errorKey separates a blocked account from a wrong password', () => {
  assert.equal(errorKey({ status: 403 }, 'login'), 'accountDisabled');
  assert.equal(errorKey({ status: 401 }, 'login'), 'invalidLogin');
  assert.equal(errorKey({ status: 403 }), 'denied');
});

test('errorKey explains conflicts by context', () => {
  assert.equal(errorKey({ status: 409 }), 'duplicate');
  assert.equal(errorKey({ status: 409 }, 'taxonomy'), 'duplicateItem');
  assert.equal(errorKey({ status: 409 }, 'user'), 'selfChange');
  assert.equal(errorKey({ status: 409 }, 'taxonomyDelete'), 'inUse');
});

// Week 11: Kazakh
test('Kazakh defines exactly the same keys as English, with the same kind of value', () => {
  const { en, kk } = messages;
  assert.deepEqual(Object.keys(kk).sort(), Object.keys(en).sort());
  assert.deepEqual(Object.keys(en).filter(key => typeof en[key] !== typeof kk[key]), []);
});

test('Kazakh text is really translated and dynamic text is filled in', () => {
  const { kk } = messages;
  const untranslated = Object.keys(kk).filter(key => key !== 'locale')
    .filter(key => !/[А-Яа-яӘәҒғҚқҢңӨөҰұҮүҺһІі]/.test(typeof kk[key] === 'function' ? kk[key](sample) : kk[key]));
  assert.deepEqual(untranslated, []);
  assert.equal(createTranslator('kk')('materials.summary', { from: 1, to: 2, total: 3 }), '3 материал ішінен 1–2 көрсетілді');
  assert.equal(pickLanguage('kk'), 'kk');
});

test('a rate-limit response and two-factor codes have their own messages', () => {
  assert.equal(errorKey({ status: 429 }), 'rateLimited');
  assert.equal(errorKey({ status: 401, message: 'otp_required' }, 'login'), 'otpRequired');
  assert.equal(errorKey({ status: 401, message: 'otp_invalid' }, 'login'), 'otpInvalid');
});

// Week 14: Kazakh dates, translated built-in categories and a footer without a week number
test('Kazakh dates do not depend on the browser having Kazakh month names', () => {
  // Node ships full Kazakh data, so its month names are the reference for our own table.
  for (let month = 0; month < 12; month += 1) {
    const day = new Date(Date.UTC(2026, month, 15));
    const reference = new Intl.DateTimeFormat('kk', { month: 'short', timeZone: 'UTC' }).format(day);
    assert.equal(formatDate(day, 'kk-KZ', 'UTC'), `2026 ж. 15 ${reference}`);
  }
  const kk = createTranslator('kk');
  assert.equal(formatDay('2026-12-03', kk), '2026 ж. 3 жел.');
  assert.equal(formatUploadedAt('2026-11-20T12:00:00Z', kk), '2026 ж. 20 қар.');
  assert.equal(formatDay('2026-12-03', createTranslator('en')), '3 Dec 2026');
});

test('built-in categories are translated and new ones are shown as typed', () => {
  assert.equal(categoryLabel('Lecture Notes', createTranslator('kk')), 'Дәріс конспектілері');
  assert.equal(categoryLabel('Assignments', createTranslator('ru')), 'Задания');
  assert.equal(categoryLabel('Presentations', createTranslator('en')), 'Presentations');
  assert.equal(categoryLabel('Lab Reports', createTranslator('kk')), 'Lab Reports');
});

test('the footer does not name a week, so it cannot go out of date', () => {
  for (const language of ['en', 'ru', 'kk']) assert.doesNotMatch(createTranslator(language)('footer'), /\d/);
});
