import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Ажил 3: self-healing — эвдэрсэн #loginBtn-ийн оронд AI (Claude Sonnet 5.5)-ийн
// demo-v2.html-ийн DOM-оос санал болгосон локатор (prompts/ajil3.md, хувилбар №1, ~90%).
// Үргэлж v2 дээр ажиллана: «эдгэрсэн» тест нь эвдэрсэн хуудсанд зориулагдсан.
test('self-healing (AI санал) — demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  const btn = page.getByRole('button', { name: 'Нэвтрэх' });
  await expect(btn).toHaveCount(1);          // AI-ийн «давхцахгүй» гэсэн таамгийг шалгана
  await btn.click();
});

// Ажил 3: семантик локатор — DEMO-оор v1, v2 хоёуланд ажиллана
test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  const btn = page.getByRole('button', { name: 'Нэвтрэх' });
  await expect(btn).toBeVisible();
  await btn.click();
});
