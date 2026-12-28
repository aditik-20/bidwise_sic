import streamlit as st
from pathlib import Path
import re,html,json,hashlib,sys,os
from bidwise_reader import extract,notice
from art import hall
st.set_page_config(page_title='BidWise • Tender desk',page_icon='☕',layout='wide')
home=Path(__file__).parent.resolve()
S=st.session_state
def show(s):st.markdown(s,unsafe_allow_html=True)
def e(s):return html.escape(str(s))
show('<style>'+ (home/'style.css').read_text()+'</style>')
data=json.loads((home/'demo.json').read_text())
smart='2026_NITT_933498_1'
events=data['notices']
hits=data['hits']
qs=data['questions']
smartname='Smart access control & vehicle management'
hits[smart]=[dict(x,text=x['quote'],filename=x['url'].split('/')[-1],tender=smart) for x in data['sources']]
qs[smart]='What is the EMD amount?'
for ev in events:
    t=ev['tender']
    if t not in hits:hits[t]=[dict(ev,text=ev['quote'])]
    qs.setdefault(t,'What deadline extension was announced?')
S.setdefault('uploads',{})
S.setdefault('answers',{})
S.setdefault('proof',{})
S.setdefault('budget',{})
S.setdefault('contracts',{})
S.setdefault('saved',[])
S.setdefault('tid',smart)
S.setdefault('page','Overview')
hits.update(S.uploads)
@st.cache_resource
def corpus(path,stamp):
    import sqlite3
    db=sqlite3.connect(':memory:',check_same_thread=False)
    db.execute('create table docs(t,f,p,url,uid,body)')
    names={}
    with open(path,encoding='utf8') as file:
        for line in file:
            x=json.loads(line)
            t=x['tender'] or 'DOC-'+x['doc']
            names.setdefault(t,x['filename'])
            db.execute('insert into docs values(?,?,?,?,?,?)',(t,x['filename'],x['page'],x['url'],x['uid'],x['text']))
    db.execute('create index ids on docs(t)')
    db.commit()
    return db,names
folder=home/'handoff'
path=folder/'evidence.jsonl'
full=path.is_file()
names={t:v[0]['filename'] for t,v in hits.items()}
if full:
    db,index=corpus(str(path),path.stat().st_mtime_ns)
    names.update(index)
else:index={}
def title(t):
    if t==smart:return smartname
    return re.sub(r'[_]+',' ',re.sub(r'(?i)\.pdf$','',names[t]))
def rows(t):
    if t in index:
        return [dict(tender=t,filename=f,page=p,url=u,uid=i,text=b) for f,p,u,i,b in db.execute('select f,p,url,uid,body from docs where t=?',(t,))]
    return hits[t]
def go(page,t=None):
    S.page=page
    if t:S.tid=t
def button(label,page,key,t=None,primary=False):
    st.button(label,key=key,on_click=go,args=(page,t),type='primary' if primary else 'secondary',use_container_width=True)
def card(label,value,detail=''):
    show(f'<div class="paper"><div class="label">{e(label)}</div><div class="display">{e(value)}</div><div class="muted">{e(detail)}</div></div>')
def tile(label,value,info):
    show(f'<div class="tile"><div class="label">{e(label)}</div><b>{e(value)}</b><small>{e(info)}</small></div>')
def cite(x):
    st.text(x.get('quote',x.get('text','')))
    st.caption(f"{x['filename']}   ·   Page {x['page']}")
    if x.get('url','').startswith(('https://','http://')):st.link_button('Open original PDF ↗',x['url']+'#page='+str(x['page']))
nav=['Overview','Tender explorer','Ask BidWise','Eligibility check','Document checklist','Amendments','Reports']
icons=['space_dashboard','search','forum','fact_check','folder_open','history','description']
t=S.tid
if t not in names:t=S.tid=smart
page=S.page
notices=[x for x in events if x['tender']==t]
with st.sidebar:
    show('<div class="brand"><span class="seal">B</span>Bid<i>Wise</i></div><div class="navhead">Workspace</div>')
    for j,n in enumerate(nav):
        st.button(n,icon=f':material/{icons[j]}:',type='primary' if page==n else 'secondary',key='nav'+str(j),on_click=go,args=(n,),use_container_width=True)
    st.divider()
    show(f'<div class="navhead">In review</div><div class="side">{e(title(t))}<br><br>{e(t)}</div>')
    button('Switch tender →','Tender explorer','switch')
    show('<div class="side">'+('Local index connected' if full else 'Pilot library · saved excerpts')+'<br>Private session · no live portal</div>')
show(f'<div class="label">Procurement desk &nbsp; / &nbsp; {e(page)}</div>')
if page!='Overview':
    st.title(page)
    if page!='Tender explorer':show(f'<span class="tag">{e(t)}</span> &nbsp; {e(title(t))}')
if page=='Overview':
    show(f'<div class="hero">{hall()}<div class="label">Selected tender &nbsp; · &nbsp; {e(t)}</div><div class="display">{e(title(t))}</div><small>Review the terms, trace each change and prepare your bid.</small></div>')
    for col,(n,label) in zip(st.columns(3),[('Tender explorer','Explore tenders →'),('Ask BidWise','Ask about this tender'),('Reports','Prepare report')]):
        with col:button(label,n,'home'+n,primary=n=='Tender explorer')
    for col,a in zip(st.columns(4),[('Library',len(names),'Tender & document records'),('Notices',len(notices),'On selected tender'),('Shortlist',len(S.saved),'Saved this session'),('Questions',sum(map(len,S.answers.values())),'Across this session')]):
        with col:tile(*a)
    l,r=st.columns([1.4,1])
    with l:
        st.subheader('Review desk')
        for i,k in enumerate((S.saved+[t]+list(names))):
            if i>=6:break
            if k in (S.saved+[t]+list(names))[:i]:continue
            button('0'+str(i+1)+'     ·     '+title(k).title(),'Ask BidWise','recent'+k,k)
    with r:
        st.subheader('Notice journal')
        for v in sorted(events,key=lambda x:x['issued'],reverse=True)[:3]:
            card(v['issued']+' · '+v['kind'],v['value'],v['tender'])
        button('View timeline','Amendments','timeline')
elif page=='Tender explorer':
    with st.expander('Upload a local PDF'):
        f=st.file_uploader('Text-based PDF · up to 40 MB',type=['pdf'])
        if f and st.button('Read PDF'):
            from pypdf import PdfReader
            try:
                k='PDF-'+hashlib.sha256(f.getvalue()).hexdigest()[:12]
                items=[]
                for i,p in enumerate(PdfReader(f).pages,1):
                    words=(p.extract_text() or '').split()
                    for j in range(0,len(words),130):
                        items.append(dict(tender=k,filename=f.name,page=i,url='',uid=f'{k}-{i}-{j}',text=' '.join(words[j:j+160])))
                if items:S.uploads[k]=items;go('Ask BidWise',k);st.rerun()
                else:st.warning('No selectable text. This document needs OCR.')
            except Exception as err:st.error(str(err))
    q=st.text_input('Search by title or tender ID',placeholder='Try Smart Access or GEM/2026')
    view=st.radio('Show',['All','Shortlisted','With notices','Uploaded'],horizontal=True)
    options=[k for k in names if all(w in (k+' '+title(k)).lower() for w in q.lower().split()) and {'All':True,'Shortlisted':k in S.saved,'With notices':any(x['tender']==k for x in events),'Uploaded':k in S.uploads}[view]]
    st.caption(f'{len(options)} records')
    if len(options)>8:
        num=st.selectbox('Page',range(1,(len(options)+7)//8+1))
        options=options[(num-1)*8:num*8]
    for k in options:
        a,b,c=st.columns([5,1.5,1.5])
        with a:card(k,title(k))
        with b:button('Review →','Ask BidWise','open'+k,k,True)
        with c:
            if st.button('Remove' if k in S.saved else '☆ Save',key='save'+k):
                (S.saved.remove if k in S.saved else S.saved.append)(k)
                st.rerun()
elif page=='Ask BidWise':
    records=rows(t)
    st.caption(f'{len(records)} searchable passages · '+('Local keyword search and evidence rules' if t in index or t in S.uploads else 'Pilot excerpts with saved model drafts where available'))
    if notices:st.warning('Saved changes exist. Check the amendment timeline before relying on original terms.')
    gpu=False
    if (folder/'bidwise_engine.py').exists() and t in index and not t.startswith('DOC-'):
        gpu=st.checkbox('Use full hybrid search + QLoRA · requires CUDA and model dependencies')
    q=st.text_input('Your question',qs.get(t,'What is the EMD amount?'),key='q'+t)
    if st.button('Find evidence',type='primary',disabled=not q.strip()):
        words=set(re.findall(r'\w+',q.lower()))-set('what the is of for when a in to'.split())
        ranked=sorted(records,key=lambda x:len(words&set(re.findall(r'\w+',x['text'].lower()))),reverse=True)
        if q==qs.get(t) and t in data['drafts'] and t not in index:ranked=records
        draft=data['drafts'].get(t) if q==qs.get(t) else None
        field=extract(q,t,ranked,events,draft)
        mode='Local evidence reader'
        if gpu:
            try:
                sys.path.insert(0,str(folder))
                import bidwise_engine
                with st.spinner('Running hybrid search and adapter…'):res=bidwise_engine.ask(q,t)
                field,draft,ranked=res['field'],res['draft'],res['hits']
                mode='Hybrid + adapter'
            except Exception as err:st.warning('GPU mode unavailable. Using local reader. '+str(err))
        if re.search('extension|extended|deadline|closing|submission end',q,re.I) and notices:
            days=re.findall(r'\d{4}-\d\d-\d\d',q)
            if re.search(r'\d',q) and (len(days)!=1 or days[0] not in q):field={'status':'Use one ISO notice date YYYY-MM-DD or open Amendments'}
            else:
                v=notice(t,events,days[0] if days else None)
                field=dict(v,answer=v.get('value','')) if 'value' in v else v
        S.answers.setdefault(t,[]).append(dict(q=q,field=field,draft=draft,hits=ranked[:5],mode=mode))
    for i,x in enumerate(reversed(S.answers.get(t,[]))):
        with st.expander(x['q'],expanded=i==0):
            v=x['field']
            card(x['mode'],v.get('answer','Review source passages'),v['status'])
            if 'quote' in v: cite(v)
            if x['draft']:st.caption('Unverified model draft · '+str(x['draft'].get('obligation',x['draft'].get('status'))))
            if st.checkbox('Show ranked passages',key=f"pass{t}{len(S.answers[t])-i}"):
                for y in x['hits']:cite(y)
    if t not in S.answers:
        with st.expander('Preview source passages'):
            for x in records[:3]:cite(x)
    button('Review documents →','Document checklist','doc')
elif page=='Eligibility check':
    st.caption('Self-declared information only. Verify exemptions, technical changes and supporting documents separately.')
    v=extract('What EMD amount is required?',t,rows(t))
    amount=100000 if t==smart else int(re.sub('[^0-9]','',v['answer'])) if re.fullmatch(r'(?:Rs\.?|₹|INR)\s*[0-9,]+(?:/-)?',v.get('answer',''),re.I) else None
    if amount is not None:
        budget=st.number_input('EMD budget in INR',0,value=S.budget.get(t,85000 if t==smart else 0),step=1000,key='b'+t)
        S.budget[t]=budget
        status=st.selectbox('EMD applicability',['Unknown','Required','Exemption claimed'],key='gate'+t)
        finding=f'Budget gap ₹{max(0,amount-budget):,}' if status=='Required' else 'Review applicability'
        card('Earnest money deposit',f'₹{amount:,}',finding+' · Payment evidence still required')
        cite(hits[smart][0] if t==smart else v)
    else:st.info('No unambiguous EMD amount in these passages. Review the source document.')
    if t==smart:
        st.subheader('Similar contract experience')
        st.caption('Enter annual INR values for separate completed similar contracts within the five years before the due date. Example values are fictional.')
        values=st.text_input('Separate values with spaces',S.contracts.get(t,'1600000 1550000'))
        S.contracts[t]=values
        if values and all(w.isdecimal() for w in values.split()):
            for col,(n,m) in zip(st.columns(3),[(1,3000000),(2,1500000),(3,1000000)]):
                with col:tile(f'{n} × ₹{m:,}', 'Meets' if sum(int(w)>=m for w in values.split())>=n else 'Below','Value threshold only')
        else:st.info('Enter whole rupees without commas.')
        with st.expander('View contract clauses'):
            for x in hits[smart]:
                if 'contract(s)' in x['field']:cite(x)
    else:
        st.caption('Contract route checks are specific to the Smart Access tender.')
        button('Open Smart Access example','Eligibility check','case',smart)
    button('Check supporting documents →','Document checklist','openproof')
elif page=='Document checklist':
    st.caption('Track evidence in this session. Confirm applicability against the full PDF.')
    docs=S.proof.setdefault(t,{})
    if t==smart:
        for n in ['Work order','Completion certificate','Manufacturer authorization','SBI Collect receipt','EMD return form']:docs.setdefault(n,'Unknown')
    with st.form('add'+t,clear_on_submit=True):
        label=st.text_input('Add a document from the tender')
        if st.form_submit_button('Add document') and label.strip():docs.setdefault(label.strip(),'Unknown')
    flags=['Unknown','Available','Missing','Check exemption']
    for n in docs:
        docs[n]=st.selectbox(n,flags,index=flags.index(docs[n]),key='pf'+t+n)
    if docs:st.progress(list(docs.values()).count('Available')/len(docs),text=f"{list(docs.values()).count('Available')} of {len(docs)} reported available")
    if t==smart:
        with st.expander('Source requirements'):
            for x in hits[t]:
                if x['field'] in ['Payment receipt','manufacturer_form','completion_certificate','work_order','emd_return_form']:cite(x)
    button('Prepare report →','Reports','rep')
elif page=='Amendments':
    st.caption('Historical notices in the saved dataset. Verify the current status on the issuing portal.')
    if not notices:st.info('No linked notice in this snapshot. Changes may still exist.')
    for v in sorted(notices,key=lambda x:x['issued'],reverse=True):
        card(v['issued']+' · '+v['kind'],v['value'],v['quote'])
        with st.expander(v['filename']):cite(v)
    for k in sorted({v['tender'] for v in events}-{t}):button('Open '+title(k),'Amendments','not'+k,k)
elif page=='Reports':
    st.caption('Includes session answers, original references, notices and self-declared information. Open the HTML file in a browser to print or save as PDF.')
    a=S.answers.get(t,[])
    payload=dict(tender=t,title=title(t),notices=notices,checklist=S.proof.get(t,{}),budget=S.budget.get(t),annual_values=S.contracts.get(t),answers=[dict(question=x['q'],result=x['field']) for x in a])
    report='<meta charset="utf-8"><style>body{font:17px Georgia;color:#402619;max-width:850px;margin:6%;line-height:1.55}article{border-top:1px solid #cdab8b;padding:16px 0;break-inside:avoid}small{color:#825638}h1{background:#402619;padding:20px;color:#fff6ee}</style><h1>BidWise • Review notes</h1><h2>'+e(title(t))+'</h2>'+e(t)+'<p>Historical snapshot. Verify terms and supporting documents. No eligibility verdict.</p>'
    for label,value in [('Questions',len(a)),('Notices',len(notices)),('Checklist',len(payload['checklist']))]:st.write(label,value)
    for name,v in [('EMD budget (INR)',payload['budget']),('Contract values',payload['annual_values']),*payload['checklist'].items()]:
        if v is not None:report+=f'<p>{e(name)} · {e(v)}</p>'
    for q,v in [(x['q'],x['field']) for x in a]+[(x['issued']+' '+x['kind'],x) for x in notices]:
        report+=f"<article><strong>{e(q)}</strong><p>{e(v.get('answer',v.get('value',v.get('status'))))}</p><p>{e(v.get('quote',''))}</p><small>{e(v.get('filename',''))} {e(v.get('page',''))} {e(v.get('url',''))}</small></article>"
    st.download_button('Download printable report',report,'BidWise_Report.html','text/html',type='primary')
    st.download_button('Download structured data',json.dumps(payload,ensure_ascii=False,indent=2),'BidWise.json','application/json')
    button('Add evidence →','Ask BidWise','ask')
