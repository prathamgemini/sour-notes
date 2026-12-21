import unittest,threading
from unittest.mock import patch
import studio,free_engine as f

class FreeRules(unittest.TestCase):
    def test_detection(self):
        examples={
          'Food delivery':'Order food from restaurants','Quick commerce':'Groceries and vegetables',
          'Music streaming':'Music and songs','Video streaming':'Watch TV shows and movies',
          'AI assistants':'AI assistant','Gaming':'FPS battle royale','Social media':'Social network and followers',
          'Payments & banking':'UPI and bank transfers','Online shopping':'Shopping marketplace',
          'Ride booking':'Book a cab','Productivity':'Spreadsheet and documents',
          'Travel':'Flights and hotels','Fitness':'Workout and step counter',
          'Dating':'Dating profiles','Education':'Online courses and exams','All apps':'Something else'}
        self.assertEqual(set(examples),set(f.PROFILES))
        for profile,title in examples.items():
            with self.subTest(profile=profile):
                studio.ruleset(f.PROFILES[profile])
                self.assertEqual(f.detect([dict(name=title)]*2,[[],[]]),profile)
        self.assertEqual(f.detect([dict(name='Music'),dict(name='Dating')],[[],[]]),'All apps')
        self.assertEqual(f.detect([dict(name='A',genreId='GAME_ACTION')]*2,[[],[]]),'Gaming')
        self.assertEqual(f.detect([dict(name='A')]*2,[[dict(review_text='grocery order')]*20]*2),'Quick commerce')

    def test_examples(self):
        for text,expected in [('paisa kat gaya','Cancellations & refunds'),('refnd nhi mila','Cancellations & refunds'),
                ('order nahi aaya','Delivery time & area'),('ऑर्डर नहीं आया','Delivery time & area'),
                ('No reply from cust care','Customer support'),('I got the WRONG item!!','Wrong or missing items'),
                ('soooo slow','Checkout & app issues'),('damage to my order, refund refund refund denied','Cancellations & refunds'),
                ('no bugs and no delays','Other'),('great quality','Other'),
                ('I was too late night shopping','Other'),('A nice day','Other')]:
            with self.subTest(text=text):
                r=f.classify(text,'Quick commerce')
                self.assertIn(r['exact_quote'],text)
                self.assertEqual(r['category'],expected)

    def test_long_quote(self):
        text='🛒'*250+'. '+('🙂'*180)+' paisa kat gaya!'
        r=f.classify(text,'Payments & banking')
        self.assertIn('paisa kat gaya',r['exact_quote'])
        self.assertIn(r['exact_quote'],text)
        self.assertEqual(r['sentiment_severity'],'High')

    def test_free_pipeline(self):
        def collect(pid,name,*args):
            return [dict(review_id=pid,app_name=name,date='2026-12-01',rating=1,review_text='My order never arrived, paisa kat gaya')]
        with patch.object(studio,'lookup',side_effect=lambda pid,c:[dict(name=pid,summary='Order food from restaurants')]),patch.object(studio,'collect',side_effect=collect),patch.object(studio.providers,'urlopen') as send:
            results=[]
            studio.build(dict(country='in',ids=['one.app','two.app'],limit=25,mode='local'),{},threading.Event(),lambda rows,meta:results.append((rows,meta)))
            send.assert_not_called()
            rows,meta=results[0]
            self.assertEqual(meta['profile'],'Food delivery')
            self.assertEqual(meta['rules_version'],2)
            self.assertTrue(all(r['category'] in {k for k,_ in meta['lines']} for r in rows))


    def test_assistant_and_gaming_phrases(self):
        for profile,text,expected in [
            ('Gaming','net ishu fix karo','Servers & login'),
            ('Gaming','Game auto back hota hai','Device compatibility'),
            ('Gaming','Please fix bullet registration','Performance & controls'),
            ('Gaming','worst game ever','Other'),
            ('Gaming','please do not download this game','Other'),
            ('Gaming','GG best game ever','Other'),
            ('AI assistants','It does not follow directions','Accuracy & instructions'),
            ('AI assistants','Why is my account on hold?','Access & login'),
            ('AI assistants','It keeps asking for my credit card','Payments & refunds'),
            ('AI assistants','Just terrible','Other')]:
            with self.subTest(text=text):
                result=f.classify(text,profile)
                self.assertEqual(result['category'],expected)
                self.assertIn(result['exact_quote'],text)

    def test_extended_terms(self):
        for profile,extra in f.SECONDARY.items():
            self.assertFalse(set(extra)-{name for name,_ in f.PROFILES[profile]})
            studio.ruleset(f.report_lines(profile))
        for profile,text,expected in [
            ('Quick commerce',"I can't cancel my order",'Cancellations & refunds'),
            ('Quick commerce','payment keeps failing at checkout','Checkout & app issues'),
            ('Quick commerce','Location problem every day','Delivery time & area'),
            ('Quick commerce','ordered a drink, received a used product','Product quality'),
            ('Quick commerce','The price is too high','Pricing & offers'),
            ('Quick commerce','no payment problems','Other'),
            ('Quick commerce','payment issue is resolved','Other'),
            ('Quick commerce','My location is correct and payment was successful','Other'),
            ('Quick commerce','A used product marketplace','Other'),
            ('Quick commerce','I have no location issues','Other'),
            ('Quick commerce','Payment keeps failing but my refund was denied','Cancellations & refunds'),
            ('Quick commerce','no scam or fraud here','Other'),
            ('Music streaming','There are too many adds between tracks','Ads & paywalls'),
            ('Music streaming','Can you restore autoplay?','Playback restrictions'),
            ('Video streaming','It is difficult to navigate','Navigation & stability'),
            ('Video streaming','Please bring more variety','Content availability'),
            ('Video streaming','Lots of movies available','Other'),
            ('AI assistants','It keeps going in circles','Accuracy & instructions'),
            ('AI assistants','Why do I need government ID?','Access & login'),
            ('Gaming','My character is stuck','Performance & controls'),
            ('Gaming','The map is beautiful','Other')]:
            with self.subTest(text=text):
                result=f.classify(text,profile)
                self.assertEqual(result['category'],expected)
                self.assertIn(result['exact_quote'],text)
        self.assertEqual(f.classify('no scam here','Quick commerce')['sentiment_severity'],'Medium')
