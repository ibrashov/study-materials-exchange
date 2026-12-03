import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createTranslator } from '../src/locales/messages.js';
import {
  activityWeeks, eventText, formatDay, formatPoints, heatLevel, profileLink, shareMessage, shareProfile,
} from '../src/features/gamification/format.js';

const en = createTranslator('en');
const ru = createTranslator('ru');

test('material events are translated around the title', () => {
  const event = { action: 'upload_material', material_title: 'Graphs', description: 'Uploaded "Graphs"' };
  assert.equal(eventText(event, en), 'Uploaded “Graphs”');
  assert.equal(eventText(event, ru), 'Загружен материал «Graphs»');
});

test('a deleted material keeps its title from the stored description', () => {
  const event = { action: 'upload_revoked', material_title: null, description: 'Removed "Old draft"' };
  assert.equal(eventText(event, en), 'Removed “Old draft”, upload XP returned');
});

test('a private download never shows what was studied', () => {
  const event = { action: 'download_material', material_title: null, description: 'Studied a material' };
  assert.equal(eventText(event, ru), 'Изучен учебный материал');
});

test('other events are translated and unknown ones fall back to the description', () => {
  assert.equal(eventText({ action: 'enable_2fa', description: 'x' }, ru), 'Включена двухфакторная аутентификация');
  assert.equal(eventText({ action: 'future_action', description: 'Did something' }, en), 'Did something');
});

test('points show their sign', () => {
  assert.equal(formatPoints(50), '+50');
  assert.equal(formatPoints(-50), '−50');
});

test('the heatmap covers whole weeks ending today', () => {
  const weeks = activityWeeks([{ date: '2026-11-20', xp: 55 }], '2026-11-20', 84);
  assert.equal(weeks[0][0].date, '2026-08-24'); // a Monday
  assert.ok(weeks.slice(0, -1).every(week => week.length === 7));
  const last = weeks.at(-1);
  assert.deepEqual(last.at(-1), { date: '2026-11-20', xp: 55 });
  assert.equal(last.length, 5); // Monday 16 Nov to Friday 20 Nov
  assert.deepEqual([0, 5, 20, 45, 90].map(heatLevel), [0, 1, 2, 3, 4]);
});

test('a study day is printed as the same calendar date in every language', () => {
  assert.equal(formatDay('2026-11-20', en), '20 Nov 2026');
  assert.match(formatDay('2026-11-20', ru), /^20 нояб/);
});

// Week 13: sharing a public profile
const profile = { level: 2, level_code: 'contributor', xp_points: 110, badges: [{ earned: true }, { earned: false }] };
const screen = coarse => ({ matchMedia: () => ({ matches: coarse }) });
const device = ({ share, copy } = {}) => {
  const calls = [];
  return {
    calls,
    share: share && (async data => { calls.push(['share', data]); return share(data); }),
    clipboard: { writeText: async text => { calls.push(['copy', text]); if (copy) copy(text); } },
  };
};
const data = { title: 'My study profile', text: 'progress', url: 'https://site.example/#profile/7' };

test('a profile link opens the public profile page', () => {
  assert.equal(profileLink(7, { origin: 'https://site.example', pathname: '/' }), 'https://site.example/#profile/7');
});

test('the share text names the level, rank, XP and earned badges in each language', () => {
  assert.equal(shareMessage(profile, en), 'My progress on Study Materials Exchange: Level 2 (Contributor), 110 XP, badges: 1.');
  assert.match(shareMessage(profile, ru), /^Мой прогресс в Study Materials Exchange: Уровень 2 \(.+\), 110 .+, достижений: 1\.$/);
  assert.match(shareMessage(profile, createTranslator('kk')), /2-деңгей .*110 ұпай.*жетістіктер: 1\.$/);
});

test('a phone opens the share sheet with the profile link', async () => {
  const phone = device({ share: () => undefined });
  assert.equal(await shareProfile(data, phone, screen(true)), 'shared');
  assert.deepEqual(phone.calls, [['share', data]]);
});

test('a computer copies the link even when the browser can share', async () => {
  const computer = device({ share: () => undefined });
  assert.equal(await shareProfile(data, computer, screen(false)), 'copied');
  assert.deepEqual(computer.calls, [['copy', data.url]]);
});

test('closing the share sheet is not an error, and a blocked clipboard is reported', async () => {
  const closed = device({ share: () => { throw Object.assign(new Error('closed'), { name: 'AbortError' }); } });
  assert.equal(await shareProfile(data, closed, screen(true)), 'cancelled');
  const blocked = device({ copy: () => { throw new Error('denied'); } });
  assert.equal(await shareProfile(data, blocked, screen(false)), 'failed');
});
