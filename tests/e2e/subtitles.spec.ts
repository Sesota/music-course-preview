import { expect, test } from '@playwright/test';

test('video captions SRT is served for a narrated video', async ({ page, request, baseURL }) => {
  await page.goto('/lesson-appendix-tuning');

  const video = page.locator('video', {
    has: page.locator('source[src*="LessonAppendixTuningBeating.mp4"]'),
  });
  await expect(video).toBeVisible();

  const track = video.locator('track[kind="captions"]');
  const src = await track.getAttribute('src');
  expect(src, 'captions track should have a src').toBeTruthy();
  expect(src!).toMatch(/\.srt(\?|#|$)/);

  const url = new URL(src!, baseURL!);
  const resp = await request.get(url.toString());
  expect(resp.ok(), `SRT should be served: ${url}`).toBeTruthy();
  const text = await resp.text();
  expect(text).toContain('-->');
});

