<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>META V5 · 后轴轨迹与踏板回击</title>
<style>
*{box-sizing:border-box}body{background:#f2f3f5;color:#191e26;margin:0;font:15px/1.6 -apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif;font-variant-numeric:tabular-nums}
main{max-width:1180px;padding:3%;margin:auto}header,section,.bar,.v,footer,.keys{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
a{color:#654aae;font-weight:600;text-decoration:none}h1{font-size:28px;letter-spacing:-.8px;margin:0}h1 i{font-weight:900}small,p,footer{color:#596370}small{font-size:13px}p{margin:8px 0}
.bar,article{background:white;border:1px solid #e2e5e9;border-radius:17px;padding:20px}
.bar{margin:20px 0}input{flex:1;accent-color:#654aae;min-width:125px}button{border:1px solid #d4d8de;border-radius:8px;background:white;color:inherit;cursor:pointer;padding:7px 12px}
strong{font-size:21px;min-width:85px}section{align-items:stretch}article{flex:1;min-width:300px}article+article{flex:1.67}
h2{margin:0;font-size:19px}svg{width:100%;display:block;margin:12px auto;overflow:visible}svg text{font-size:13px;fill:#56616c}
.keys{display:grid;grid-template-columns:1fr 1fr;margin-top:10px;gap:6px 15px}.v{gap:4px;font-size:14px}.v b{font-size:18px}.v span{flex:auto}
em{width:14px;border-top:3px solid;display:inline-block;margin-right:5px}.keys div:nth-child(n+3) em{border-top-style:dashed}
footer{margin:15px 4px;font-size:13px}label{font-weight:600}#travel{color:#654aae}nav a{margin-right:12px}
@media(max-width:760px){main{padding:14px}section{display:block}article{margin:12px 0;padding:14px}h1{font-size:24px}.bar{padding:12px;gap:8px}input{order:5;flex-basis:100%}.v,.keys{font-size:12px}.v b{font-size:14px}.keys{gap:6px}button{font-size:11px;padding:6px}svg text{font-size:16px}}
</style>
<main><header><h1><i>COMMENCAL META V5</i>　后轴轨迹与踏板回击</h1><nav><a href="https://khakhasshi.github.io/MTB-Lab/#metav5">原车 3D ↗</a><a href="https://khakhasshi.github.io/MTB-Lab/#metav5-idler">导轮版 3D ↗</a></nav></header>
<p>VCS 双短连杆　 /　32T × 28T　 /　170 mm 曲柄　 /　主车架固定，按 1 mm 间隔采样</p>
<div class="bar"><label for="z">后轮上移</label><strong id="travel"></strong><input type="range" id="z" min="0" max="150" value="150">
<button onclick="show(0)">伸展</button><button onclick="show(45)">约 30% 下沉</button><button onclick="show(150)">满行程</button></div>
<section><article><h2>后轴水平位移</h2><small>向右为车头方向，横轴放大显示</small><svg id="axle" viewBox="0 0 360 288"></svg>
<div class="v">水平位移<b id="x"></b></div><div class="v">后胆压缩<b id="shock"></b></div></article>
<article><h2>曲柄反转角</h2><small>正值为回击，负值为前转。实线为定轮，虚线为锁刹。</small><svg id="kick" viewBox="0 0 600 288"></svg><div class="keys"></div></article></section>
<footer>定轮固定后轮相对主架的角度。锁刹固定碟片相对卡钳的角度。两者都假设传动双向刚性啮合，实际单向塔基可超越。<br>小导轮版保留后刹及后轴轨迹，锁刹回弹时可能反向带动曲柄。数据来自照片重建模型，仅作运动学对照。</footer>
</main>
<script>
const D=__DATA__, el=id=>document.getElementById(id),colors=['#7951ba','#08725e','#7951ba','#08725e'];
function chart(id,width,x0,x1,y0,y1,xs,ys,names,series){
 const X=x=>46+(width-72)*(x-x0)/(x1-x0), Y=y=>244-211*(y-y0)/(y1-y0);
 let s='<text x="8" y="16">'+names[1]+'</text><text x="'+(width-21)+'" y="285" text-anchor="end">'+names[0]+'</text>';
 for(let i=x0;i<=x1;i+=xs)s+='<path stroke="#e1e5e9" d="M'+X(i)+' 33V244"/><text x="'+X(i)+'" y="262" text-anchor="middle">'+i+'</text>';
 for(let i=y0;i<=y1;i+=ys)s+='<path stroke="'+(i?'#e1e5e9':'#7e8996')+'" d="M46 '+Y(i)+'H'+X(x1)+'"/><text x="35" y="'+(Y(i)+4)+'" text-anchor="end">'+i+'</text>';
 const lines=series.map(fn=>D.map((r,i)=>{let [x,y]=fn(r,i);return [X(x),Y(y)]}));
 lines.forEach((l,k)=>s+='<polyline fill="none" stroke-width="3" stroke="'+colors[k]+'" stroke-dasharray="'+(k>1?'7 5':'none')+'" points="'+l.join(' ')+'"/>');
 return i=>{el(id).innerHTML=s+lines.map((l,k)=>'<circle cx="'+l[i][0]+'" cy="'+l[i][1]+'" r="5" stroke="white" stroke-width="2" fill="'+colors[k]+'"/>').join('')};
}
const A=chart('axle',360,-4,16,0,150,4,30,['水平位移 mm','上移 mm'],[(r,i)=>[r[0],i]]);
const K=chart('kick',600,0,150,-12,24,30,6,['后轮上移 mm','角度 °'],[2,3,4,5].map(k=>(r,i)=>[i,r[k]]));
function show(i){
 const r=D[i];el('z').value=i;el('travel').textContent=i+' mm';el('x').textContent=r[0].toFixed(2)+' mm';el('shock').textContent=r[1].toFixed(2)+' mm';
 document.querySelector('.keys').innerHTML=['原车定轮','导轮定轮','原车锁刹','导轮锁刹'].map((n,k)=>'<div class="v"><em style="color:'+colors[k]+'"></em><span>'+n+'</span><b>'+r[2+k].toFixed(2)+'°</b></div>').join('');
 A(i);K(i)
}
el('z').oninput=e=>show(+e.target.value);show(150)
</script></html>
