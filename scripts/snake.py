"""Draws a snake game over the public GitHub contribution graph. No packages needed."""
import re
import sys
import urllib.request
from collections import deque

USER = 'Heiliger4'
out = 'assets/snake.svg'

req = urllib.request.Request(f'https://github.com/users/{USER}/contributions', headers={'User-Agent': 'Mozilla/5.0'})
page = urllib.request.urlopen(req, timeout=30).read().decode()
G = {}
for tag in re.findall(r'<td[^>]*data-level="[^>]*>', page):
    pos = re.search(r'contribution-day-component-(\d)-(\d+)', tag)
    level = re.search(r'data-level="(\d)"', tag)
    if pos and level:
        G[(int(pos[2]), int(pos[1]))] = int(level[1])
if len(G) < 300 or not any(G.values()):
    sys.exit(f'Could not read the graph ({len(G)} days found), keeping the old picture')
N = max(c for c, _ in G) + 1

food={k for k,v in G.items() if v}; total=len(food)
MAX=16; GROW=max(1,total//(MAX-4))
path=[(-2,3)]; eaten={}
def route(blocked):
    s=path[-1]; prev={s:None}; q=deque([s])
    while q:
        u=q.popleft()
        if u in food:
            p=[]
            while u!=s: p.append(u); u=prev[u]
            return p[::-1]
        for dx,dy in((1,0),(0,1),(0,-1),(-1,0)):
            v=(u[0]+dx,u[1]+dy)
            if v not in prev and v not in blocked and (-1<=v[0]<=N and -1<=v[1]<=7): prev[v]=u; q.append(v)
crossed=0
while food:
    L=min(MAX,4+len(eaten)//GROW); p=route(set(path[-L:-1]))
    if p is None: crossed+=1; p=route(set())
    for u in p:
        path.append(u)
        if u in food: food.discard(u); eaten[u]=len(path)-1
x,y=path[-1]
while x<N+2: x+=1; path.append((x,y))
path+=[path[-1]]*(MAX+10)
n=len(path)-1; dt=.085; T=n*dt
S=15; X0=20; Y0=40; W=X0*2+N*S-3; H=Y0+7*S+18
pc=lambda i:f'{100*i/n:.3f}'.rstrip('0').rstrip('.')
kf=[]
for i,(a,b) in enumerate(path):
    if 0<i<n:
        p,q=path[i-1],path[i+1]
        if (a-p[0],b-p[1])==(q[0]-a,q[1]-b): continue
    kf.append(f'{pc(i)}%{{transform:translate({a*S}px,{b*S}px)}}')
COL={0:'#7d8590',1:'#0d7a3c',2:'#12a84f',3:'#1fd968',4:'#39ff88'}
css=[f'@keyframes m{{{"".join(kf)}}}.s{{animation:m {T:.2f}s linear infinite both}}.c,.g,.n{{animation-duration:{T:.2f}s;animation-iteration-count:infinite;animation-timing-function:linear;animation-fill-mode:both;animation-delay:0s}}']
order=sorted(eaten,key=eaten.get); body=[]
for (c,r),l in G.items():
    a=f'x="{X0+c*S}" y="{Y0+r*S}" width="12" height="12" rx="2"'
    body.append(f'<rect {a} fill="#7d8590" fill-opacity=".18"/>')
    if l:
        t=eaten[(c,r)]; k=f'c{t}'
        css.append(f'@keyframes {k}{{0%,{pc(t-.3)}%{{opacity:1}}{pc(t)}%,98.5%{{opacity:0}}100%{{opacity:1}}}}')
        body.append(f'<rect class="c" {a} fill="{COL[l]}" style="animation-name:{k}"/>')
seg=[]
for i in range(MAX-1,-1,-1):
    sz=14 if i==0 else 12.5-i*.28; o=(12-sz)/2
    inner=f'<rect x="{X0+o:.2f}" y="{Y0+o:.2f}" width="{sz:.2f}" height="{sz:.2f}" rx="{4 if i==0 else 3}" fill="{"#c8ffdc" if i==0 else "#39ff88"}" stroke="#04200f" stroke-width="1"/>'
    if i==0: inner+=f'<circle cx="{X0+3.6}" cy="{Y0+6}" r="1.5" fill="#04200f"/><circle cx="{X0+8.4}" cy="{Y0+6}" r="1.5" fill="#04200f"/>'
    if i>=4:
        t=eaten[order[min(total-1,(i-3)*GROW-1)]]; css.append(f'@keyframes g{i}{{0%,{pc(t)}%{{opacity:0}}{pc(t+1)}%,100%{{opacity:1}}}}'); inner=f'<g class="g" style="animation-name:g{i}">{inner}</g>'
    seg.append(f'<g class="s" style="animation-delay:{i*dt:.3f}s">{inner}</g>')
sk=['0%{transform:translateY(0)}']
for j,u in enumerate(order,1): sk.append(f'{pc(eaten[u])}%{{transform:translateY({-20*j}px)}}')
css.append('@keyframes sc{'+''.join(sk)+'}.n{animation-name:sc;animation-timing-function:step-end}')
F='font-family="ui-monospace,Menlo,Consolas,monospace" font-size="13" font-weight="700" letter-spacing="1"'
hud=f'<text x="{X0}" y="22" {F} fill="#1aa352">SNAKE</text><text x="{W-X0-34}" y="22" {F} text-anchor="end" fill="#1aa352">DAYS EATEN</text><svg x="{W-X0-32}" y="8" width="40" height="20"><g class="n">'+''.join(f'<text x="32" y="{14+20*j}" text-anchor="end" {F} fill="#1aa352">{j:03d}</text>' for j in range(total+1))+'</g></svg>'
css.append('@media(prefers-reduced-motion:reduce){*{animation:none!important}.s{display:none}}')
open(out,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><title>A green snake eating every active day on the contribution graph</title><style>{"".join(css)}</style>{hud}<rect x="{X0-9}" y="{Y0-9}" width="{N*S+15}" height="{7*S+15}" rx="6" fill="none" stroke="#1aa352" stroke-opacity=".55" stroke-width="1.5"/>{"".join(body)}{"".join(seg)}</svg>')
print('days',total,'steps',n,'loop %.0fs'%T,'self-crossings',crossed,'grow every',GROW)
