import os,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
url=sys.argv[1];repo=Path(__file__).resolve().parents[1]
original=json.loads((repo/'catalog.json').read_text())['collections'][0]
old_version=json.dumps([original['name'],original['range'],original['description'],[t['id'] for t in original['tracks']]],ensure_ascii=False,separators=(',',':'))
with sync_playwright() as pw:
 opts={'executable_path':os.environ.get('CHROMIUM_PATH',pw.chromium.executable_path),'args':['--no-sandbox']}
 if url.startswith('https'):opts['proxy']={'server':os.environ['HTTPS_PROXY']}
 b=pw.chromium.launch(**opts)
 for w in [320,390,1440]:
  p=b.new_page(viewport={'width':w,'height':850},ignore_https_errors=True)
  p.add_init_script("localStorage.setItem('rhythm-go-v1',JSON.stringify({tempo:'170–175',custom:'keep'}))")
  p.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
  p.goto(url);p.locator('.record-open').wait_for()
  assert p.locator('#tempos button').all_inner_texts()==['165–168','169–173','174–178','179–182']
  assert p.locator('#cad').inner_text()=='169–173 SPM'
  for band,count,half in [('165–168',0,'82.5–84'),('169–173',9,'84.5–86.5'),('174–178',10,'87–89'),('179–182',0,'89.5–91')]:
   p.get_by_role('button',name=band,exact=True).click();assert p.locator('#half').inner_text().startswith(half)
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
   if count:
    p.locator('.record-open').click();assert p.locator('#detailTracks .track-row').count()==count;assert p.locator('#detailRange').inner_text()==band+' SPM';p.locator('#detailBack').click()
   else:assert p.locator('.record-open').count()==0;assert p.locator('.empty').is_visible()
  assert p.evaluate("JSON.parse(localStorage.getItem('rhythm-go-v1')).custom")=='keep'
  assert p.evaluate('catalog.collections[0]')==original
  p.close();print(w,'four cadence selections and preservation OK',flush=True)
 # Saving one cadence selection must not evict another or the legacy copy.
 p=b.new_page(ignore_https_errors=True);created=[];adds={}
 legacy={'version':old_version,'url':'https://open.spotify.com/playlist/'+'L'*22}
 saved={'tempo':'169–173','playlistCopies':{'concrete-poetry':legacy},'favorites':{'concrete-poetry':True},'custom':'keep'}
 p.add_init_script("localStorage.setItem('rhythm-go-v1',"+json.dumps(json.dumps(saved))+");sessionStorage.setItem('rg-token',JSON.stringify({access:'test-token',expires:Date.now()+60000}))")
 def route(r):
  u=r.request.url;method=r.request.method
  if u.startswith('https://api.spotify.com/'):
   if '/v1/me/playlists' in u:
    if method=='GET':return r.fulfill(json={'items':[]})
    body=r.request.post_data_json;id=chr(65+len(created))*22;created.append((id,body));adds[id]=[];return r.fulfill(json={'id':id,'external_urls':{'spotify':'https://open.spotify.com/playlist/'+id}})
   if u.endswith('/v1/me'):return r.fulfill(json={'id':'test-owner'})
   if '/items' in u:
    id=u.split('/playlists/')[1].split('/')[0]
    if method=='GET':return r.fulfill(json={'items':[],'next':None})
    adds[id].extend(r.request.post_data_json['uris']);return r.fulfill(json={'snapshot_id':'saved'})
   return r.fulfill(json={'images':[]})
  return r.continue_() if u.startswith(url) else r.abort()
 p.route('**/*',route);p.goto(url);p.locator('#disconnect').wait_for();p.locator('.record-open').wait_for()
 def make_band(band):return p.evaluate("async band=>await make(collectionView(catalog.collections[0],band),document.createElement('button'),document.createElement('p'))",band)
 a=make_band('169–173');z=make_band('174–178');assert a!=z;assert len(created)==2
 assert make_band('169–173')==a;assert len(created)==2
 assert [len(adds[x[0]]) for x in created]==[9,10]
 assert set(adds[created[0][0]]).isdisjoint(adds[created[1][0]])
 assert set(adds[created[0][0]]+adds[created[1][0]])=={'spotify:track:'+t['id'] for t in original['tracks']}
 stored=json.loads(p.evaluate("localStorage.getItem('rhythm-go-v1')"));assert stored['playlistCopies']['concrete-poetry']==legacy
 assert stored['playlistCopies']['concrete-poetry|169–173']['url']==a
 assert stored['playlistCopies']['concrete-poetry|174–178']['url']==z
 assert stored['custom']=='keep' and stored['favorites']['concrete-poetry']
 # Deep links and pending auth must restore the intended cadence.
 p.evaluate("sessionStorage.setItem('dig-open-after-login','concrete-poetry');sessionStorage.setItem('dig-range-after-login','174–178');reopenPending()")
 assert p.locator('#detailRange').inner_text()=='174–178 SPM'
 print('Mocked cadence-specific Spotify copies, transfer IDs, re-use, legacy storage and OAuth resume OK',flush=True)
 b.close()
