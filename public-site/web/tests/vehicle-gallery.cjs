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
    const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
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
      await page.getByRole('button', { name: 'Foto siguiente', exact: true }).click();
      await gallery.getByText(/Foto 2 de 2/).waitFor();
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
      await page.getByRole('button', { name: 'Cerrar fotos ampliadas' }).click();
      await page.getByRole('button', { name: 'Cerrar modal', exact: true }).click();
      await page.setViewportSize({ width: 1440, height: 1000 });
    }
    assert.deepEqual(errors, []);
    console.log('Featured + inventory: full-card clicks, warranty independence, keyboard access, full-size photos, thumbnails, navigation, Escape and mobile layout passed.');
  } finally { await browser.close(); }
}
main().catch(error => { console.error(error); process.exitCode = 1; }).finally(() => server.close());
