import asyncio, sys
from playwright.async_api import async_playwright
import os
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','index.html'))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':390,'height':844})
        errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e)))
        pg.on('console',lambda m: errs.append('console:'+m.text) if m.type=='error' else None)
        await pg.goto(URL); await pg.wait_for_timeout(300)
        await pg.screenshot(path='/tmp/shot_intro.png')
        # skip intro
        await pg.evaluate("localStorage.setItem('samji-middle-v1', JSON.stringify({intro:true,gate:true}))")
        await pg.reload(); await pg.wait_for_timeout(200)
        for h in ['l1','l4','l6','l9','l10','l11','l12','plan','cam3','cards','q-꿈-1','map','record','about','first','path']:
            await pg.goto(URL+'#'+h); await pg.reload(); await pg.wait_for_timeout(150)
            await pg.screenshot(path=f'/tmp/shot0_{h}.png')
            # walk through steps by clicking next until close (max 25)
            for k in range(25):
                nx=await pg.query_selector('#nx')
                if not nx: break
                # if place step, press 정답 보기 first
                ab=await pg.query_selector('#ab')
                if ab: await ab.click(); await pg.wait_for_timeout(50)
                await pg.click('#nx'); await pg.wait_for_timeout(60)
                if await pg.query_selector('#askw'):
                    if await pg.is_visible('#askw'): await pg.click('#nx')
            await pg.screenshot(path=f'/tmp/shot_{h}.png',full_page=False)
            txt=await pg.inner_text('#app')
            print(h,'|',txt[:90].replace('\n',' / '))
        # record flow
        await pg.goto(URL+'#record'); await pg.wait_for_timeout(100)
        await pg.fill('#memo','동아리에서 자습실 자리를 조사했습니다. 열흘 동안 저녁 7시에 두 사람이 세었더니 가방만 놓인 자리가 10석을 넘은 날 6명에서 9명이 돌아갔습니다. 저는 성실하게 참여했습니다.')
        await pg.click('#split'); await pg.wait_for_timeout(100)
        await pg.screenshot(path='/tmp/shot_record2.png',full_page=True)
        print('record:', (await pg.inner_text('#app'))[300:900].replace('\n',' / '))
        await pg.goto(URL+'#l10'); 
        print('errors',errs)
        await b.close()
asyncio.run(main())
