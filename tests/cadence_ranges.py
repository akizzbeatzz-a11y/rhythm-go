import os,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
url=sys.argv[1];repo=Path(__file__).resolve().parents[1]
collection=json.loads((repo/'catalog.json').read_text())['collections'][0]
assert collection['range']=='169–173'
ethnic=json.loads((repo/'catalog.json').read_text())['collections'][1]
assert ethnic['id']=='ethnic-beats' and ethnic['range']=='169–173' and ethnic['artworkPending']
assert len(ethnic['tracks'])==len({t['id'] for t in ethnic['tracks']})==30
assert all(any(169<=v<=173 for v in [t['bpm'],t['bpm']*2,t['bpm']/2]) for t in ethnic['tracks'])
tracks=collection['tracks'];assert len(tracks)==len({t['id'] for t in tracks})==30
assert all(any(169<=v<=173 for v in [t['bpm'],t['bpm']*2,t['bpm']/2]) for t in tracks)
assert all(t['durationSeconds']>=120 and t['tempoSources'] and t['review']=='source-checked' for t in tracks)
assert json.loads((repo/'catalog.draft.json').read_text())==json.loads((repo/'catalog.json').read_text())
world=json.loads((repo/'catalog.json').read_text())['collections'][2:4]
assert [c['id'] for c in world]==['no-borders-169-173','no-borders-174-178']
assert not ({t['id'] for t in world[0]['tracks']} & {t['id'] for t in world[1]['tracks']})
artist_index=json.loads((repo/'artists.json').read_text())
for c in world:
 lo,hi=map(float,c['range'].split('–'))
 assert c['artworkPending'] and c['edition']=='first-listening'
 assert len(c['tracks'])==len({t['id'] for t in c['tracks']})==30
 assert all(any(lo<=v<=hi for v in [t['bpm'],t['bpm']*2,t['bpm']/2]) for t in c['tracks'])
 assert all(t['source'].startswith('https://') and t['durationSeconds']>=120 and artist_index['trackArtists'][t['id']] for t in c['tracks'])
bosporus=json.loads((repo/'catalog.json').read_text())['collections'][4:]
assert [(c['id'],c['range'],len(c['tracks'])) for c in bosporus]==[
 ('bosporus-calling-169-173','169–173',27),('bosporus-calling-179-182','179–182',30)]
assert not ({t['id'] for t in bosporus[0]['tracks']} & {t['id'] for t in bosporus[1]['tracks']})
for c in bosporus:
 lo,hi=map(float,c['range'].split('–'))
 assert c['targetTracks']==30 and c['artworkPending']
 assert c['curationStatus']==('first-listening-complete' if len(c['tracks'])==30 else 'building-toward-30')
 assert len(c['tracks'])==len({t['id'] for t in c['tracks']})
 assert all(any(lo<=b<=hi for b in [t['bpm'],t['bpm']*2,t['bpm']/2]) for t in c['tracks'])
 assert all(t['durationSeconds']>=120 and t['tempoSources'] and artist_index['trackArtists'][t['id']] for t in c['tracks'])
 assert 'estimates' in c['description'] and 'validation' in c['description']
discovered=[t for c in bosporus for t in c['tracks'] if t.get('discoverySources')]
assert len(discovered)==7 and len({t['id'] for t in discovered})==7
assert all(t['audioRhythmCheck']['recordingDurationDifferenceSeconds']<2 and t['audioRhythmCheck']['windows'] and t['tempoSources'] for t in discovered)
with sync_playwright() as pw:
 opts={'executable_path':os.environ.get('CHROMIUM_PATH',pw.chromium.executable_path),'args':['--no-sandbox']}
 if url.startswith('https'):opts['proxy']={'server':os.environ['HTTPS_PROXY']}
 b=pw.chromium.launch(**opts)
 for w in [320,390,1440]:
  p=b.new_page(viewport={'width':w,'height':850},ignore_https_errors=True)
  p.add_init_script("localStorage.setItem('rhythm-go-v1',JSON.stringify({tempo:'170–175',custom:'keep'}))")
  p.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
  p.goto(url);p.get_by_role('button',name='Concrete Poetry',exact=False).wait_for()
  assert p.locator('#tempos button').all_inner_texts()==['165–168','169–173','174–178','179–182']
  assert p.locator('#cad').inner_text()=='169–173 SPM'
  for band,count,half in [('165–168',0,'82.5–84'),('169–173',4,'84.5–86.5'),('174–178',1,'87–89'),('179–182',1,'89.5–91')]:
   p.get_by_role('button',name=band,exact=True).click();assert p.locator('#half').inner_text().startswith(half)
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
   if count:
    assert p.locator('.record-open').count()==count
    name='Concrete Poetry' if band=='169–173' else 'No Borders' if band=='174–178' else 'Bosporus Calling'
    p.get_by_role('button',name=name,exact=False).click();assert p.locator('#detailTracks .track-row').count()==30;assert p.locator('#detailRange').inner_text()==band+' SPM';p.locator('#detailBack').click()
   else:assert p.locator('.record-open').count()==0;assert p.locator('.empty').is_visible()
  assert p.evaluate("JSON.parse(localStorage.getItem('rhythm-go-v1')).custom")=='keep'
  assert p.evaluate('catalog.collections[0]')==collection
  # Old shared links must open the complete fixed playlist, never a renamed subset.
  p.goto(url+'?playlist=concrete-poetry&cadence=174–178');p.locator('#detailTitle').wait_for()
  assert p.locator('#detailRange').inner_text()=='169–173 SPM';assert p.locator('#detailTracks .track-row').count()==30
  p.locator('#detailBack').click();p.get_by_role('button',name='Ethnic Beats',exact=False).click()
  assert p.locator('#detailTracks .track-row').count()==30 and p.locator('#detailRange').inner_text()=='169–173 SPM'
  assert p.locator('#detailArt').inner_text()=='Cover to follow'
  assert p.evaluate("(()=>{let d=document.querySelector('#playlistDetail');return d.scrollWidth<=d.clientWidth})()")
  for c in world+bosporus:
   p.goto(url+'?playlist='+c['id']+'&cadence=165–168');p.locator('#detailTitle').wait_for()
   assert p.locator('#detailRange').inner_text()==c['range']+' SPM'
   assert p.locator('#detailTracks .track-row').count()==len(c['tracks']) and p.locator('#detailArt').inner_text()=='Cover to follow'
   assert p.evaluate("(()=>{let d=document.querySelector('#playlistDetail');return d.scrollWidth<=d.clientWidth})()")
  p.close();print(w,'fixed range, legacy selection, deep link and storage OK',flush=True)
 p=b.new_page(ignore_https_errors=True);created=[];adds={}
 legacy={'version':'old-19-track-selection','url':'https://open.spotify.com/playlist/'+'L'*22}
 other={'version':'old-174-selection','url':'https://open.spotify.com/playlist/'+'O'*22}
 saved={'tempo':'169–173','playlistCopies':{'concrete-poetry':legacy,'concrete-poetry|174–178':other,'concrete-poetry|169–173':legacy,'bosporus-calling-169-173|169–173':legacy,'bosporus-calling-179-182|179–182':legacy},'favorites':{'concrete-poetry':True},'custom':'keep'}
 p.add_init_script("localStorage.setItem('rhythm-go-v1',"+json.dumps(json.dumps(saved))+");sessionStorage.setItem('rg-token',JSON.stringify({access:'test-token',expires:Date.now()+60000}))")
 def route(r):
  u=r.request.url;method=r.request.method
  if u.startswith('https://api.spotify.com/'):
   assert 'L'*22 not in u and 'O'*22 not in u,'Existing personal playlist was accessed'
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
 p.route('**/*',route);p.goto(url);p.locator('#disconnect').wait_for();p.get_by_role('button',name='Concrete Poetry',exact=False).wait_for()
 assert not created,'Loading the app created a Spotify copy'
 def make_playlist():return p.evaluate("async()=>await make(catalog.collections[0],document.createElement('button'),document.createElement('p'))")
 a=make_playlist();assert len(created)==1;assert make_playlist()==a;assert len(created)==1
 assert created[0][1]['name']=='dig&run. / Concrete Poetry · 169–173' and created[0][1]['public'] is False
 assert adds[created[0][0]]==['spotify:track:'+t['id'] for t in tracks]
 stored=json.loads(p.evaluate("localStorage.getItem('rhythm-go-v1')"));assert stored['playlistCopies']['concrete-poetry']==legacy
 assert stored['playlistCopies']['concrete-poetry|174–178']==other
 assert stored['playlistCopies']['concrete-poetry|169–173']['url']==a
 assert stored['custom']=='keep' and stored['favorites']['concrete-poetry']
 other_copy=p.evaluate("async()=>await make(catalog.collections[1],document.createElement('button'),document.createElement('p'))")
 assert len(created)==2 and other_copy!=a and created[1][1]['name']=='dig&run. / Ethnic Beats · 169–173'
 assert adds[created[1][0]]==['spotify:track:'+t['id'] for t in ethnic['tracks']]
 stored=json.loads(p.evaluate("localStorage.getItem('rhythm-go-v1')"));assert stored['playlistCopies']['concrete-poetry|169–173']['url']==a
 assert stored['playlistCopies']['ethnic-beats|169–173']['url']==other_copy
 for i,c in enumerate(world+bosporus,2):
  copied=p.evaluate("async i=>await make(catalog.collections[i],document.createElement('button'),document.createElement('p'))",i)
  assert len(created)==i+1 and created[i][1]['name']=='dig&run. / '+c['name']+' · '+c['range']
  assert adds[created[i][0]]==['spotify:track:'+t['id'] for t in c['tracks']]
  assert p.evaluate("async i=>await make(catalog.collections[i],document.createElement('button'),document.createElement('p'))",i)==copied
  assert len(created)==i+1
  stored=json.loads(p.evaluate("localStorage.getItem('rhythm-go-v1')"))
  assert stored['playlistCopies'][c['id']+'|'+c['range']]['url']==copied
 assert len({row[0] for row in created})==6
 p.evaluate("sessionStorage.setItem('dig-open-after-login','concrete-poetry');sessionStorage.setItem('dig-range-after-login','174–178');reopenPending()")
 assert p.locator('#detailRange').inner_text()=='169–173 SPM';assert p.locator('#detailTracks .track-row').count()==30
 print('Mocked exact ordered Spotify transfers, reuse, stale Bosporus copy replacement, old-copy protection and OAuth resume OK',flush=True)
 b.close()
