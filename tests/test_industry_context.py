import unittest
import free_engine as f
import studio

class IndustryContextTests(unittest.TestCase):
    def test_specific_evidence(self):
        cases=[
            ('Food delivery','wrong item delivered and no reply from support','Wrong or missing items'),
            ('Online shopping','The delivery date keeps changing','Delivery delays'),
            ('Travel','Ticket booking cancelled and no refund','Returns & refunds'),
            ('Social media','Constant notifications','Ads & interruptions'),
            ('Dating','Pay to see matches','Pricing & plans'),
            ('Fitness','GPS distance is inaccurate','Tracking accuracy'),
            ('Education','The teaching is outdated','Lesson quality'),
            ('Productivity','Cannot save my file','Data loss & sync'),
            ('Ride booking','Driver asking for extra money','Driver conduct'),
            ('Payments & banking','Unable to send money','Failed transfers'),
            ('All apps','The widget is inaccurate','Design & features'),
            ('Payments & banking','Instant transaction','Other'),
            ('Social media','No glitches or crashes','Other'),
            ('Education','Glitch is resolved','Other'),
            ('All apps','No ads','Other'),
            ('Travel','No refund','Returns & refunds'),
        ]
        for p,text,expected in cases:
            with self.subTest(p=p,text=text):
                result=f.classify(text,p)
                self.assertEqual(result['category'],expected)
                self.assertIn(result['exact_quote'],text)
    def test_profile_integrity(self):
        categories=set()
        for profile,lines in f.PROFILES.items():
            report=f.report_lines(profile)
            self.assertEqual([k for k,_ in lines],[k for k,_ in report])
            studio.ruleset(report)
            keys={k for k,_ in lines}
            self.assertFalse(set(f.DOMAIN_EVIDENCE.get(profile,{}))-keys)
            if profile not in f.SECONDARY:categories.update(keys)
        self.assertFalse(set(f.CONTEXT)-categories)
