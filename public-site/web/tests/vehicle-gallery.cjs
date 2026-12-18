const { createServer } = require('node:http');
const { readFile } = require('node:fs/promises');
const path = require('node:path');
const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const dist = path.resolve(__dirname, '../dist');
const server = createServer(async (req, res) => {
  try {
    const pathname = new URL(req.url, 'http://localhost').pathname;
    const file = path.resolve(dist, '.' + (pathname.startsWith('/assets/') ? pathname : '/index.html'));
    if (!file.startsWith(dist + path.sep)) throw Error('path');
    res.setHeader('Content-Type', file.endsWith('.js') ? 'text/javascript' : file.endsWith('.css') ? 'text/css' : 'text/html');
    res.end(await readFile(file));
  } catch { res.statusCode = 404; res.end(); }
});
async function main() {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const browser = await chromium.launch({ channel: 'msedge', headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 1000 }, hasTouch: true });
    const touch = await page.context().newCDPSession(page);
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    const image = color => 'data:image/svg+xml,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="900"><rect width="1200" height="900" fill="${color}"/></svg>`);
    const vehicle = { id: '42', make: 'Nissan', model: 'Qashqai', version: 'Exclusive', price: 83900000, year: 2019,
      mileage: 90000, fuel: 'Gasolina', transmission: 'Automático', images: [image('red'), image('blue')],
      isFeatured: true, isNewArrival: true, hasOptionalWarranty: true, description: 'Vehículo de prueba',
      specs: { color: 'Rojo', plateEnding: '6', engine: '2.0', soatValidUntil: 'Consultar', technoValidUntil: 'Consultar' } };
    await page.route('**/api/**', route => route.fulfill({ contentType: 'application/json', body: JSON.stringify(
      route.request().url().includes('/inventory') ? { items: [vehicle], next_cursor: null } : { values: {}, testimonials: [] }
    ) }));
    const root = `http://127.0.0.1:${server.address().port}`;
    const details = page.getByRole('button', { name: 'Ver detalles de Nissan Qashqai', exact: true });
    const gallery = page.getByRole('dialog', { name: 'Fotos de Nissan Qashqai' });
    for (const tab of ['inicio', 'inventario']) {
      await page.goto(root + '/#' + tab);
      await details.waitFor();
      const card = details.locator('xpath=../../..');
      await card.scrollIntoViewIfNeeded();
      await card.getByRole('button', { name: /Garantía opcional disponible/ }).click();
      assert.equal(await page.getByRole('button', { name: 'Ampliar foto del vehículo' }).count(), 0, 'warranty must not open details');
      await card.getByRole('button', { name: /Cerrar aviso|Entendido/ }).click();
      // Real pointer clicks on the photo, title and price must hit the stretched button.
      for (const target of [card.locator('img').first(), card.locator('h3'), card.getByText('$ 83.900.000', { exact: true })]) {
        await target.evaluate(node => node.scrollIntoView({ block: 'center', behavior: 'instant' }));
        const box = await target.boundingBox();
        await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2);
        await page.getByRole('button', { name: 'Ampliar foto del vehículo' }).waitFor();
        await page.getByRole('button', { name: 'Cerrar modal', exact: true }).click();
      }
      await details.focus();
      await page.keyboard.press('Enter');
      await page.getByRole('button', { name: 'Ampliar foto del vehículo' }).click();
      await gallery.waitFor();
      const stage = page.getByTestId('vehicle-photo-stage');
      const zoom = page.getByLabel('Nivel de zoom');
      await page.getByRole('button', { name: 'Aumentar zoom', exact: true }).click();
      assert.equal(await zoom.textContent(), '150%');
      await stage.hover();
      await page.mouse.wheel(0, -300);
      await page.waitForFunction(() => Number(document.querySelector('output[aria-label="Nivel de zoom"]').textContent.replace('%', '')) > 150);
      const desktopBox = await stage.boundingBox();
      const transformBefore = await stage.locator('img').evaluate(node => node.style.transform);
      await page.mouse.move(desktopBox.x + desktopBox.width / 2, desktopBox.y + desktopBox.height / 2);
      await page.mouse.down(); await page.mouse.move(desktopBox.x + desktopBox.width / 2 + 60, desktopBox.y + desktopBox.height / 2, { steps: 5 }); await page.mouse.up();
      assert.notEqual(await stage.locator('img').evaluate(node => node.style.transform), transformBefore, 'mouse pans zoomed photo');
      await page.getByRole('button', { name: 'Restablecer zoom', exact: true }).click();
      await stage.dblclick();
      assert.equal(await zoom.textContent(), '300%');
      await page.getByRole('button', { name: 'Foto siguiente', exact: true }).click();
      await gallery.getByText(/Foto 2 de 2/).waitFor();
      assert.equal(await zoom.textContent(), '100%', 'new photo resets zoom');
      await page.keyboard.press('ArrowRight');
      await gallery.getByText(/Foto 1 de 2/).waitFor();
      await page.keyboard.press('Escape');
      assert.equal(await gallery.count(), 0);
      assert.equal(await page.evaluate(() => document.body.style.overflow), '');
      await page.getByRole('button', { name: 'Ampliar foto 2', exact: true }).click();
      await gallery.getByText(/Foto 2 de 2/).waitFor();
      await page.setViewportSize({ width: 390, height: 844 });
      const img = gallery.locator('img');
      assert.equal(await img.evaluate(node => getComputedStyle(node).objectFit), 'contain');
      const bounds = await img.boundingBox();
      assert(bounds.width <= 390 && bounds.height <= 844 && bounds.height > 400, 'mobile photo fits fullscreen');
      const mobileBox = await stage.boundingBox();
      const cx = mobileBox.x + mobileBox.width / 2, cy = mobileBox.y + mobileBox.height / 2;
      const dispatch = (type, points) => touch.send('Input.dispatchTouchEvent', { type, touchPoints: points.map(([x, y], id) => ({ x, y, id })) });
      await dispatch('touchStart', [[cx + 80, cy]]);
      await dispatch('touchMove', [[cx - 80, cy]]);
      await dispatch('touchEnd', []);
      await gallery.getByText(/Foto 1 de 2/).waitFor();
      await dispatch('touchStart', [[cx - 25, cy], [cx + 25, cy]]);
      await dispatch('touchMove', [[cx - 75, cy], [cx + 75, cy]]);
      await dispatch('touchEnd', []);
      assert(Number((await zoom.textContent()).replace('%', '')) > 200, 'two-finger pinch enlarges photo');
      const pinchTransform = await img.evaluate(node => node.style.transform);
      await dispatch('touchStart', [[cx, cy]]);
      await dispatch('touchMove', [[cx + 70, cy + 20]]);
      await dispatch('touchEnd', []);
      assert.notEqual(await img.evaluate(node => node.style.transform), pinchTransform, 'finger pans zoomed photo');
      await gallery.getByText(/Foto 1 de 2/).waitFor();
      await page.getByRole('button', { name: 'Restablecer zoom', exact: true }).click();
      await page.touchscreen.tap(cx, cy); await page.touchscreen.tap(cx, cy);
      assert.equal(await zoom.textContent(), '300%', 'double tap zooms');
      for (let i = 0; i < 6; i++) await page.getByRole('button', { name: 'Aumentar zoom', exact: true }).click();
      assert.equal(await zoom.textContent(), '600%');
      assert(await page.getByRole('button', { name: 'Aumentar zoom', exact: true }).isDisabled());
      await page.getByRole('button', { name: 'Cerrar fotos ampliadas' }).click();
      await page.getByRole('button', { name: 'Cerrar modal', exact: true }).click();
      await page.setViewportSize({ width: 1440, height: 1000 });
    }
    assert.deepEqual(errors, []);
    console.log('Featured + inventory: clickable cards, fullscreen gallery, mobile swipe/pinch/pan/double-tap, desktop wheel/drag/double-click, 6x limit, zoom reset and Escape passed.');
  } finally { await browser.close(); }
}
main().catch(error => { console.error(error); process.exitCode = 1; }).finally(() => server.close());
