const { createServer } = require('node:http');
const { readFile } = require('node:fs/promises');
const path = require('node:path');
const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const dist = path.resolve(__dirname, '../dist');
const server = createServer(async (req,res) => {
    try {
        let pathname = new URL(req.url,'http://localhost').pathname.replace(/^\/crm\//,'/');
        if (!pathname.startsWith('/assets/')) pathname='/index.html';
        const file = path.resolve(dist,'.'+pathname);
        if (!file.startsWith(dist+path.sep)) throw Error('path');
        res.setHeader('Content-Type',pathname.endsWith('.js')?'text/javascript':pathname.endsWith('.css')?'text/css':'text/html');
        res.end(await readFile(file));
    } catch { res.statusCode=404;res.end(); }
});
async function main() {
    await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
    const browser=await chromium.launch({channel:'msedge',headless:true});
    try {
        const page=await browser.newPage({viewport:{width:1440,height:1000}});
        const errors=[],updates=[];
        page.on('pageerror',error=>errors.push(error.message));
        await page.addInitScript(()=>localStorage.setItem('token','fixture'));
        const role={id:1,name:'admin',base_role_name:'admin'};
        const user={id:1,company_id:1,full_name:'Admin Prueba',email:'admin@test.local',role,is_active:true};
        const lead={id:42,company_id:1,name:'Cliente antiguo',phone:'3001234567',email:'',source:'web',status:'new',
            created_at:new Date(Date.now()-86400000).toISOString(),assigned_to_id:1,assigned_to:user,
            supervisor_ids:[],supervisors:[],history:[],notes:[],files:[],purchase_options:[]};
        await page.route('**/api/**',route=>{
            const url=new URL(route.request().url()),endpoint=url.pathname.replace('/crm/api','/api');
            let data={items:[]};
            if(endpoint==='/api/users/me') data=user;
            else if(endpoint==='/api/users/') data={items:[user]};
            else if(endpoint==='/api/leads/board') data={columns:[{status:'new',total:1,items:[lead]}]};
            else if(endpoint==='/api/leads/42') {
                if(route.request().method()==='PUT') {
                    const payload=route.request().postDataJSON();updates.push(payload);
                    if(payload.created_at) lead.created_at=new Date(payload.created_at).toISOString();
                }
                data=lead;
            } else if(endpoint==='/api/leads/check-duplicate') data={exists:false};
            else if(endpoint.includes('company-context')) data={id:1,name:'Empresa Prueba'};
            else if(endpoint.includes('appointments')) data={items:[]};
            else if(endpoint.endsWith('/messages')) data=[];
            return route.fulfill({contentType:'application/json',body:JSON.stringify(data)});
        });
        const base=`http://127.0.0.1:${server.address().port}`;
        await page.goto(base+'/crm/admin/leads',{waitUntil:'domcontentloaded'});
        const card=page.locator('#lead-card-42');await card.waitFor();
        assert(await card.evaluate(node=>node.classList.contains('bg-red-100')),'recent lead age color');
        await card.getByRole('button',{name:/Seguimiento/}).click();
        const date=page.getByLabel('Fecha de ingreso del lead',{exact:true});await date.waitFor();
        await date.fill('2020-06-15T09:30');
        await page.getByRole('button',{name:'Guardar datos',exact:true}).click();
        await page.waitForFunction(()=>document.querySelector('#lead-card-42')?.classList.contains('bg-white'));
        assert.equal(updates.at(-1).created_at,'2020-06-15T09:30:00-05:00');
        assert.equal(lead.created_at,'2020-06-15T14:30:00.000Z');
        await page.waitForFunction(()=>!document.querySelector('.swal2-container'));
        await page.getByRole('button',{name:'Guardar datos',exact:true}).click();
        await page.waitForFunction(()=>document.querySelector('.swal2-container'));
        assert(!('created_at' in updates.at(-1)),'unchanged date must not rewrite original seconds');
        assert.deepEqual(errors,[]);
        console.log('Lead date: Bogotá input, UTC payload, immediate age color refresh and unchanged-date preservation passed.');
    } finally { await browser.close(); }
}
main().catch(error=>{console.error(error);process.exitCode=1;}).finally(()=>server.close());
