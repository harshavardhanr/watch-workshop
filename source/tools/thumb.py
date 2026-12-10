import asyncio, sys
from playwright.async_api import async_playwright
async def main(pairs):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1200,'height':900})
        pg.on('pageerror', lambda e: print('err:', e))
        for glb, out in pairs:
            await pg.goto('http://localhost:8765/watch/tools/thumb.html#'+glb)
            await pg.reload()
            await pg.wait_for_function('window.__done===true', timeout=60000)
            await pg.wait_for_timeout(300)
            await pg.screenshot(path=out, omit_background=True)
        await b.close()
a=sys.argv[1:]; asyncio.run(main(list(zip(a[::2],a[1::2]))))
