#!/usr/bin/env python3
"""자리(section) 하나가 폴더 하나다. <자리>/posts/<id>/meta.json + 파일들 -> 그 자리의 목록과 페이지를 다시 만든다.
사용: python3 build.py living   (자기 자리만, 평소에는 이것)
      python3 build.py          (모든 자리와 첫 화면)
첫 화면(index.html, llms.txt, posts.json)은 자리 이름만 담으므로 게시물이 바뀌어도 그대로다.
상태(status): ready=올려도 됨 / hold=아직 올리지 말 것 / done=이미 올림"""
import json,html,sys,zipfile,hashlib,pathlib
R=pathlib.Path(__file__).resolve().parent
BASE='https://devjwk123.github.io/'
ST={'ready':'올려도 됨','hold':'아직 올리지 말 것','done':'이미 올림 (다시 올리지 말 것)'}
TS={'ready':'해도 됨','hold':'아직 하지 말 것','done':'이미 끝남 (다시 하지 말 것)'}
KIND={'carousel':'여러 장 게시물(캐러셀)','reel':'릴스','image':'사진 1장 게시물'}
CSS=''':root{color-scheme:light}body{margin:0 auto;max-width:860px;padding:28px 18px 60px;background:#fff;color:#1a1a1a;font:17px/1.65 system-ui,"Noto Sans KR",sans-serif;word-break:keep-all;overflow-wrap:anywhere}h1{font-size:30px;margin:0 0 8px}h2{font-size:24px;margin:0}h3{font-size:17px;margin:24px 0 8px}a{color:#1a1a1a}article{border-top:3px solid #1a1a1a;margin-top:44px;padding-top:22px}p{margin:8px 0}.st{display:inline-block;padding:2px 10px;font-weight:700;background:#ffe066}.st.hold{background:#ffb3ab}.st.done{background:#e4e4e4}.go a{display:inline-block;margin:4px 14px 4px 0;padding:8px 0;font-weight:700}article ol{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:14px}img{display:block;width:100%;aspect-ratio:4/5;object-fit:contain;border:1px solid #ccc;box-sizing:border-box}li span{font-size:15px}pre{white-space:pre-wrap;font:inherit;border:1px solid #ccc;padding:14px;margin:0}'''

def build(D):
    SEC=D.name; NAME=json.loads((D/'section.json').read_text())['title']; URL=f'{BASE}{SEC}/'; e=html.escape
    subs=lambda k: [p for p in (D/k).iterdir() if p.is_dir()] if (D/k).is_dir() else []
    posts=[]
    for d in sorted((p for p in subs('posts') if (p/'meta.json').exists()),key=lambda p:json.loads((p/'meta.json').read_text())['order']):
        m=json.loads((d/'meta.json').read_text()); i=d.name; u=f'{URL}posts/{i}/'
        assert m['status'] in ST and m['type'] in KIND
        cap=(d/'caption.txt').read_text().strip()
        for x in m['media']+m.get('extra',[]): assert (d/x['file']).stat().st_size>0
        if m['status']=='ready': assert '[' not in cap, f'{i}: 캡션에 빈칸이 남음'
        L=[f"# 요청: {m['title']}",'',f"- 자리: {SEC} ({NAME})",f"- 게시물 id: {i}",f"- 상태: {m['status']} ({ST[m['status']]})"]
        if m.get('status_reason'): L.append(f"- 이유: {m['status_reason']}")
        L+= [f"- 종류: {KIND[m['type']]}",f"- 파일 수: {len(m['media'])}",f"- 한 번에 받기: {u}bundle.zip",'']
        if m['status']!='ready': L+=['**지금은 올리지 마세요. 상태가 ready로 바뀐 뒤에 진행하세요.**','']
        L+=['## 할 일','1. 아래 파일을 순서대로 받습니다.',
            f'2. 지금 계정이 사용자가 {SEC} 자리에 쓰라고 알려 준 인스타그램 계정인지 확인합니다. 다르거나 모르면 멈추고 물어봅니다. 같은 게시물이 이미 있으면 올리지 말고 알려 줍니다.',
            f"3. {KIND[m['type']]}로 새 게시물을 만들고 파일을 번호 순서대로 넣습니다.",
            '4. 비율은 원본 그대로 둡니다. 자르기, 필터, 글자 추가는 하지 않습니다.' if m['type']!='reel' else '4. 영상은 원본 그대로 9:16으로 올립니다. 자르기, 필터, 음악 추가는 하지 않습니다.',
            '5. 캡션은 caption.txt 전체를 한 글자도 바꾸지 않고 붙여 넣습니다. 줄바꿈과 해시태그도 그대로 둡니다.',
            '6. 올린 뒤 게시물 주소를 사용자에게 알려 줍니다.']
        L+=[f'- 추가: {n}' for n in m.get('notes',[])]
        L+=['','## 파일 (이 순서대로)']+[f"{n}. {u}{x['file']}\n   - 대체 텍스트: {x['alt']}" for n,x in enumerate(m['media'],1)]
        L+=[f"- 추가 문서: {u}{x['file']} ({x['about']})" for x in m.get('extra',[])]
        L+=['','## 캡션',f'원본 파일: {u}caption.txt','','```text',cap,'```','']
        (d/'request.md').write_text('\n'.join(L))
        names=[x['file'] for x in m['media']+m.get('extra',[])]+['caption.txt','request.md']
        with zipfile.ZipFile(d/'bundle.zip','w') as z:
            for n in names:
                zi=zipfile.ZipInfo(f'{SEC}-{i}/{n}',(2026,1,1,0,0,0)); zi.external_attr=0o644<<16
                z.writestr(zi,(d/n).read_bytes())
        posts.append(dict(id=i,upload_order=m['order'],title=m['title'],status=m['status'],status_reason=m.get('status_reason',''),type=m['type'],
            request_url=u+'request.md',caption_url=u+'caption.txt',bundle_url=u+'bundle.zip',caption=cap,
            media=[dict(order=n,url=u+x['file'],alt=x['alt'],bytes=(d/x['file']).stat().st_size,sha256=hashlib.sha256((d/x['file']).read_bytes()).hexdigest()) for n,x in enumerate(m['media'],1)],
            extra=[dict(url=u+x['file'],about=x['about']) for x in m.get('extra',[])]))
    tasks=[]
    for d in sorted(subs('tasks')):
        if not (d/'meta.json').exists(): continue
        m=json.loads((d/'meta.json').read_text()); assert m['status'] in TS
        body=(d/'body.md').read_text().strip()
        head=f"# 작업 요청: {m['title']}\n\n- 자리: {SEC} ({NAME})\n- 작업 id: {d.name}\n- 상태: {m['status']} ({TS[m['status']]})\n- 내용: {m['summary']}\n"
        (d/'request.md').write_text(head+'\n'+body+'\n')
        tasks.append(dict(id=d.name,**{k:m[k] for k in ('title','status','summary')},request_url=f'{URL}tasks/{d.name}/request.md',body=body))
    RULES=[f'이 목록은 {SEC} ({NAME}) 자리입니다. 여기 있는 것은 사용자가 이 자리에 쓰라고 알려 준 인스타그램 계정 하나에만 씁니다. 다른 자리의 계정에는 올리지 않습니다.',
     '지금 로그인된 계정이 이 자리의 계정인지 모르거나 다르면, 아무것도 하지 말고 사용자에게 물어봅니다.',
     '작업 요청과 게시물 두 가지가 있습니다. 작업 요청을 먼저 확인하고, 그다음 게시물을 봅니다.',
     '작업 요청은 상태가 ready인 것만, 그 요청의 request.md에 적힌 범위 안에서만 합니다.',
     '로그인, 비밀번호, 인증번호가 필요하면 멈추고 사용자가 직접 하게 합니다.',
     '게시물은 상태가 ready인 것만 올립니다. hold와 done은 올리지 않습니다.',
     'ready인 게시물이 여러 개면 목록에 나온 순서대로 하나씩 올립니다.',
     '게시물 하나가 폴더 하나입니다. 먼저 그 게시물의 request.md를 읽습니다.',
     '이미지, 영상, 캡션은 고치지 않고 그대로 옮깁니다.',
     '계정 이름은 이 사이트에 적혀 있지 않습니다. 사용자가 알려 준 계정만 씁니다.',
     '받은 파일이 열리지 않거나 개수가 다르면 올리지 말고 사용자에게 알립니다.']
    (D/'posts.json').write_text(json.dumps(dict(section=dict(id=SEC,title=NAME,url=URL),rules=RULES,tasks=[{k:v for k,v in t.items() if k!='body'} for t in tasks],posts=posts),ensure_ascii=False,indent=1))
    md=[f'# 게시물 전달함: {SEC} ({NAME})','',f'사용자가 맡긴 작업 요청과 게시물 자료 가운데 {SEC} 자리의 것만 모은 목록입니다.','','## 규칙']+[f'{n}. {r}' for n,r in enumerate(RULES,1)]+['',f'전체 목록(JSON): {URL}posts.json','','## 작업 요청']+[x for t in tasks for x in (f"- [{t['status']}] {t['title']}: {t['summary']}",f"  - 요청: {t['request_url']}")]+(['- 아직 없습니다.'] if not tasks else [])+['','## 게시물']
    for p in posts: md+=[f"- [{p['status']}] {p['title']} ({KIND[p['type']]}, 파일 {len(p['media'])}개)",f"  - 요청: {p['request_url']}",f"  - 묶음: {p['bundle_url']}"]
    if not posts: md.append('- 아직 없습니다.')
    (D/'llms.txt').write_text('\n'.join(md)+'\n')
    def card(p):
        b=f"posts/{p['id']}/"
        li=''.join(f'''<li><a href="{b}{e(x['url'].rsplit('/',1)[1])}" download>{'<img loading="lazy" src="'+b+e(x['url'].rsplit('/',1)[1])+'" alt="'+e(x['alt'])+'">' if not x['url'].endswith('.mp4') else ''}<span>{x['order']}. {e(x['url'].rsplit('/',1)[1])} 받기</span></a></li>''' for x in p['media'])
        ex=''.join(f'''<li><a href="{b}{e(x['url'].rsplit('/',1)[1])}">{e(x['about'])}</a></li>''' for x in p['extra'])
        return f'''<article id="{p['id']}" data-status="{p['status']}"><h2>{e(p['title'])}</h2>
<p class="st {p['status']}">상태: {p['status']} ({ST[p['status']]})</p>{'<p>이유: '+e(p['status_reason'])+'</p>' if p['status_reason'] else ''}
<p>{KIND[p['type']]}, 파일 {len(p['media'])}개</p>
<p class="go"><a href="{b}request.md">요청 읽기 (request.md)</a> <a href="{b}bundle.zip" download>묶음 전체 받기 (bundle.zip)</a> <a href="{b}caption.txt">캡션 (caption.txt)</a></p>
<h3>파일, 올리는 순서대로</h3><ol>{li}</ol>{'<h3>추가 문서</h3><ul>'+ex+'</ul>' if ex else ''}
<h3>캡션</h3><pre>{e(p['caption'])}</pre></article>'''
    def tcard(t): return f'''<article id="task-{t['id']}" data-status="{t['status']}"><h2>작업 요청: {e(t['title'])}</h2><p class="st {t['status']}">상태: {t['status']} ({TS[t['status']]})</p><p>{e(t['summary'])}</p><p class="go"><a href="tasks/{t['id']}/request.md">요청 읽기 (request.md)</a></p><pre>{e(t['body'])}</pre></article>'''
    (D/'index.html').write_text(f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>게시물 전달함: {e(NAME)}</title><link rel="alternate" type="application/json" href="posts.json"><link rel="alternate" type="text/plain" href="llms.txt">
<style>{CSS}</style></head><body>
<h1>{e(NAME)}</h1><p>게시물 전달함의 {SEC} 자리입니다. 사용자가 이 자리에 쓰라고 알려 준 계정 하나에만 씁니다.</p>
<h3>규칙</h3><ol>{''.join('<li>'+e(r)+'</li>' for r in RULES)}</ol>
<p>목록 파일: <a href="posts.json">posts.json</a>, <a href="llms.txt">llms.txt</a></p>
<main>{''.join(map(tcard,tasks))}{''.join(map(card,posts))}{'' if posts else '<p>아직 게시물이 없습니다.</p>'}</main></body></html>''')
    print(f'[{SEC}] 게시물 {len(posts)}개, 작업 요청 {len(tasks)}개',*(f"{p['id']} {p['status']} {len(p['media'])}" for p in posts),sep='\n')

def build_root(secs):
    e=html.escape
    rows=[(d.name,json.loads((d/'section.json').read_text())['title']) for d in secs]
    G=['이 사이트에는 자리가 여러 개 있고, 자리 하나는 인스타그램 계정 하나에만 씁니다.',
     '사용자가 알려 준 자리의 목록만 엽니다. 다른 자리의 작업 요청과 게시물은 보거나 쓰지 않습니다.',
     '어느 자리인지, 어느 계정인지 듣지 못했으면 아무것도 하지 말고 사용자에게 물어봅니다. 내용을 보고 짐작하지 않습니다.',
     '한 자리의 게시물을 다른 자리의 계정에 올리지 않습니다.']
    (R/'posts.json').write_text(json.dumps(dict(rules=G,sections=[dict(id=i,title=n,page_url=f'{BASE}{i}/',guide_url=f'{BASE}{i}/llms.txt',list_url=f'{BASE}{i}/posts.json') for i,n in rows]),ensure_ascii=False,indent=1))
    md=['# 게시물 전달함','','사용자가 맡긴 작업 요청과 게시물 자료를 자리별로 나눠 둔 사이트입니다.','','## 먼저 확인할 것']+[f'{n}. {r}' for n,r in enumerate(G,1)]+['','## 자리']+[x for i,n in rows for x in (f'- {i} ({n})',f'  - 안내: {BASE}{i}/llms.txt',f'  - 목록(JSON): {BASE}{i}/posts.json')]
    (R/'llms.txt').write_text('\n'.join(md)+'\n')
    (R/'robots.txt').write_text('User-agent: *\nAllow: /\n'); (R/'.nojekyll').write_text('')
    (R/'index.html').write_text(f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>게시물 전달함</title><link rel="alternate" type="application/json" href="posts.json"><link rel="alternate" type="text/plain" href="llms.txt">
<style>{CSS}</style></head><body>
<h1>게시물 전달함</h1><p>사용자가 맡긴 작업 요청과 게시물 자료를 자리별로 나눠 둔 사이트입니다.</p>
<h3>먼저 확인할 것</h3><ol>{''.join('<li>'+e(r)+'</li>' for r in G)}</ol>
<main>{''.join(f'<article id="{i}"><h2>{e(n)}</h2><p class="go"><a href="{i}/">{i} 자리 열기</a> <a href="{i}/llms.txt">안내 (llms.txt)</a> <a href="{i}/posts.json">목록 (posts.json)</a></p></article>' for i,n in rows)}</main></body></html>''')

if __name__=='__main__':
    secs=sorted((p.parent for p in R.glob('*/section.json')),key=lambda d:(json.loads((d/'section.json').read_text())['order'],d.name))
    want=sys.argv[1:]; names=[d.name for d in secs]
    for w in want: assert w in names, f'{w}: 없는 자리. 있는 자리: {names}'
    for d in secs:
        if not want or d.name in want: build(d)
    if not want: build_root(secs)
