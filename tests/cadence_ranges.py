import json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
repo=Path(__file__).resolve().parents[1];url=sys.argv[1]
catalog=json.loads((repo/'catalog.json').read_text());register=json.loads((repo/'spotify-playlists.json').read_text())
by_id={c['id']:c for c in catalog['collections']}
assert len(by_id)==len(catalog['collections'])
assert len({(c['name'],c['range']) for c in catalog['collections']})==len(by_id)
for entry in register['collections']:
 c=by_id[entry['id']]
 assert c['range']==entry['range'] and c['spotifyPlaylistId']==entry['spotifyPlaylistId']
 assert [t['id'] for t in c['tracks']]==entry['trackIds']
 assert len(c['tracks'])==len({t['id'] for t in c['tracks']})
 assert all(t['source'].startswith('https://') and 'tempoNeedsReview' in t for t in c['tracks'])
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
 for w in [320,390,1440]:
  p=b.new_page(viewport={'width':w,'height':850},reduced_motion='reduce');errors=[]
  p.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
  p.on('pageerror',lambda e:errors.append(str(e)))
  saved={'tempo':'170–175','favorites':{'concrete-poetry':True},'custom':'keep','playlistCopies':{'concrete-poetry|169–173':{'url':'https://open.spotify.com/playlist/'+'L'*22,'version':'stale'}}}
  p.add_init_script('localStorage.setItem("rhythm-go-v1",'+json.dumps(json.dumps(saved))+')')
  p.goto(url);p.locator('.record-open').first.wait_for()
  assert p.locator('#cad').inner_text()=='169–173 SPM'
  bands=['165–168','169–173','174–178','179–182','185–190']
  assert p.locator('#tempos button').all_inner_texts()==bands
  for band in bands:
   p.get_by_role('button',name=band,exact=True).click()
   assert p.locator('.record-open').count()==len([c for c in catalog['collections'] if c['range']==band and c['tracks']])
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  for entry in register['collections']:
   c=by_id[entry['id']];p.goto(url+'?playlist='+c['id']+'&cadence=165–168');p.locator('#detailTitle').wait_for()
   assert p.locator('#detailRange').inner_text()==c['range']+' SPM'
   assert p.locator('#detailTracks .track-row strong').all_inner_texts()==[t['title'] for t in c['tracks']]
   if c.get('artworkPending'):assert p.locator('#detailArt').inner_text()=='Cover to follow'
   assert p.evaluate('document.querySelector("#playlistDetail").scrollWidth<=document.querySelector("#playlistDetail").clientWidth')
   assert p.evaluate('id=>currentCopy(catalog.collections.find(c=>c.id===id))',c['id'])==c['spotifyUrl'].split('?')[0]
  assert p.evaluate('JSON.parse(localStorage.getItem("rhythm-go-v1")).custom')=='keep'
  assert not errors,errors;p.close();print(w,'cadence, ordered mirror, covers, official links and storage OK',flush=True)
 p=b.new_page();writes=[]
 p.on('request',lambda r:writes.append(r.url) if r.request.method!='GET' else None)
 p.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
 p.goto(url);p.locator('.record-open').first.wait_for()
 result=p.evaluate('''async()=>{
 const c=catalog.collections.find(c=>c.spotifyPlaylistId),button=document.createElement('button'),out=document.createElement('p');
 const original=currentCopy(c),changed={...c,name:c.name+' edited',description:'updated',tracks:c.tracks.slice(1)};
 const same=await make(changed,button,out),draft={...c};delete draft.spotifyUrl;delete draft.publicUrl;delete draft.spotifyPlaylistId;
 const missing=await make(draft,button,out);return {original,same,missing,message:out.textContent};}''')
 assert result['original']==result['same'] and result['missing'] is None and 'still being prepared' in result['message']
 assert not writes,writes;print('Changed selections retain official IDs; unpublished editions never create copies; no Spotify writes',flush=True)
 b.close()
