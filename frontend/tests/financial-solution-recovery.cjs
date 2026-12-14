const { createServer } = require('node:http');
const { readFile } = require('node:fs/promises');
const path = require('node:path');
const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const dist = path.resolve(__dirname, '../dist');
const server = createServer(async (req, res) => {
    try {
        let pathname = new URL(req.url, 'http://localhost').pathname.replace(/^\/crm\//, '/');
        if (!pathname.startsWith('/assets/')) pathname = '/index.html';
        const file = path.resolve(dist, '.' + pathname);
        if (!file.startsWith(dist + path.sep)) throw Error('path');
        res.setHeader('Content-Type', pathname.endsWith('.js') ? 'text/javascript' : pathname.endsWith('.css') ? 'text/css' : 'text/html');
        res.end(await readFile(file));
    } catch { res.statusCode = 404; res.end(); }
});
async function main() {
    await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
    const browser = await chromium.launch({ channel: 'msedge', headless: true });
    try {
        const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
        const errors = [], updates = [];
        let recovered = false;
        page.on('pageerror', error => errors.push(error.message));
        await page.addInitScript(() => localStorage.setItem('token', 'fixture'));
        const user = { id: 1, company_id: 1, full_name: 'Admin Prueba', email: 'admin@test.local', role: { id: 1, name: 'admin', base_role_name: 'admin' }, is_active: true };
        const advisor = { ...user, id: 3, full_name: 'Asesor activo', role: { id: 3, name: 'asesor', base_role_name: 'asesor' } };
        const owner = { ...user, id: 2, full_name: 'Reactivación', role: { id: 2, name: 'reactivacion', base_role_name: 'reactivacion' } };
        const lead = { id: 42, company_id: 1, name: 'Cliente recuperable', phone: '3001234567', email: '', source: 'web', status: 'autofinancing',
            created_at: '2020-06-15T14:30:00Z', assigned_to_id: 2, assigned_to: owner,
            supervisor_ids: [], supervisors: [], history: [], notes: [], files: [], purchase_options: [] };
        await page.route('**/api/**', async route => {
            const endpoint = new URL(route.request().url()).pathname.replace('/crm/api', '/api');
            let data = { items: [] }, status = 200;
            if (endpoint === '/api/users/me') data = user;
            else if (endpoint === '/api/users/') data = { items: [user, owner, advisor, { ...advisor, id: 4, full_name: 'Inactivo', is_active: false }, { ...advisor, id: 5, full_name: 'Otra empresa', company_id: 2 }] };
            else if (endpoint === '/api/leads/board') data = { columns: [{ status: 'autofinancing', total: recovered ? 0 : 1, items: recovered ? [] : [lead] }] };
            else if (endpoint === '/api/leads/42') data = lead;
            else if (endpoint === '/api/leads/42/recover-to-commercial') {
                updates.push(route.request().postDataJSON());
                if (updates.length === 1) { status = 400; data = { detail: 'Selecciona un asesor activo' }; }
                else { recovered = true; data = { id: 42, status: 'new', assigned_to_id: 3, assigned_to_name: advisor.full_name }; }
            } else if (endpoint.includes('company-context')) data = { id: 1, name: 'Empresa Prueba' };
            else if (endpoint.endsWith('/messages')) data = [];
            await route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(data) });
        });
        await page.goto(`http://127.0.0.1:${server.address().port}/crm/aliado/dashboard`, { waitUntil: 'domcontentloaded' });
        const card = page.locator('#lead-card-42'); await card.waitFor();
        await card.getByRole('button', { name: /Seguimiento/ }).click();
        const recover = page.getByRole('button', { name: 'Recuperar al tablero de leads', exact: true });
        await recover.click();
        const select = page.locator('.swal2-select');
        await select.waitFor();
        assert.deepEqual(await select.locator('option').evaluateAll(nodes => nodes.map(node => node.value)), ['3', 'auto']);
        await page.getByRole('button', { name: 'Cancelar', exact: true }).click();
        assert.equal(updates.length, 0);
        await recover.click();
        await page.getByRole('button', { name: 'Recuperar lead', exact: true }).click();
        await page.getByText('Selecciona un asesor activo', { exact: true }).waitFor();
        assert.deepEqual(updates[0], { assigned_to_id: null });
        await select.selectOption('3');
        await page.getByRole('button', { name: 'Recuperar lead', exact: true }).click();
        await page.getByText('Lead recuperado', { exact: true }).waitFor();
        assert.deepEqual(updates[1], { assigned_to_id: 3 });
        assert.equal(await card.count(), 0);
        assert.deepEqual(errors, []);
        console.log('Financial recovery: advisor filtering, cancellation, automatic assignment, server validation and successful board removal passed.');
    } finally { await browser.close(); }
}
main().catch(error => { console.error(error); process.exitCode = 1; }).finally(() => server.close());
