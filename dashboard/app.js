'use strict';
const $=id=>document.getElementById(id);
const fmt=(v,n=0)=>v.toLocaleString('en-IN',{minimumFractionDigits:n,maximumFractionDigits:n});
const money=(v,n=2)=>(v<0?'−':'')+'₹'+fmt(Math.abs(v),n);
const pct=v=>fmt(v,2)+'%';
const short=v=>Math.abs(v)>=1e7?money(v/1e7)+' Cr':Math.abs(v)>=1e5?money(v/1e5)+' L':money(v,0);
const tone=v=>v<0?'loss':'gain';
const markets=Object.keys(DATA.stores).sort();
const dates=['28 Sep','5 Oct','12 Oct','19 Oct','26 Oct','2 Nov','9 Nov','16 Nov'];
const options={orders:'Orders',gmv:'GMV',aov:'AOV',margin:'CM / order',repeat:'Repeat rate',sla:'On-time %'};
let store='All', csv=[];
function slice(city='All',band='All',wk=0,arm='All',outlet='All'){
  const a=DATA.cube[[city,outlet,band,wk,arm].join('|')];
  if(!a)return null;
  const x=Object.fromEntries(DATA.fields.map((k,i)=>[k,a[i]]));
  return {...x,net:x.gmv-x.refunds,aov:x.gmv/x.orders,margin:x.cm/x.orders,
    repeat:100*x.repeats/x.buyers,sla:100*x.ontime/x.orders,refund:100*x.refunds/x.gmv};
}
function metric(name,val,sub,color=''){
  return `<div class="metric"><span>${name}</span><b class="${color}">${val}</b><small>${sub}</small></div>`;
}
function table(head,rows){
  return '<table><thead><tr>'+head.map(t=>'<th>'+t+'</th>').join('')+'</tr></thead><tbody>'+
    rows.map(r=>'<tr>'+r.map(c=>'<td>'+c+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
}
function chart(vals,format,selected=0,interactive=true){
  const hi=Math.max(0,...vals),lo=Math.min(0,...vals),span=hi-lo||1;
  const zero=49+131*(-lo)/span;
  const tag=interactive?'button':'div';
  return '<div class="chart">'+vals.map((v,i)=>{
    const h=131*Math.abs(v)/span, bottom=v<0?zero-h:zero;
    return `<${tag} class="bar ${+selected===i+1?'active':''}" data-w="${i+1}" title="Week ${i+1} · ${dates[i]} · ${format(v)}"><i class="${v<0?'down':''}" style="bottom:${bottom}px;height:${h}px"></i><strong style="bottom:${v<0?bottom-21:bottom+h+4}px">${format(v)}</strong><span>W${i+1}</span></${tag}>`;
  }).join('')+'</div>';
}
function draw(){
  const [c,b,w,a]=['city','band','week','arm'].map(k=>$(k).value);
  if(!slice(c,b,w,a,store)) store='All';
  const x=slice(c,b,w,a,store);
  $('storeChip').innerHTML=store==='All'?'':`<button class="ghost" id="clearStore">Store ${store} ×</button>`;
  if($('clearStore'))$('clearStore').onclick=()=>{store='All';draw()};
  $('kpis').innerHTML=[
    metric('Orders',fmt(x.orders),fmt(x.buyers)+' buyers'),
    metric('Gross GMV',short(x.gmv),short(x.net)+' net'),
    metric('AOV',money(x.aov),'Before discounts'),
    metric('CM / order',money(x.margin),short(x.cm)+' total',tone(x.cm)),
    metric('Repeat rate',pct(x.repeat),fmt(x.repeats)+' repeat buyers'),
    metric('On time',pct(x.sla),fmt(x.ontime)+' on time')
  ].join('');
  const key=$('metric').value,vs=dates.map((_,i)=>slice(c,b,i+1,a,store)?.[key]??0);
  const format=key==='orders'?v=>fmt(v):key==='gmv'?short:['repeat','sla'].includes(key)?v=>fmt(v,1)+'%':v=>money(v,1);
  $('trend').innerHTML=chart(vs,format,w);
  $('trendNote').textContent=+w?'Week '+w+' selected. Click again to restore all weeks.':'Select a week to filter the other panels.';
  $('trend').querySelectorAll('button').forEach(el=>el.onclick=()=>{$('week').value=w===el.dataset.w?'0':el.dataset.w;draw()});
  const isCity=c==='All';
  const rows=(isCity?markets:DATA.stores[c]).map(name=>[name,isCity?slice(name,b,w,a):slice(c,b,w,a,name)]).filter(r=>r[1]).sort((p,q)=>q[1].margin-p[1].margin);
  const min=Math.min(...rows.map(r=>r[1].margin),0),max=Math.max(...rows.map(r=>r[1].margin),0),span=max-min||1;
  $('areasTitle').textContent='CM per order by '+(isCity?'city':'store');
  $('back').hidden=isCity;
  $('explore').textContent=isCity?'Select a city to see its stores.':store==='All'?'Select a store to focus its metrics.':'Bars show sibling stores for comparison.';
  $('areas').innerHTML=rows.map(([name,r])=>`<button class="row" data-name="${name}"><span>${name}</span><div class="track"><i style="left:${100*(Math.min(0,r.margin)-min)/span}%;width:${Math.abs(r.margin)*100/span}%" class="${r.margin<0?'minus':''}"></i><em style="left:${-min*100/span}%"></em></div><b class="${tone(r.cm)}">${money(r.margin)}</b></button>`).join('');
  $('total').textContent='Total contribution  '+money(x.cm);
  const bridge=[['Net revenue',x.revenue],['Rider',-x.rider],['Packaging',-x.pack],['Store shift',-x.overhead],['Contribution',x.cm]];
  $('bridge').innerHTML=bridge.map(([title,v],i)=>`<div class="step"><span class="note">${title}</span><b class="${i===4?tone(v):''}">${money(v/x.orders)}</b></div>`).join('');
  $('bridgeNote').textContent=`Net revenue = 22% × (${money(x.aov)} basket − ${money(x.discounts/x.orders)} discount) + ${money(x.fees/x.orders)} delivery fee. Refunds are ${pct(x.refund)} of GMV.`;
  const head=[isCity?'City':'Store','Orders','GMV','AOV','CM / order','Total CM','Repeat','On time','Refund rate'];
  $('detailTitle').textContent=isCity?'City detail':c+' · Store detail';
  $('details').innerHTML=table(head,rows.map(([name,r])=>[`<button class="link" data-name="${name}">${name}</button>`,fmt(r.orders),money(r.gmv),money(r.aov),money(r.margin),money(r.cm),pct(r.repeat),pct(r.sla),pct(r.refund)]));
  csv=[[...head,'Band','Week','Assignment'],...rows.map(([k,r])=>[k,r.orders,...[r.gmv,r.aov,r.margin,r.cm,r.repeat,r.sla,r.refund].map(v=>v.toFixed(4)),b,+w||'All',a])];
  document.querySelectorAll('[data-name]').forEach(el=>el.onclick=()=>{
    if(isCity){$('city').value=el.dataset.name;store='All'}else store=el.dataset.name;
    draw();$('overview').scrollIntoView({block:'start'});
  });
}
function trial(){
  const e=DATA.experiment, weeks=DATA.weekly;
  const t=table(['Outcome','Control','Free','Free − control','95% CI','p-value'],e.map((r,i)=>{
    const n=i===0||i>=8?4:2;
    return [r.metric,fmt(r.control,n),fmt(r.free,n),fmt(r.delta,n),fmt(r.low,n)+' to '+fmt(r.high,n),r.p<.001?'&lt;0.001':fmt(r.p,3)]
  }));
  $('trialBody').innerHTML=`<div class="metrics">${metric('Orders per assigned user',pct(e[0].lift_pct)+' lift','95% CI '+pct(e[0].lift_lo)+' to '+pct(e[0].lift_hi),'gain')}${metric('Conversion gap','+'+fmt(e[1].delta,2)+' pp','CI spans zero')}${metric('Variable CM per assigned user',money(e[4].delta),'Free minus control','loss')}</div>
  <article><h2>Weekly lift in orders per assigned user</h2><div class="chartbox">${chart(weeks.map(r=>r.lift_pct),v=>fmt(v,2)+'%',0,false)}</div>
  <p>The initial gain faded. The difference between arms fell by 0.0222 orders per user per week from weeks 1–2 to weeks 7–8 (p &lt; 0.001). The final two weeks alone are inconclusive.</p></article>
  <article><h2>What changed over eight weeks?</h2><p>20,902 users were assigned the ₹25 fee and 21,098 were assigned free night delivery. The test includes zero-order users. Free delivery boosted frequency and reduced contribution before store costs.</p><div class="scroll">${t}</div>
  <p class="note">Two-sided customer-level tests and pointwise 95% intervals. Percentage metrics are reported on a 0–100 scale with differences in percentage points. Orders per buyer and repeat condition on purchase. Allocated CM depends on shared store costs. Use variable CM for the fee decision.</p>
  <p class="note">The split is consistent with 50/50 (p = 0.341). Pre-launch orders were similar. Treatment users signed up 2.95 days later on average. See the report for sensitivity checks.</p></article>`;
}
function plan(){
  const f=DATA.forecast,s=DATA.scenarios.filter(x=>x.arm==='control');
  $('planBody').innerHTML=`<article><h2>${fmt(f.reduce((a,b)=>a+b.orders,0))} night orders if the current offer continues</h2>
  <p>The last observed week gave the smallest average error across four rolling tests. This flat baseline is a staffing guide. Changing fees or closing stores would change demand.</p>
  <div class="scroll">${table(['Week starting','Low scenario','Expected orders','High scenario'],f.map(r=>[r.start,fmt(r.downside),fmt(r.orders),fmt(r.upside)]))}</div>
  <p class="note">The scenarios use the largest backtest miss multiplied by the square root of the forecast horizon. They are illustrative. Four holdouts cannot establish reliable coverage.</p></article>
  <article><h2>What if every customer paid ₹25?</h2><p>The table uses demand and order value from each city’s control arm scaled to all assignments. The same eight-week store budget applies. These are scenarios for the observed period.</p>
  <div class="scroll">${table(['City','Orders / shift','Break-even / shift','Total CM','95% sampling interval'],s.map(r=>[r.city,fmt(r.per_shift,1),fmt(r.break_even,1),money(r.projected_cm,0),money(r.low,0)+' to '+money(r.high,0)]))}</div>
  <p>Keep paid nights in Bengaluru. Test Mumbai for four weeks. In Gurugram and Hyderabad, confirm how much shift cost can be saved before pausing service.</p></article>`;
}
function respond(query){
  const q=query.toLowerCase().replace(/bangalore/g,'bengaluru').replace(/gurgaon/g,'gurugram').replace(/bombay/g,'mumbai');
  const id=q.match(/^q\s*(\d+)\b/);
  if(id){const r=DATA.answers[+id[1]-1];return r?r.question+'\n'+r.answer:'Choose Q1 through Q12.'}
  if(/forecast|predict/.test(q))return 'The unchanged-policy forecast is '+fmt(DATA.forecast[0].orders)+' night orders per week for the next four weeks after 22 November 2026.';
  const week=+(q.match(/\b(?:w|week)\s*(\d+)/)?.[1]||0);
  if(week>8)return 'Observed launch data covers weeks 1 through 8.';
  if(/lift|experiment|conversion/.test(q)){
    const r=week?DATA.weekly[week-1]:DATA.experiment[0];
    if(/conversion/.test(q))return 'All eight weeks, all cities. Night conversion was 21.53% free vs 21.18% control. The difference is inconclusive (p = 0.377).';
    return (week?'Week '+week:'Eight weeks')+', all cities. The night order lift per assigned user was '+pct(r.lift_pct)+' (95% CI '+pct(r.lift_lo)+' to '+pct(r.lift_hi)+').';
  }
  const test=[[/repeat/,'repeat'],[/on.?time|sla/,'sla'],[/refund/,'refund'],[/net gmv/,'net'],[/gmv/,'gmv'],[/aov|average order/,'aov'],[/total (?:margin|cm|contribution)|loss|profit/,'cm'],[/margin|contribution|cm\b/,'margin'],[/buyers|customers/,'buyers'],[/orders?|deliveries/,'orders']];
  const key=test.find(t=>t[0].test(q))?.[1];
  if(!key)return 'Try a metric such as AOV, night repeat rate, on-time %, GMV or total margin. You can also ask about the forecast or fee lift.';
  const names=markets.filter(c=>q.includes(c.toLowerCase()));
  const cities=names.length?names:/cities|city|rank|worst|best|highest|lowest/.test(q)?markets:['All'];
  const bands=[...(/night/.test(q)?['Night']:[]),...(/\bday/.test(q)?['Day']:[])];
  const arms=[...(/control|paid/.test(q)?['control']:[]),...(/free/.test(q)?['free_delivery']:[])];
  const results=[];
  for(const c of cities)for(const b of bands.length?bands:['All'])for(const a of arms.length?arms:['All']){
    const v=slice(c,b,week,a)?.[key];
    if(v!=null)results.push({name:[c==='All'?'All cities':c,b==='All'?'all hours':b,a==='All'?'both groups':a.replace('_',' ')].join(' · '),v});
  }
  results.sort((a,b)=>(/lowest|worst|least/.test(q)?-1:1)*(b.v-a.v));
  const lab=options[key]||{net:'Net GMV',cm:'Total CM',refund:'Refund rate',buyers:'Buyers'}[key];
  const f=['repeat','sla','refund'].includes(key)?pct:['orders','buyers'].includes(key)?v=>fmt(v):money;
  return lab+' · '+(week?'week '+week:'all 8 weeks')+'\n'+results.map(x=>x.name+'  '+f(x.v)).join('\n');
}
function send(q){
  if(!q.trim())return;
  for(const [i,text] of [q,respond(q)].entries()){
    const el=document.createElement('div');el.className=i?'bubble':'bubble me';el.textContent=text;$('thread').append(el);
  }
  $('thread').scrollTop=$('thread').scrollHeight;$('question').value='';
}
function start(){
  markets.forEach(c=>$('city').add(new Option(c,c)));
  dates.forEach((d,i)=>$('week').add(new Option('W'+(i+1)+' · '+d,i+1)));
  Object.entries(options).forEach(([v,t])=>$('metric').add(new Option(t,v)));
  document.querySelectorAll('select').forEach(el=>el.onchange=()=>{if(el.id==='city'||el.id==='band')store='All';draw()});
  $('reset').onclick=()=>{document.querySelectorAll('select').forEach(el=>el.selectedIndex=0);store='All';draw()};
  $('back').onclick=()=>{$('city').value='All';store='All';draw()};
  $('export').onclick=()=>{
    const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv.map(r=>r.join(',')).join('\r\n')],{type:'text/csv'}));a.download='zippto-detail.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  };
  document.querySelectorAll('nav button').forEach(el=>el.onclick=()=>{
    document.querySelectorAll('nav button').forEach(n=>n.classList.toggle('active',n===el));
    document.querySelectorAll('main section').forEach(s=>s.hidden=s.id!==el.dataset.page);
  });
  $('chat').onsubmit=e=>{e.preventDefault();send($('question').value)};
  for(const q of ['Which city has the lowest night margin?','Compare day and night AOV','Free vs control night orders in Mumbai week 2','What was the lift?','Q8']){
    const btn=document.createElement('button');btn.className='ghost';btn.textContent=q;btn.onclick=()=>send(q);$('examples').append(btn);
  }
  draw();trial();plan();
}
if(typeof document!=='undefined')start();
