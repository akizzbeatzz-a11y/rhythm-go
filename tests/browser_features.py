import os,json,sys
from pathlib import Path
REPO=Path(__file__).resolve().parents[1]
from playwright.sync_api import sync_playwright
url=sys.argv[1]; catalog=json.loads((REPO/'catalog.json').read_text()); roots=next(c for c in catalog['collections'] if c['id']=='concrete-poetry')
roots={**roots,'range':'169–173'}
active_tracks=[t for t in roots['tracks'] if any(169<=v<=173 for v in [t['bpm'],t['bpm']*2,t['bpm']/2])]
version=json.dumps([roots['name'],roots['range'],roots['description'],[t['id'] for t in active_tracks]],ensure_ascii=False,separators=(',',':'))
playlist='A'*22;newid='B'*22
with sync_playwright() as pw:
 opts=dict(executable_path=os.environ.get('CHROMIUM_PATH',pw.chromium.executable_path),args=['--no-sandbox'])
 if url.startswith('https'):opts['proxy']={'server':os.environ['HTTPS_PROXY']}
 b=pw.chromium.launch(**opts)
 for w in [320,360,375,390,400,480,600,768,1440]:
  p=b.new_page(viewport={'width':w,'height':850},ignore_https_errors=True,reduced_motion='reduce');errors=[];requests=[]
  p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:requests.append(r.url))
  p.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
  p.goto(url);p.locator('.record-open').first.wait_for();p.locator('#support').wait_for()
  assert not any('artists.json' in x for x in requests),'Artist payload loaded eagerly'
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
  h=p.locator('header').bounding_box();assert h['x']+h['width']<=w
  for selector in ['.logo','#support','#connect']:
   bb=p.locator(selector).bounding_box();assert bb['x']>=17 and bb['x']+bb['width']<=w-17,(w,selector,bb)
  p.get_by_role('button',name='Support',exact=False).click();assert p.locator('#supportDialog').is_visible();assert 'coming soon' in p.locator('#supportDialog').inner_text();p.locator('#supportDialog .close').click()
  p.get_by_role('button',name='Concrete Poetry',exact=False).click();assert p.locator('#detailTracks .track-row').count()==len(active_tracks)
  p.locator('.artist-link').first.click();p.locator('#artistDetail .artist-links').wait_for();assert 'Gang Starr' in p.locator('#artistDetail').inner_text()
  link=p.get_by_role('link',name='Open artist on Spotify');assert '/artist/5cMgGlA1xGyeAB2ctYlRdZ' in link.get_attribute('href')
  p.locator('#artistDetail .close').click();assert p.locator('#playlistDetail').is_visible();p.locator('#detailBack').click()
  if w==390:p.evaluate('scrollTo(0,0)');p.screenshot(path='/tmp/release-mobile.png')
  if w==1440:p.evaluate('scrollTo(0,0)');p.screenshot(path='/tmp/release-desktop.png')
  assert not errors,errors;p.close();print('Responsive + artist + support',w,'OK',flush=True)
 # Reverse sync is strictly read-only, scoped to the connected Spotify account.
 p=b.new_page(viewport={'width':390,'height':850},ignore_https_errors=True);writes=[];state={'fail':False,'empty':False,'account':'test-owner'}
 saved={'tempo':'169–173','favorites':{'tape':True},'unrelated':{'kept':True},'playlistCopies':{'concrete-poetry|169–173':{'url':'https://open.spotify.com/playlist/'+playlist,'version':version}}}
 p.add_init_script("localStorage.setItem('rhythm-go-v1',"+json.dumps(json.dumps(saved))+ ");sessionStorage.setItem('rg-token',JSON.stringify({access:'test-token',expires:Date.now()+60000}))")
 def route(r):
  u=r.request.url
  if u.startswith('https://api.spotify.com/'):
   if r.request.method!='GET':writes.append(r.request.method+' '+u);return r.abort()
   if '/v1/me/playlists' in u:return r.fulfill(json={'items':[]})
   if u.endswith('/v1/me'):return r.fulfill(json={'id':state['account']})
   if '/items?' in u:
    if state['fail']:return r.fulfill(status=403,json={'error':{'message':'Forbidden'}})
    if state['empty']:return r.fulfill(json={'items':[],'next':None})
    if 'offset=0' in u:return r.fulfill(json={'items':[{'item':{'type':'track','id':roots['tracks'][0]['id'],'name':'Known','artists':[{'name':'Known'}]}},{'item':{'type':'track','id':newid,'name':'My new find','artists':[{'name':'New artist'}]}},{'item':None},{'item':{'type':'episode','id':'C'*22,'name':'Podcast'}}],'next':'more'})
    return r.fulfill(json={'items':[{'track':{'type':'track','id':newid,'name':'My new find','artists':[{'name':'New artist'}]}}],'next':None})
   return r.fulfill(json={'images':[],'genres':[]})
  if u.startswith(url):return r.continue_()
  return r.abort()
 p.route('**/*',route);p.goto(url+'?playlist=concrete-poetry');p.locator('#disconnect').wait_for();p.locator('#detailTitle').wait_for();assert p.locator('#playlistDetail').is_visible()
 p.locator('#syncSpotify').click();p.get_by_text('1 personal find synced.',exact=False).wait_for();assert p.locator('.personal-find').count()==1;assert 'Tempo not checked' in p.locator('#personalFinds').inner_text();assert p.locator('#detailTracks .track-row').count()==len(active_tracks)
 data=json.loads(p.evaluate("localStorage.getItem('rhythm-go-v1')"));assert data['unrelated']['kept'] and data['favorites']['tape'];assert len(data['spotifyFinds']['test-owner']['concrete-poetry|169–173']['tracks'])==1
 assert not writes,writes
 # Failure keeps the last successful snapshot; retries do not duplicate finds.
 state['fail']=True;p.locator('#syncSpotify').click();p.get_by_text('Your saved finds have been kept.',exact=False).wait_for();assert p.locator('.personal-find').count()==1
 state['fail']=False;p.locator('#syncSpotify').click();p.get_by_text('1 personal find synced.',exact=False).wait_for();assert p.locator('.personal-find').count()==1
 # A different connected account must never see the first account's saved finds.
 isolated=b.new_page(viewport={'width':390,'height':850},ignore_https_errors=True)
 snapshot=p.evaluate("localStorage.getItem('rhythm-go-v1')")
 isolated.add_init_script("localStorage.setItem('rhythm-go-v1',"+json.dumps(snapshot)+");sessionStorage.setItem('rg-token',JSON.stringify({access:'other-test-token',expires:Date.now()+60000}))")
 state['account']='other-account';isolated.route('**/*',route);isolated.goto(url+'?playlist=concrete-poetry');isolated.locator('#disconnect').wait_for()
 assert isolated.evaluate('spotifyAccount()')=='other-account'
 assert isolated.locator('.personal-find').count()==0
 isolated.close();state['account']='test-owner'
 # A removal in Spotify changes only the personal section, never the public selection.
 state['empty']=True;p.locator('#syncSpotify').click();p.get_by_text('No extra tracks found.',exact=False).wait_for();assert p.locator('.personal-find').count()==0;assert p.locator('#detailTracks .track-row').count()==len(active_tracks)
 # Safe update check surfaces a prompt, without reloading or clearing user data.
 p.route('**/build.json',lambda r:r.fulfill(json={'version':'future-build'}));p.evaluate('lastBuildCheck=0;checkForUpdate()');p.locator('#updateBanner').wait_for();assert p.locator('#playlistDetail').is_visible();assert p.evaluate("JSON.parse(localStorage.getItem('rhythm-go-v1')).unrelated.kept")
 print('Mocked Spotify sync, pagination, account storage, failure, retry, removal and update prompt OK',flush=True)
 b.close()
