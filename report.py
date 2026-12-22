"""Generate a self-contained comparison from the Blender sweeps."""
from pathlib import Path
import json,csv
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
def rows(name):
    with (root/name).open(encoding='utf-8-sig') as f:
        return [list(map(float,r)) for r in list(csv.reader(f))[1:]]
data=[]
for a,k,i in zip(rows('AxlePath.csv'),rows('Kickback.csv'),rows('Idler.csv')):
    assert a[0]==i[0]==k[0]==len(data)
    data.append([a[3],a[4],k[6],i[1],k[8],i[2]])
assert len(data)==151
html=(root/'report.tpl').read_text().replace('__DATA__',json.dumps(data,separators=(',',':')))
path=root/'MetaV5.html'
path.write_text(html)
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1180,'height':900},device_scale_factor=1.5)
    page.goto(path.as_uri())
    page.locator('main').screenshot(path=str(root/'gallery'/'Travel.png'))
    page.locator('input').focus();page.keyboard.press('Home')
    assert page.locator('#travel').inner_text()=='0 mm'
    page.keyboard.press('End')
    assert page.locator('#shock').inner_text()=='55.00 mm'
    browser.close()
