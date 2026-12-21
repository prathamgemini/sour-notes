"""Deterministic local analysis. Normalize for scoring only, preserving original offsets."""
import re
import unicodedata
from collections import Counter
from functools import lru_cache
from free_profiles import HINTS, PROFILES, SECONDARY, CONTEXT, WEAK_TERMS, DOMAIN_EVIDENCE

TOKEN=re.compile(r"[\u0900-\u097f]+|[^\W_]+(?:['’][^\W_]+)*")
STRETCH=re.compile(r'([a-z])\1{2,}')
ALIASES={
    'ishu':'issue','isue':'issue','lobi nahi ho raha':'lobby error','lobby nahi khul raha':'lobby error',
    'lag ho raha':'lag','lag karta':'lag','laag':'lag',
    'id band':'id blocked','id chali gayi':'lost id','id wapas':'id recovery','pesa lut':'money grabbing',
    'paisa loot':'money grabbing','paise loot':'money grabbing','purana map':'old map',
    'under eighteen':'under 18','age verification':'age restriction',
    'not following':'not follow','does not follow':'not follow','ignoring':'ignores',
    'galat jawab':'wrong answer','sahi jawab nahi':'wrong answer','galat batata':'wrong answer',
    'sahi nahi batata':'wrong answer','waisa nahi bana':'not follow','galat jankari':'wrong answer',
    'unable to close':'cannot close','unable to send':'cannot send','unable to access':'access denied',
    'refnd':'refund','refun':'refund','re fund':'refund','paymnt':'payment','delievery':'delivery',
    'cust care':'customer care','cust support':'customer support','customer svc':'customer service',
    'loggin':'login','log in':'login','sign in':'login','cant':'cannot',"can't":'cannot',
    'can not':'cannot','wont':'will not',"won't":'will not','doesnt':'does not',"doesn't":'does not',
    'isnt':'is not',"isn't":'is not',"didn't":'did not','didnt':'did not','dont':'do not',"don't":'do not',
    'crashes':'crash','crashing':'crash','crashed':'crash','freezes':'freeze','freezing':'freeze',
    'froze':'freeze','lagging':'lag','laggy':'lag','lags':'lag','hanging':'hang','delayed':'delay',
    'skipping':'skip','paused':'pause','pausing':'pause','stopping':'stop','stopped':'stop',
    'cancelled':'cancel','canceled':'cancel','cancelling':'cancel','charged twice':'double payment','not getting refund':'no refund',
    'पैसे कट गए':'money deducted','पैसा कट गया':'money deducted','रिफंड नहीं मिला':'no refund',
    'ऑर्डर नहीं आया':'not delivered','काम नहीं कर रहा':'not working','गलत सामान':'wrong item',
    'रिफंड':'refund','बहुत देर':'very late','पैसे वापस':'money back','पैसे कट गये':'money deducted',
    'not able to open':'not opening','does not open':'not opening','not able to login':'cannot login',
    'did not get my order':'not delivered','wrongly delivered':'wrong order','not delivered my order':'not delivered',
    'delivery boy':'delivery agent','delivery partner':'delivery agent','extra charges':'extra charge',
    'waiting for':'waiting','hours':'hour','hrs':'hour','mins':'minutes','hr':'hour','min':'minutes',
    'too much time':'taking too long','taking time':'taking too long','took too long':'taking too long',
    'out of date':'expired','expiry date':'expiry','spoilt':'spoiled','money debited':'money deducted',
    'customer service':'customer care','customer support':'customer care','customer help':'customer care',
    'customer care number':'customer care','no answer':'no response','not responding':'no response',
    'unauthorised payment':'fraud','unauthorized payment':'fraud','extra amount':'extra charge',
    'got different':'different item','received wrong':'wrong item','got wrong':'wrong item',
    'packing charges':'packing cost','bad condition':'damaged','poor condition':'damaged',
    'payment deducted':'money deducted','paid twice':'double payment',
    'price high':'high price','high prices':'high price','wrong products':'wrong product',
    'no delivery':'not delivered','delivered late':'late delivery','never delivered':'not delivered',
    'order cancelled':'order cancellation','not refunding':'no refund','not refunded':'no refund',
    'ads free':'ad free','ad free':'ad free','without ads':'without ad',
    'ads':'ad','adverts':'ad','advt':'ad','advts':'ad','advertisements':'ad',
    'paise kat gaye':'money deducted','paise kat gye':'money deducted','paisa kat gaya':'money deducted',
    'paise cut gaye':'money deducted','paisa kata':'money deducted','paise wapas':'money back',
    'order nahi aaya':'not delivered','order nhi aaya':'not delivered','order nahi mila':'not delivered',
    'order nahi aya':'not delivered','order nhi aya':'not delivered','galat saman':'wrong item',
    'galat item':'wrong item','bahut late':'very late','bahut slow':'very slow',
    'kaam nahi kar raha':'not working','kam nahi kar raha':'not working','kaam nhi kar raha':'not working',
    'nahi chal raha':'not working','nhi chal raha':'not working','login nahi ho raha':'cannot login',
    'khul nahi raha':'not opening','paisa wapas':'money back','refund nahi mila':'no refund',
    'refund nhi mila':'no refund','not received my order':'not delivered',
    'did not receive my order':'not delivered','did not arrive':'not delivered',
    'cannot open':'not opening','does not work':'not working','not functioning':'not working',
    'unable to login':'cannot login','cannot log in':'cannot login','charged extra':'extra charge',
}
ALIASES={tuple(k.split()):v.split() for k,v in ALIASES.items()}
MAX_ALIAS=max(map(len,ALIASES))
def tokens(text):
    # Preserve source ranges through spelling and phrase substitutions.
    raw=[]
    for m in TOKEN.finditer(text):
        term=unicodedata.normalize('NFKC',m[0]).casefold().replace('’',"'")
        raw.append((STRETCH.sub(r'\1',term),m.start(),m.end()))
    words=[x[0] for x in raw]
    i=0
    while i<len(raw):
        for length in range(min(MAX_ALIAS,len(raw)-i),0,-1):
            replacement=ALIASES.get(tuple(words[i:i+length]))
            if replacement and not re.search(r'[.!?\n]',text[raw[i][2]:raw[i+length-1][1]]):
                for word in replacement:yield word,raw[i][1],raw[i+length-1][2]
                i+=length
                break
        else:
            yield raw[i]
            i+=1

def words(text):
    return ' '.join(w for w,_,_ in tokens(text))

SIGNALS={k:re.compile(r'\b(?:'+v+r')\b') for k,(_,v) in HINTS.items()}
def detect(listings,groups):
    """Each listing has equal influence regardless of the number of reviews collected."""
    results=[]
    for listing,group in zip(listings,groups):
        title=words(listing['name'])
        summary=words(listing.get('summary') or '')
        description=words((listing.get('description') or '')[:650])
        genre=listing.get('genreId') or ''
        sample=[words(r['review_text']) for r in group]
        scores={}
        for name,rx in SIGNALS.items():
            expected=HINTS[name][0]
            genre_hit=expected and (genre==expected or (expected=='GAME' and genre.startswith('GAME_')))
            coverage=sum(bool(rx.search(t)) for t in sample)/max(10,len(sample))
            scores[name]=(.26 if genre_hit else 0)+.38*bool(rx.search(title))+.34*bool(rx.search(summary))+.08*min(3,len(set(rx.findall(description))))+coverage
        results.append(scores)
    best=[max(scores,key=scores.get) for scores in results]
    if len(set(best))>1 and all(s[b]>=.35 for s,b in zip(results,best)):
        if set(best)<={'Food delivery','Quick commerce','Online shopping'}:return 'Online shopping'
        return 'All apps'
    combined={name:sum(s[name] for s in results)/len(results) for name in SIGNALS}
    first,second=sorted(combined,key=combined.get,reverse=True)[:2]
    if combined[first]<.14 or combined[first]-combined[second]<.04:return 'All apps'
    return first

def forms(w):
    yield w
    if len(w)>=4 and w.endswith('s'):yield w[:-1]
    if len(w)>=5 and w.endswith('es'):yield w[:-2]
    if len(w)>=5 and w.endswith('ies'):yield w[:-3]+'y'
    if len(w)>=6 and w.endswith('ed'):yield from (w[:-2],w[:-1])
    if len(w)>=7 and w.endswith('ing'):yield from (w[:-3],w[:-3]+'e')

def report_lines(profile):
    extra=SECONDARY.get(profile,{})
    if profile not in SECONDARY:
        extra={k:DOMAIN_EVIDENCE.get(profile,{}).get(k,CONTEXT.get(k,'')) for k,_ in PROFILES[profile]}
    # Show representative phrases in the Method tab and exports. The engine
    # always evaluates the full dictionaries, including spelling variants.
    lines=[]
    for name,terms in PROFILES[profile]:
        if extra.get(name):
            base=terms.split(', ')
            examples=base[:6]+[x for x in extra[name].split(', ') if x not in base][:5]
            terms='Examples include '+', '.join(dict.fromkeys(examples))
        lines.append((name,terms))
    return lines

@lru_cache(maxsize=48)
def index(profile,secondary=False):
    entries={}
    for i,(name,terms) in enumerate(PROFILES[profile]):
        if secondary:terms=SECONDARY[profile].get(name, '')
        strong=set()
        if profile not in SECONDARY:
            context=CONTEXT.get(name,'')+','+DOMAIN_EVIDENCE.get(profile,{}).get(name,'')
            strong={tuple(words(t).split()) for t in context.split(',') if t.strip()}
            terms+=','+context
        phrases=dict.fromkeys(tuple(words(term).split()) for term in terms.split(',') if term.strip())
        for phrase in phrases:
            if phrase:entries.setdefault(phrase[0],[]).append((phrase,i,phrase in strong))
    return entries

SEVERE=re.compile(r"\b(?:unusable|fraud|stolen|unsafe|scam|blocked|deducted|not delivered|never received|lost (?:money|account)|money lost|account hacked|harassment|food poisoning|cannot (?:access|login|open|use|pay)|unable to (?:open|use|access|pay)|not working|not opening|double payment|no refund|refund denied|money stuck)\b")
def classify(text,profile,*,use_secondary=True):
    parts=list(tokens(text))
    seq=[p[0] for p in parts]
    if profile in ('Food delivery','Quick commerce','Online shopping'):
        for j in range(len(seq)-1):
            if seq[j].isdigit() and seq[j+1] in ('minutes','hour'):
                seq[j]='duration'
    winner=match_terms(text,parts,seq,index(profile),context=profile if profile not in SECONDARY else None)
    if winner is None and use_secondary and profile in SECONDARY:
        winner=match_terms(text,parts,seq,index(profile,True),True)
    category='Other'
    excerpt=text[:160]
    if winner is not None:
        i,a,b=winner
        category=PROFILES[profile][i][0]
        left=max(text.rfind(c,0,a) for c in '.!?\n')+1
        stop=re.search(r'[.!?\n]',text[b:])
        excerpt=text[max(left,a-70):b+min(95,stop.end() if stop else 95)]
    severity_text=re.sub(r'\b(?:no|without|never) (?:fraud|scam|harassment)\b','', ' '.join(seq))
    return dict(category=category,exact_quote=excerpt.strip() or text.strip()[:160],
                sentiment_severity='High' if SEVERE.search(severity_text) else 'Medium')

def match_terms(text,parts,seq,terms,secondary=False,context=False):
    scores=Counter()
    evidence={}
    seen=set()
    end=-1
    for start,word in enumerate(seq):
        if start<end:continue
        candidates=[]
        for variant in forms(word):
            for phrase,i,strong in terms.get(variant,()):
                n=len(phrase)
                if start+n>len(seq):continue
                if n>1 and re.search(r'[.!?\n]',text[parts[start][2]:parts[start+n-1][1]]):continue
                if any(q not in forms(seq[start+j]) for j,q in enumerate(phrase[1:],1)):continue
                if context:
                    # Avoid treating negated symptoms, successful transactions and
                    # explicitly resolved issues as evidence for a complaint.
                    negated=start>0 and seq[start-1] in ('no','without','never')
                    if start>=3 and seq[start-1] in ('or','nor') and seq[start-3] in ('no','without','never'):
                        negated=not re.search(r'[.!?\n]',text[parts[start-3][2]:parts[start][1]])
                    tail=seq[start+n:start+n+3]
                    if tail[:1] in (['resolved'],['fixed']) or tail[:2] in (['is','resolved'],['was','resolved'],['is','fixed'],['are','fixed']):continue
                    if word in ('transaction','payment','transfer') and (tail[:1] in (['successful'],['success']) or seq[start-1:start] in (['successful'],['instant'],['smooth'])):continue
                    if negated and word in ('bugs','glitches','crashes','charges','fees','delays','issues','problems','glitchy','laggy','notification','notifications','advertising','advertisements','error','ads','stability','cost','limits','complaints'):continue
                    if word in ('price','pricing','fare','service','design','interface','support','tracking','feature','features','delivery','layout','customer','payment','performance') and seq[start-1:start] in (['good'],['great'],['excellent'],['perfect'],['amazing'],['smooth'],['fast']):continue
                if context and strong:
                    if negated and word in ('issue','glitch','crash','lag','ad','bug','delay','problem','charge','fee','error','payment','subscription','spam','scam','fraud'):continue
                    if word=='ad' and seq[start+1:start+2]==['free']:continue
                if secondary:
                    if start and seq[start-1] in ('no','without','never'):
                        continue
                    if seq[start+n:start+n+1] in (['fixed'],['resolved']):continue
                    if seq[start+n:start+n+2] in (['is','fixed'],['is','resolved'],['are','resolved']):continue
                if n==1:
                    if word=='late' and seq[start+1:start+2]==['night']:continue
                    if phrase[0] in ('ad','fee','crash','bug','lag','delay','error','charge','charges','issue','slow','expensive','problem','glitch','fraud','scam') and start and seq[start-1] in ('no','without','never'):continue
                    if word=='ad' and seq[start+1:start+2]==['free']:continue
                    if word=='quality' and seq[start-1:start] in (['good'],['great'],['excellent']):continue
                    if word=='charge' and seq[start+1:start+2]==['phone']:continue
                candidates.append((n,strong,-i,phrase))
        if not candidates:continue
        n,strong,neg,phrase=max(candidates)
        i=-neg
        end=start+n
        if (i,phrase) in seen:continue
        seen.add((i,phrase))
        weight=1 if n==1 else n+1
        if context:
            if strong:
                weight=4 if n==1 else n+5
                category=PROFILES[context][i][0]
                if context=='Travel' and category=='Returns & refunds' and phrase[0] in ('refund','refunds','refunding','refunded') and seq[start+1:start+2]!=['received']:
                    weight=11
                if category in ('Wrong or missing items','Driver conduct','Delivery delays') and n>1:weight+=3
                if category=='Customer support' and phrase in [('customer','care'),('customer','support'),('support','team')]:weight=3
                if category=='Customer support' and phrase[-1]=='service':weight=2
                if category=='Pricing & plans' and word in ('paid','pay','paying','payment') and n==1:weight=2
            elif n==1 and phrase[0] in WEAK_TERMS:weight=.35
        scores[i]+=weight
        if i not in evidence or evidence[i][0]<weight:
            evidence[i]=(weight,parts[start][1],parts[end-1][2])
    if not scores:return None
    winner=max(scores,key=lambda i:(scores[i],evidence[i][0],-i))
    _,a,b=evidence[winner]
    return winner,a,b
