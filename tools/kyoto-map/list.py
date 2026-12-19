# 使い方: python list.py リスト.xlsx → 6〜49 行の展示を venues.json にする(住所はリンク先のページから)
import sys, re, json, html, urllib.request, urllib.parse, pathlib
from concurrent.futures import ThreadPoolExecutor
import openpyxl

ws = openpyxl.load_workbook(sys.argv[1], data_only=True).worksheets[0]
UA = {'User-Agent': 'personal-map-script/1.0'}
ADDR = re.compile(r'(?:京都府)?京都市(?:北|上京|左京|中京|東山|下京|南|右京|伏見|山科|西京)区[^<>"\\|｜、。\n]{2,45}')


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=15).read().decode('utf-8', 'replace')


def row(r):
    title, venue, area, hours = (str(ws.cell(r, c).value or '').strip() for c in (2, 3, 4, 5))
    link = ws.cell(r, 2).hyperlink.target if ws.cell(r, 2).hyperlink else ''
    found = []
    if link:
        try:
            text = re.sub(r'<(script|style)[\s\S]*?</\1>', '', get(link))
            text = html.unescape(re.sub(r'<[^>]+>', '\n', text))
            found = list(dict.fromkeys(m.strip() for m in ADDR.findall(text)))
        except Exception as err:
            found = []
    return {'row': r, 'title': title, 'venue': venue, 'area': area, 'hours': hours, 'link': link, 'addresses': found[:4]}


with ThreadPoolExecutor(6) as ex:
    rows = [x for x in ex.map(row, range(6, 50)) if x['title'] and x['venue']]
pathlib.Path('venues.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding='utf-8')
for x in rows:
    print(x['row'], x['venue'], '|', x['area'], '|', x['addresses'])
