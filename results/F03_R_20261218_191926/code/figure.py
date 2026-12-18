from pathlib import Path as P
import csv,json,sys
O=P(sys.argv[1])
def read(n):return list(csv.DictReader((O/n).open()))
data=[]
for r in read('all_k.csv'):
 if r['pr']!='PR-1012':continue
 u,=[s for s in read('ties_by_k.csv') if s['pr']=='1012' and s['metric']==r['metric'] and s['k_or_fixed_witness']==r['k']]
 data.append([r['metric'],int(r['k']),*map(float,[r['low_decimal'],r['high_decimal'],u['lo'],u['hi']])])
(O/'PR1012.html').write_text('''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FAULTBOUND · PR-1012</title><style>
body{background:#f6f6f2;color:#142939;font:17px/1.5 system-ui;max-width:1000px;margin:3% auto;padding:0 16px}header{color:#14625c;font-weight:bold;letter-spacing:1px;font-size:14px}h1{font-size:clamp(26px,4vw,40px);line-height:1.2;margin:.5em 0}section{background:white;border:1px solid #d8ddde;border-radius:12px;padding:18px}button{color:#123647;background:white;border:1px solid #567788;border-radius:6px;padding:7px 15px;font:inherit;cursor:pointer}button[aria-pressed=true]{background:#113e50;color:white}svg{width:100%;font:15px system-ui}input{width:100%;accent-color:#185e62}small{color:#516775}#read{font-variant-numeric:tabular-nums}strong{color:#a13f18}.legend{font-size:15px}#canvas{overflow:auto}svg{min-width:600px}</style>
<header>FAULTBOUND &nbsp; / &nbsp; F03-R &nbsp; / &nbsp; ACTIVEMQ PR-1012</header>
<h1 id="title"></h1>
<p>Chênh lệch QTF − ML_fall fit lại. Giá trị dương nghiêng về QTF. Mỗi cột biểu diễn hai cực trị trên cùng tập phân hoạch có k nhóm.</p>
<section><button onclick="draw('APFDc')" id="APFDc">APFDc</button> <button id="APFD" onclick="draw('APFD')">APFD</button>
<p class="legend">━ <b>Thứ tự đã lưu</b>　 <span style="color:#647e97">▉ Mọi cách phá hòa</span>　<strong>Cam · có thể đảo ≥ 0,02 ở thứ tự đã lưu</strong></p>
<div id="canvas"><svg role="img" aria-label="Cận theo số nhóm lỗi" viewBox="0 0 920 410"></svg></div>
<label for="k">Chọn số nhóm lỗi k</label><input type="range" min="1" max="18" step="1" value="2" id="k" oninput="draw(metric)">
<div aria-live="polite" id="read"></div></section>
<p id="note"></p><small>F03-A local · build 1 · single · seed_0 · d_nofilter · 874 lớp, 18 fail. Các cận mô tả khả năng theo mô hình. Chưa quan sát ánh xạ fault thật. Các giá trị giữa hai cận có thể không đạt được.</small>
<script>
const data=DATA;let metric;const get=id=>document.getElementById(id);
function draw(m){
metric=m; const cost=m==='APFDc',k=+get('k').value,x=i=>45+i*46,y=v=>cost?322-v*380:148-v*350;
for(const id of ['APFDc','APFD'])get(id).setAttribute('aria-pressed',id===m);
get('title').textContent=cost?'QTF có thể thua khi có 2 hoặc 3 nhóm lỗi':'Thứ tự đã lưu cho phép đảo chiều từ 2 đến 9 nhóm lỗi';
let s='<rect x="'+(x(k)-20)+'" y="15" width="40" height="369" rx="6" fill="#f7efdc"/>';
for(const a of (cost?[-.1,0,.2,.4,.6,.8]:[-.6,-.4,-.2,0,.2]))s+='<line x1="60" x2="902" y1="'+y(a)+'" y2="'+y(a)+'" stroke="'+(a?'#dce3e3':'#213448')+'"/><text x="50" text-anchor="end" y="'+(y(a)+5)+'">'+a.toFixed(1)+'</text>';
for(const [id,i,l,h,L,H] of data.filter(d=>d[0]===m)){
let color=(cost?l<=-.02:h>=.02)?'#b4491f':'#126258';
for(const [u,v,w,c] of [[L,H,17,'#c3d3e2'],[l,h,6,color]])s+='<line stroke-linecap="round" stroke="'+c+'" stroke-width="'+w+'" x1="'+x(i)+'" x2="'+x(i)+'" y1="'+y(u)+'" y2="'+y(v)+'"/>';
s+='<text text-anchor="middle" x="'+x(i)+'" y="403">'+i+'</text>';
if(i===k)get('read').textContent='k = '+k+' · Đã lưu ['+l.toFixed(6)+', '+h.toFixed(6)+'] · Phá hòa ['+L.toFixed(6)+', '+H.toFixed(6)+']';
}document.querySelector('svg').innerHTML=s;
get('note').textContent=cost?'Nếu lớp BrokerQueueNetworkWithDisconnectTest chung fault với bất kỳ lớp fail nào khác, QTF luôn hơn ít nhất 0,05617 điểm ở mọi cách phá hòa.':'Khi xét cả cách phá hòa, mức đảo 0,02 còn có thể đạt được tại k = 10. APFD dùng hạng, bỏ qua thời lượng.';
}draw('APFDc')</script></html>'''.replace('DATA',json.dumps(data)),encoding='utf8')
