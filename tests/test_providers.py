import io
import json
import secrets
import threading
import unittest
from unittest.mock import patch
import providers
import studio


def fake_collect(pid,name,*args):
    return [dict(app_name=name,review_id=pid+str(i),rating=1,date='2026-12-19',
                 review_text='Login failed '+str(i)) for i in range(2)]


def reply(req,timeout):
    body=json.loads(req.data)
    system=body.get('system') or body['messages'][0]['content']
    if 'taxonomy' in system:
        stage='categories'
        obj=dict(categories=[dict(name='Issue '+str(i),terms=['login','lost','offline']) for i in range(7)])
    elif 'Classify each' in system:
        stage='labels'
        items=json.loads(body['messages'][-1]['content'])
        obj=dict(results=[dict(id=row['id'],category='Issue 0',exact_quote=row['text'],
                               sentiment_severity='Medium') for row in items])
    else:
        stage='roadmap'
        obj=dict(ideas=[dict(app=0,category=0,title='Check sign-in',finding='Login failed',
                             test='Reproduce failure',measure='Failed attempts per login',refs=[0,1])])
    response=dict(model='resolved-'+stage)
    if 'anthropic.com' in req.host:
        response['content']=[dict(type='text',text=json.dumps(obj))]
    else:
        response['choices']=[dict(message=dict(content=json.dumps(obj)))]
    return io.BytesIO(json.dumps(response).encode())



class ProviderTests(unittest.TestCase):
    def test_mocked_advanced_run(self):
        for provider,(_,models) in providers.CATALOG.items():
            with self.subTest(provider=provider), patch.object(
                studio,'lookup',side_effect=lambda p,c:[dict(name=p)]), patch.object(
                studio,'collect',side_effect=fake_collect), patch.object(
                providers,'urlopen',side_effect=reply) as send:
                marker=secrets.token_hex(16)
                params=dict(ids=['one.app','two.app'],country='in',mode='batch',limit=25,
                            provider=provider,model=models[0],key=marker,approved=True)
                output=[]
                studio.build(params,{},threading.Event(),lambda rows,meta:output.append((rows,meta)))
                rows,meta=output[0]
                self.assertEqual(meta['ai'],4)
                self.assertNotIn(marker,studio.encode(output))
                self.assertTrue(all(r['exact_quote'] in r['review_text'] for r in rows))
                for args in send.call_args_list:
                    self.assertNotIn(marker.encode(),args.args[0].data)
