"""Stateless web entry point. Only allowlisted demo documents are shared."""
from flask import Flask, request, Response, jsonify, abort, redirect
from pathlib import Path
import json, threading, re, time
import studio as s

ROOT=s.ROOT
app=Flask(__name__,static_folder=None)
app.config['MAX_CONTENT_LENGTH']=20000

# Vercel forwards the rewritten function URL to Flask.
from urllib.parse import parse_qs
original_app=app.wsgi_app
def routed(environ,start_response):
    if environ.get('PATH_INFO','').rstrip('/') in ('/api/index','/api/index.py'):
        route=parse_qs(environ.get('QUERY_STRING',''),keep_blank_values=True).get('route',[''])[0]
        environ['PATH_INFO']='/'+route.lstrip('/')
    return original_app(environ,start_response)
app.wsgi_app=routed

@app.after_request
def headers(response):
    response.headers.update({'Cache-Control':'no-store','Referrer-Policy':'no-referrer',
        'X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY'})
    return response

@app.get('/')
def home():
    html=(ROOT/'studio.html').read_text('utf8')
    css=(ROOT/'base.css').read_text('utf8')
    return html.replace('/*TODAY*/null',s.encode(s.date.today().isoformat())).replace(
        '/*PROVIDERS*/null',s.encode(dict(catalog=s.providers.CATALOG,regions=s.providers.REGIONS))).replace(
        '/*BASE*/',css).replace('/*CONFIG*/',s.encode(s.COUNTRIES)).replace('/*HOSTED*/false','true')

@app.get('/demo')
@app.get('/report/<rid>')
def demo(rid='demo'):
    # Reports stay on the demo site. No review datasets ship in this repo.
    if rid not in {'demo','f8a9fc03697e9444','8fec5b91d190c216','3e5f36aa113370a2','8287221bbfaf64ff'}:
        abort(404)
    return redirect('https://sour-notes.vercel.app/' + ('demo' if rid=='demo' else 'report/'+rid))

@app.post('/report-assets')
@app.post('/search')
@app.post('/start')
def api():
    if request.headers.get('Sec-Fetch-Site','same-origin')!='same-origin' or not request.is_json:abort(403)
    params=request.get_json()
    if not isinstance(params,dict) or not isinstance(params.get('country'),str) or params['country'] not in s.COUNTRIES:
        return jsonify(error='Choose a Google Play country.'),400
    if request.path=='/report-assets':
        ids=params.get('ids')
        if not isinstance(ids,list) or len(ids)!=2 or not all(map(s.valid_id,ids)):
            return jsonify(error='Invalid listings.'),400
        template=(ROOT/'comparison.html').read_text('utf8')
        def pair(key):
            values=params.get(key)
            return values if isinstance(values,list) and len(values)==2 and all(isinstance(v,str) for v in values) else ['','']
        titles=pair('titles')
        devices=[next((d for d in ('Mobile','Android TV') if name.endswith(' ('+d+')')),'') for name in pair('names')]
        names=s.report_names(titles,ids,pair('publishers'),devices) if all(titles) else None
        if params.get('layoutOnly') is True:return jsonify(icons=['',''],template=template,names=names)
        def icon(pid):
            try:return s.app_icon(s.listing(pid,params['country']).get('icon'))
            except Exception:return ''
        with s.ThreadPoolExecutor(2) as pool:
            icons=list(pool.map(icon,ids))
        return jsonify(icons=icons,template=template,names=names)
    if request.path=='/search':
        try:return jsonify(s.lookup(params['q'],params['country']))
        except Exception:return jsonify(error='Google Play search failed. Try the full listing URL or try again later.'),502
    if (params.get('mode') not in ('batch','local') or not isinstance(params.get('ids'),list)
        or not all(isinstance(i,str) for i in params['ids']) or not isinstance(params.get('key',''),str)):
        return jsonify(error='Check your comparison settings.'),400
    info=dict(stage='Checking Google Play listings',counts=[0,0])
    stop=threading.Event()
    result={}
    def output(rows,meta):
        data=dict(meta,rows=rows,categories=[x[0] for x in meta['lines']]+['Other'],sample=[])
        result['html']=(ROOT/'comparison.html').read_text('utf8').replace('/*DATA*/',s.encode(data))
        result['names']=meta['names']
        result['icons']=meta['icons']
    def run():
        try:s.build(params,info,stop,output)
        except ValueError as e:
            result['error']=str(e) if type(e) is ValueError else 'Invalid response. Try a different listing.'
        except Exception:result['error']='Unable to finish collection. Try fewer reviews or a different country.'
    def stream():
        worker=threading.Thread(target=run,daemon=True)
        worker.start()
        try:
            while worker.is_alive():
                yield json.dumps(dict(progress=info))+'\n'
                worker.join(1.5)
            yield json.dumps(result,ensure_ascii=False)+'\n'
        finally:stop.set()
    return Response(stream(),mimetype='application/x-ndjson')
