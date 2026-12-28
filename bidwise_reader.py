"""Evidence reader for reranked tender passages. No training labels are read here."""
import re
from datetime import date

DAY=r'\d{1,2}[-./]\d{1,2}[-./]\d{4}'
TIME=r'(?:[ @]*(?:\()?\d{1,2}[:.]\d{2}(?::\d{2})?(?:\s*[ap]\.?m\.?)?\)?)?'
RULES=[
 ('security',r'\bEMD\b|earnest money',r'\b(?:EMD|Earnest Money Deposit)(?:\s+amount)?[ |:]*((?:Rs\.?|INR|₹)\s*[\d,]+(?:\.\d+)?(?:/-)?)'),
 ('experience',r'similar (?:work|contract)',r'((?:last|past)\s+\d+\s+years?\s+(?:ending|up to|as on)\s+'+DAY+')'),
 ('deadline',r'submission end|bid clos|receipt of bids|submission deadline|bid end date',r'(?:Bid Submission End Date|Bid End Date/Time|Last Date\s*/\s*Time for receipt of bids(?: through e-procurement)?(?: is)?|Bid closing date)[ |:]*('+DAY+TIME+')'),
 ('certificate',r'certificate.*(?:MSE|purchase preference)',r'Purchase preference[^.;]{0,100}?MSEs having (valid [\w -]{2,45}? Certificate)(?: and whose credentials[^.;]{0,120}?portal)?'),
 ('exemption',r'(?=.*startup)(?=.*turnover)',r'(If the bidder is a (?:DPIIT registered )?Startup, [^.]{0,130}?relaxed[^.]{0,110}?Turnover[^.]{0,200}\.(?: The bidder seeking Relaxation from Turnover[^.]{1,170}\.)?)'),
 ('financial',r'(?:minimum|average).*turnover',r'(?<!OEM )minimum average annual turnover(?: of the bidder)?(?:\s*\(For (?:the last )?\d+ (?:Financial )?Years?\))?[ |:]*((?:(?:Rs\.?|INR|₹)\s*)?[\d,]+(?:\.\d+)?\s*(?:lakh|crore)(?:s|\s*\(s\))?|(?:Rs\.?|INR|₹)\s*[\d,]+(?:\.\d+)?)(?![\d,])')]
def notice(tid,events,issued=None):
    group=[e for e in events if tid and e['tender']==tid]
    if not issued and any(e['kind']=='cancellation' for e in group): return {'status':'Review cancellation'}
    ds=[e for e in group if e['kind']=='deadline' and (not issued or e['issued']==issued)]
    if not ds: return {'status':'No matching saved extension'}
    try:
        for e in ds:
            if date.fromisoformat(e['value'])<date.fromisoformat(e['issued']): raise ValueError
    except (ValueError,TypeError): return {'status':'Review notice dates'}
    latest=max(e['issued'] for e in ds)
    chosen=[e for e in ds if e['issued']==latest]
    if len({e['value'] for e in chosen})!=1: return {'status':'Review conflicting notices'}
    return dict(chosen[0],status='Recorded extension only. Verify later notices')
def extract(q,tid,hits,events=(),draft=None):
    if not tid or any(x['tender']!=tid for x in hits): return {'status':'Invalid tender scope'}
    rules=[r for r in RULES if re.search(r[1],q,re.I)]
    if len(rules)!=1: return {'status':'Review question scope'}
    cat,_,pattern=rules[0]
    if cat=='financial' and re.search(r'\b(?:OEM|manufacturer)\b',q,re.I): return {'status':'Review manufacturer turnover separately'}
    found=[]
    for rank,x in enumerate(hits,1):
        for m in re.finditer(pattern,x['text'],re.I):
            quote=m[0]
            if cat=='experience':
                left=x['text'][:m.start()].split(';')[-1][-240:]
                label=re.search(r'similar (works?|contracts?)[^;]*$',left,re.I)
                if not label or re.search('tax return|turnover|balance sheet',label[0],re.I): continue
                quote=label[0]+quote
            if len(quote.strip())<12 or not re.search('[a-z]',quote,re.I): continue
            found.append(dict(category=cat,answer=m[1],quote=quote,rank=rank,
                **{k:x[k] for k in ('uid','filename','page','url','tender')}))
    if not found: return {'status':'No explicit supported field'}
    def key(f):
        v=''.join(f['answer'].lower().split())
        if cat=='deadline':
            v=v.replace('@','')
            return re.sub(r'^(\d{1,2})[-./](\d{1,2})[-./]',r'\1-\2-',v)
        return v
    if len({key(f) for f in found})>1:
        return {'status':'Review conflicting fields','candidates':found}
    # A saved model selection can break ties only among matching spans.
    agreed=[f for f in found if draft and draft.get('question')==q and draft.get('tender')==tid
            and draft.get('uid')==f['uid'] and f['answer'] in draft.get('quote','')]
    best=dict((agreed or found)[0],status='Source field only',adapter_agrees=bool(agreed))
    related=[e for e in events if e['tender']==tid]
    if related:
        best['status']='Original field. Review amendments'
        if cat=='deadline': best['extension']=notice(tid,events)
    return best
