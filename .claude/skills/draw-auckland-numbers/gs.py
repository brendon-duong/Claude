import os,json,time,jwt,urllib.request,urllib.parse
def token():
    key=os.environ['GOOGLE_PRIVATE_KEY'].replace('\\n','\n'); em=os.environ['GOOGLE_SERVICE_ACCOUNT_EMAIL']; now=int(time.time())
    a=jwt.encode({'iss':em,'scope':'https://www.googleapis.com/auth/spreadsheets https://www.googleapis.com/auth/drive','aud':'https://oauth2.googleapis.com/token','iat':now,'exp':now+3600},key,algorithm='RS256')
    d=urllib.parse.urlencode({'grant_type':'urn:ietf:params:oauth:grant-type:jwt-bearer','assertion':a}).encode()
    return json.load(urllib.request.urlopen('https://oauth2.googleapis.com/token',d))['access_token']
TOK=token()
def call(m,url,body=None):
    r=urllib.request.Request(url,method=m,data=json.dumps(body).encode() if body is not None else None,headers={'Authorization':'Bearer '+TOK,'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(r) as x: return json.load(x)
    except urllib.error.HTTPError as e: raise RuntimeError(f'{e.code} {e.read().decode()[:300]}')
S='https://sheets.googleapis.com/v4/spreadsheets/'
def meta(sid): return call('GET',S+sid+'?fields=properties.title,sheets.properties(title,sheetId,gridProperties)')
def dump(sid,rng='A1:D400'):
    m=meta(sid); tabs=[s['properties']['title'] for s in m['sheets']]
    q='&'.join('ranges='+urllib.parse.quote(f"'{t}'!{rng}") for t in tabs)
    d=call('GET',S+sid+'/values:batchGet?'+q+'&valueRenderOption=FORMATTED_VALUE')
    return m['properties']['title'],{t:v.get('values',[]) for t,v in zip(tabs,d['valueRanges'])}
def batch(sid,reqs): return call('POST',S+sid+':batchUpdate',{'requests':reqs})
def put(sid,rng,values,raw=True):
    return call('PUT',S+sid+'/values/'+urllib.parse.quote(rng)+'?valueInputOption='+('RAW' if raw else 'USER_ENTERED'),{'values':values})
def fmt(n):
    s='0'+str(int(n))
    if s.startswith('02'):
        return f'{s[:3]} {s[3:6]} {s[6:]}'
    return f'{s[:2]} {s[2:5]} {s[5:]}'
