import { expect, test, type Page } from '@playwright/test';

/** Test-only story: the words are engine fixtures, not narrative, so the real script is never touched. */
const fixture = {
  title: 'Prova', language: 'ca', source: 'fixture.pdf', view: { width: 256, height: 144 },
  scenes: [
    { id: 'portada', title: 'Portada', kind: 'cover', sourcePage: null, status: 'ready', visualAssets: [], narrativeFragments: [], animationCues: [], audioCues: [], transitionIn: { type: 'cut' }, transitionOut: { type: 'cut' } },
    {
      id: 'a', title: 'A', sourcePage: 1, status: 'ready', shots: ['u', 'dos'], visualAssets: [],
      narrativeFragments: [
        { text: 'Fragment de prova u, amb coma. I punt: l·l, ç, à, è, ò, ú, ü i «cometes».' },
        { text: 'Fragment de prova dos.', shot: 'dos', transition: { type: 'cut' } },
      ],
      animationCues: [], audioCues: [], transitionIn: { type: 'cut' }, transitionOut: { type: 'cut' },
    },
    { id: 'b', title: 'B', sourcePage: 2, status: 'pending-pdf', visualAssets: [], narrativeFragments: [], animationCues: [], audioCues: [], transitionIn: { type: 'cut' }, transitionOut: { type: 'cut' } },
  ],
};

const position = (page: Page) => page.evaluate(() => `${document.body.dataset.scene}:${document.body.dataset.fragment}`);

async function open(page: Page, story: unknown = fixture) {
  await page.route('**/data/story.ca.json', route => route.fulfill({ json: story }));
  await page.goto('/');
  await page.getByRole('button', { name: 'Començar' }).click();
  await expect(page.locator('body')).toHaveAttribute('data-state', 'playing');
}

test('the real story file loads and validates', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.goto('/');
  await expect(page.getByRole('button', { name: 'Començar' })).toBeVisible();
  await expect(page.locator('#error')).toBeHidden();
  expect(errors).toEqual([]);
});

test('typing keeps the layout fixed and a press completes the fragment', async ({ page }) => {
  await open(page);
  const text = page.locator('#text');
  const box = await text.boundingBox();
  await expect(page.locator('#textbox')).toHaveAttribute('data-ready', 'false');
  const total = await text.locator('.ch').count();
  expect(total).toBeGreaterThan(40);
  expect(await text.locator('.ch.on').count()).toBeLessThan(total);
  expect(await text.boundingBox()).toEqual(box);

  await page.keyboard.press('Space');
  await expect(page.locator('#textbox')).toHaveAttribute('data-ready', 'true');
  expect(await text.locator('.ch.on').count()).toBe(total);
  expect(await position(page)).toBe('a:0');
  await expect(page.locator('#hint')).toBeHidden();
});

test('one press is one step; held keys never skip ahead', async ({ page }) => {
  await open(page);
  await page.keyboard.press('Space');
  await page.keyboard.press('Space');
  expect(await position(page)).toBe('a:1');
  await page.evaluate(() => {
    for (let i = 0; i < 5; i++) document.body.dispatchEvent(new KeyboardEvent('keydown', { code: 'Space', bubbles: true, repeat: true }));
  });
  expect(await position(page)).toBe('a:1');
});

test('nothing advances on its own', async ({ page }) => {
  await open(page);
  await page.waitForTimeout(4000);
  expect(await position(page)).toBe('a:0');
  await expect(page.locator('#more')).toBeVisible();
});

test('back, pending text marker, end and return to cover', async ({ page }) => {
  await open(page);
  await page.mouse.click(500, 300);
  await page.mouse.click(500, 300);
  expect(await position(page)).toBe('a:1');
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('ArrowDown');
  expect(await position(page)).toBe('b:0');
  await expect(page.locator('#textbox')).toHaveClass(/pending/);
  await expect(page.locator('#text')).toContainText('Text pendent');
  await page.keyboard.press('ArrowLeft');
  expect(await position(page)).toBe('a:1');
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('ArrowDown');
  await expect(page.locator('body')).toHaveAttribute('data-state', 'end');
  await page.keyboard.press('Space');
  await expect(page.locator('body')).toHaveAttribute('data-state', 'cover');
});

test('pause menu: settings persist, restart asks first', async ({ page }) => {
  await open(page);
  await page.keyboard.press('Escape');
  const dialog = page.locator('#pause');
  await expect(dialog).toBeVisible();
  await page.keyboard.press('ArrowDown');
  expect(await position(page)).toBe('a:0');
  await page.getByLabel('Escriptura progressiva').uncheck();
  await page.getByRole('button', { name: 'Reiniciar' }).click();
  await expect(page.getByRole('button', { name: 'Sí, reiniciar' })).toBeVisible();
  await page.getByRole('button', { name: 'Cancel·lar' }).click();
  await page.getByRole('button', { name: 'Continuar' }).click();
  await expect(dialog).toBeHidden();
  const saved = await page.evaluate(() => JSON.parse(localStorage.getItem('barcelo:settings') ?? '{}'));
  expect(saved.typewriter).toBe(false);

  await page.keyboard.press('Space');
  await page.keyboard.press('Space');
  expect(await position(page)).toBe('a:1');
  await expect(page.locator('#textbox')).toHaveAttribute('data-ready', 'true');
});

test('the picture is pixel-exact at a whole-number scale', async ({ page }) => {
  await page.goto('/');
  const info = await page.evaluate(() => {
    const canvas = document.querySelector('canvas')!;
    const rect = canvas.getBoundingClientRect();
    return { w: canvas.width, h: canvas.height, cssW: rect.width, cssH: rect.height, rendering: getComputedStyle(canvas).imageRendering };
  });
  expect([info.w, info.h]).toEqual([256, 144]);
  expect(info.cssW % 256).toBe(0);
  expect(info.cssW / 256).toBe(info.cssH / 144);
  expect(info.rendering).toBe('pixelated');
});
