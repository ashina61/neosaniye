const CUES = __BOUNDS__;
const VO = __VOICE__;
const NS_SPEECH = __CAPTIONS__;
const CAPTIONS = null;
const CAPTION_STYLE = {role:'display',accentRole:'display',size:.06,ink:PALETTE.ink,hi:PALETTE.ink,accent:PALETTE.accent,punch:0};
const NS_DRAWS=[hook,map,oil,gas,news,shipping,pipes,world];
const SCENES=NS_DRAWS.map((draw,i)=>({from:CUES[i],to:CUES[i+1],draw(g,k,t,S){g.save();draw(g,k,t,S);g.restore();nsCaption(g,t,S);},action:['Perspective tanker advances through water','Atlas reveals geography and changes scale','Countable oil units assemble into trade share mosaic','LNG tanker crosses depth layers','Dated news cards reveal','Deliveries move toward delays and cost buckets assemble','Alternate routes illuminate with limited capacity','Local shape morphs into connected world'][i],...(i===3?{in:{type:'wipe',dur:.28,dir:1}}:i===7?{in:{type:'dissolve',dur:.32}}:{}),amb:{kind:i===0||i===3?'water':'air',gain:.045}}));
const SFX=CUES.slice(0,-1).flatMap((a,i)=>[.12,.48,.78].map((q,j)=>({at:a+q*(CUES[i+1]-a),voice:(i===0||i===4||i===7?['whoosh','tick','hit']:['tick','foley','hit'])[j],kind:'tap',dur:j===0?.4:.15,gain:[.10,.09,.15][j],wet:.10})));
const ROOM={secs:.8,decay:3,tone:4800};
const ARRANGEMENT=[
 {section:'opening',from:0,to:CUES[2],parts:['atmosphere','pulse']},
 {section:'scale',from:CUES[2],to:CUES[4],parts:['atmosphere','pulse','detail']},
 {section:'tension',from:CUES[4],to:CUES[7],parts:['atmosphere','pulse']},
 {section:'resolution',from:CUES[7],to:DURATION,parts:['atmosphere','detail']}
];
function score(ctx,out){
 // Original continuous CineCode synthesis, sparse under dialogue; no external song.
 const progression=['Dm','Bb','F','Csus2'];
 for(let b=0;bar(b)<DURATION-.9;b++){
  const at=bar(b),len=Math.min(2.5,DURATION-at);if(len<.85)continue;
  pad(ctx,out,at,len,chord(progression[Math.floor(b/2)%4],3,{open:true}),.014);
 }
 for(const at of beats('pulse',60/BPM*2))if(at<DURATION-1.4)pluck(ctx,out,at,hz('D3'),.020);
 for(const at of beats('detail',60/BPM*4))if(at<DURATION-1.4)pluck(ctx,out,at,hz('A4'),.012);
}
const N={sea:'#093f51',deep:'#092a38',land:'#d7b477',land2:'#c98749',light:'#fff1d5',amber:'#ffb33d',teal:'#21c3ac',red:'#ef6556'};
function tx(g,s,x,y,z=42,c=N.light,a='center'){g.font='700 '+z+'px sans-serif';g.textAlign=a;g.textBaseline='middle';g.fillStyle=c;g.fillText(s,x,y,920);}
function box(g,x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h);}
function line(g,pts,c,w=5){g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.strokeStyle=c;g.lineWidth=w;g.lineJoin='round';g.lineCap='round';g.stroke();}
function nsPoly(g,p,c){g.beginPath();p.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fillStyle=c;g.fill();}
function nsCircle(g,x,y,r,c){g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fillStyle=c;g.fill();}
function setup(g,S,k,no,tag,heading,sub,variant=0){
 g.scale(S.W/1080,S.H/1920);
 const bg=g.createLinearGradient(0,0,1080,1920);bg.addColorStop(0,variant%2?'#162e32':'#092a38');bg.addColorStop(1,variant%2?'#573b2e':'#115262');g.fillStyle=bg;g.fillRect(0,0,1080,1920);
 for(let i=0;i<12;i++){let x=75+i*85;line(g,[[x,380],[x,1440]],'rgba(255,255,255,.035)',2);}
 tx(g,'NEOSANIYE   /   WORLD IN 60s',70,115,28,N.amber,'left');tx(g,tag,70,195,32,N.teal,'left');tx(g,heading,70,290,64,N.light,'left');if(sub)tx(g,sub,70,370,34,N.light,'left');
 box(g,70,1740,940,5,'#52727a');box(g,70,1740,940*(no+k)/8,5,N.teal);
}
function vessel(g,x,y,angle,scale=1){g.save();g.translate(x,y);g.rotate(angle);g.scale(scale,scale);nsPoly(g,[[-80,-25],[55,-25],[89,0],[55,25],[-80,25],[-94,0]],N.light);box(g,-65,-18,95,36,N.land2);for(let i=0;i<4;i++)box(g,-58+i*23,-12,16,24,N.amber);box(g,33,-19,22,38,N.teal);g.restore();}
function hook(g,k,t,S){
 // Native VIEW perspective, locked camera with a large independently moving tanker.
 const v=VIEW.of({x:2.5,y:4.0,z:8.6,tx:0,ty:0,tz:-1.2,fov:50},S);
 const sky=g.createLinearGradient(0,0,0,S.H);sky.addColorStop(0,'#132b3b');sky.addColorStop(.48,'#377482');sky.addColorStop(1,'#092c3a');g.fillStyle=sky;g.fillRect(0,0,S.W,S.H);
 v.poly(g,[[-12,0,6],[12,0,6],[12,0,-26],[-12,0,-26]],'#15576a');
 for(let j=0;j<24;j++){let z=5-j*1.3;let d=.12*Math.sin(t*2+j);v.line(g,[[-6,d,z],[6,d,z]],'rgba(142,215,214,.26)',Math.max(1,S.u*.002));}
 for(let side of [-1,1]){const x=side*3.5;v.poly(g,[[x,0,6],[x+side*8,0,6],[x+side*8,0,-25],[x,0,-25]],'#bf9863');v.poly(g,[[x,0,6],[x,0,-25],[x+side*.65,.6,-25],[x+side*.65,.6,6]],'#785d43');}
 const travel=1-Math.pow(1-k,2.2);
 const z=2.0-3.2*travel, dx=-2.1+4.2*travel;
 const shipPoly=(p,c)=>v.poly(g,p.map(([x,y,z])=>[dx+x*1.65,y*1.65,z]),c);
 const shipLine=(p,c,w)=>v.line(g,p.map(([x,y,z])=>[dx+x*1.65,y*1.65,z]),c,w);
 shipPoly([[-.68,0,z+1.6],[.68,0,z+1.6],[.68,0,z-1.4],[0,0,z-2.25],[-.68,0,z-1.4]],'#bd5d41');
 shipPoly([[-.68,.52,z+1.6],[-.68,0,z+1.6],[-.68,0,z-1.4],[0,0,z-2.25],[0,.52,z-2.25],[-.68,.52,z-1.4]],'#743c32');
 shipPoly([[-.68,.52,z+1.6],[.68,.52,z+1.6],[.68,.52,z-1.4],[0,.52,z-2.25],[-.68,.52,z-1.4]],'#d9c5a0');
 for(let i=0;i<3;i++){let a=z-.95+i*.65;shipPoly([[-.46,.58,a],[.46,.58,a],[.46,.58,a+.48],[-.46,.58,a+.48]],'#b17643');}
 shipPoly([[-.42,.58,z+.95],[.42,.58,z+.95],[.42,1.2,z+.95],[-.42,1.2,z+.95]],'#f7edd8');
 shipPoly([[-.42,1.2,z+.95],[.42,1.2,z+.95],[.42,1.2,z+1.48],[-.42,1.2,z+1.48]],'#fff4df');
 shipLine([[0,1.2,z+1.2],[0,1.7,z+1.2]],'#efe1bc',S.u*.004);
 for(let i=0;i<4;i++){let phase=(t*.85+i*.25)%1,w=.7+phase*.85,tail=phase*2.2;shipLine([[-w,0,z+2+tail],[0,0,z+1.65+tail],[w,0,z+2+tail]],`rgba(207,246,241,${.85*(1-phase)})`,S.u*.008);}
 g.save();g.translate(S.W/2,S.H/2);g.scale(S.u,S.u);
 text(g,S,'ONE NARROW PASSAGE',0,-.66,.075,'#fff1d5',1,null,{reveal:MOTION.at(t,0,.65),by:'word'});
 text(g,S,'STRAIT OF HORMUZ',0,.50,.047,'#ffb33d',1,null,{reveal:MOTION.at(t,.2,.8),by:'word'});g.restore();
}
function map(g,k,t,S){
 // A different editorial register from the dark tanker close-up: light atlas and broad geography.
 g.scale(S.W/1080,S.H/1920);box(g,0,0,1080,1920,'#f1e6cb');
 tx(g,'02 / GEOGRAPHY',70,150,34,N.deep,'left');tx(g,'WHERE IT IS',70,263,76,N.deep,'left');
 tx(g,'Schematic, not to scale',70,360,34,N.deep,'left');
 if(k<.52){
   const u=k/.52;
   // Overview: Persian Gulf opens eastward into the Gulf of Oman.
   g.save();g.beginPath();g.rect(75,455,930,1000);g.clip();box(g,75,455,930,1000,'#176879');
   g.translate(0,75*(1-u));g.scale(1,1);
   nsPoly(g,[[75,455],[1005,455],[1005,745],[840,790],[775,750],[700,825],[580,735],[445,715],[300,635],[75,635]],'#e8c18a');
   nsPoly(g,[[75,780],[200,805],[340,965],[410,1090],[580,1100],[710,940],[770,890],[825,1040],[1005,1190],[1005,1510],[75,1510]],'#c98c55');
   tx(g,'IRAN',560,565,66,N.deep);tx(g,'OMAN',820,1260,58,N.deep);
   box(g,100,840,380,70,N.deep);tx(g,'PERSIAN GULF',290,875,38,N.light);
   box(g,660,1100,325,64,N.deep);tx(g,'GULF OF OMAN',822,1132,32,N.light);
   let x=240+520*u,y=915-90*u;line(g,[[x-120,y],[x,y]],'#fff1d5',18);nsPoly(g,[[x,y],[x-40,y-27],[x-40,y+27]],N.light);
   g.restore();
 }else{
   const u=(k-.52)/.48;
   // Close-up uses a perpendicular diagram rather than recycling the opening composition.
   box(g,75,455,930,1000,'#176879');
   nsPoly(g,[[75,455],[465,455],[470,730],[395,870],[460,1080],[365,1455],[75,1455]],'#e8c18a');
   nsPoly(g,[[745,455],[1005,455],[1005,1455],[695,1455],[645,1160],[735,980],[640,800]],'#c98c55');
   // A moving widening field of flow arrows shows connectivity, not a navigational track.
   for(let i=0;i<3;i++){let y=600+680*((u*.88+i*.28)%1);let x=555+35*Math.sin(y*.008);line(g,[[x,y-100],[x,y]],N.light,20);nsPoly(g,[[x,y+40],[x-38,y-5],[x+38,y-5]],N.light);}
   box(g,105,720,250,70,N.deep);tx(g,'IRAN',230,755,47,N.light);
   box(g,740,1110,235,70,N.deep);tx(g,'OMAN',857,1145,45,N.light);
   box(g,325,930,430,90,N.deep);tx(g,'HORMUZ',540,975,56,N.light);
 }
 box(g,75,1740,930,5,'#c8bda8');box(g,75,1740,930*(1+k)/8,5,'#176879');
}
function oil(g,k,t,S){
 // Data physicalization: 15 countable oil units; then the exact 34 of 100 trade-share mosaic.
 g.scale(S.W/1080,S.H/1920);box(g,0,0,1080,1920,'#e8dfca');
 tx(g,'2025 / HISTORICAL BASELINE',540,155,32,N.deep);
 if(k<.54){
  const u=k/.54;tx(g,'15 MILLION',540,320,120,N.deep);tx(g,'BARRELS PER DAY',540,440,44,N.deep);
  const f=u*17;
  for(let i=0;i<15;i++){let q=EASE.out(clamp(f-i)),x=130+(i%5)*180,y=690+Math.floor(i/5)*235+100*(1-q);if(q<=0)continue;
   g.globalAlpha=q;g.fillStyle='rgba(52,38,25,.18)';g.beginPath();g.ellipse(x+70,y+159,78,21,0,0,Math.PI*2);g.fill();
   let grad=g.createLinearGradient(x,0,x+140,0);grad.addColorStop(0,'#805438');grad.addColorStop(.45,'#ce9a5f');grad.addColorStop(1,'#8c5e3d');g.fillStyle=grad;g.fillRect(x,y,140,136);
   g.beginPath();g.ellipse(x+70,y,70,22,0,0,Math.PI*2);g.fillStyle='#e2b67d';g.fill();g.strokeStyle='#674733';g.lineWidth=3;g.stroke();
   for(let j=1;j<=2;j++)line(g,[[x,y+j*43],[x+140,y+j*43]],'#805438',6);g.globalAlpha=1;
  }
  tx(g,'ONE BARREL ICON = 1 MILLION',540,1435,32,N.deep);
 }else{
  const u=(k-.54)/.46;tx(g,'34%',540,350,160,N.deep);tx(g,'OF GLOBAL CRUDE OIL TRADE',540,465,41,N.deep);
  for(let i=0;i<100;i++){let x=116+(i%10)*86,y=590+Math.floor(i/10)*76;const lit=i<34&&i<Math.ceil(u*45);box(g,x,y,69,59,lit?'#137d78':'#b6ad99');}
  box(g,113,1390,850,10,'#b6ad99');box(g,113,1390,850*.34*EASE.out(u),'#137d78');
  tx(g,'2025 BASELINE',540,1460,33,N.deep);
 }
 tx(g,'Source: IEA',540,1550,28,N.deep);
}
function gas(g,k,t,S){
 // Native 2.5D depth planes: an LNG ship passes the viewer, foreground waves move faster.
 const cam=CAM.base();CAM.dolly(cam,EASE.inOut(k),1.25,.94);CAM.truck(cam,EASE.inOut(k),-.14,.12);
 g.fillStyle='#153846';g.fillRect(0,0,S.W,S.H);
 plane(g,S,cam,.85,(p)=>{p.fillStyle='#315762';p.fillRect(-2,-2,4,4);for(let i=0;i<6;i++){let x=-1+i*.4; p.fillStyle='#b09a75';p.fillRect(x,-.25,.16,.36);p.beginPath();p.ellipse(x+.08,-.25,.08,.035,0,0,Math.PI*2);p.fill();}});
 plane(g,S,cam,0,(p)=>{p.save();p.translate(-.42+.84*k,.12);p.scale(.0056,.0056);nsPoly(p,[[-95,-20],[65,-20],[110,-8],[75,35],[-85,35]],'#e9d8b0');box(p,-78,3,152,26,'#8f4937');for(let i=0;i<3;i++){p.beginPath();p.arc(-51+i*43,-20,19,Math.PI,0);p.fillStyle='#d4e6e0';p.fill();}box(p,58,-56,29,39,'#f1e6cb');box(p,65,-62,6,11,'#efac51');p.restore();});
 plane(g,S,cam,-.26,(p)=>{for(let i=0;i<8;i++){let x=-1.2+((k*1.8+i*.34)%2.6);p.beginPath();p.moveTo(x,.30+i*.047);p.quadraticCurveTo(x+.12,.27+i*.047,x+.25,.30+i*.047);p.strokeStyle='rgba(130,212,212,.40)';p.lineWidth=.006;p.stroke();}});
 g.save();g.translate(S.W/2,S.H/2);g.scale(S.u,S.u);text(g,S,'LIQUEFIED NATURAL GAS',0,-.67,.061,N.light,1,null,{reveal:MOTION.at(k,0,.23),by:'word'});text(g,S,'QATAR',0,.50,.078,N.amber);text(g,S,'A MAJOR EXPORTER',0,.60,.040,N.light);g.restore();
}
function news(g,k,t,S){
 setup(g,S,k,4,'05 / 8 DECEMBER 2026','SHIPPING UNDER STRAIN','Reported developments, not live footage');
 const y=600-140*k;box(g,80,y,920,330,N.light);tx(g,'2026',125,y+62,60,N.deep,'left');tx(g,'WAR AND RESTRICTIONS',125,y+150,46,N.deep,'left');tx(g,'Shipping disrupted',125,y+230,40,N.deep,'left');
 const q=Math.max(0,Math.min(1,(k-.25)*1.65));const x=1080-1000*q;box(g,x,1000,920,350,N.land2);tx(g,'DECEMBER 8',x+45,1060,43,N.deep,'left');tx(g,'QATARI LNG TANKER',x+45,1160,46,N.deep,'left');tx(g,'Fresh incident reported',x+45,1250,38,N.deep,'left');box(g,80,1430,920*q,8,N.red);
}
function shipping(g,k,t,S){
 // Contrast a moving delivery chain with a physical cost comparison.
 g.scale(S.W/1080,S.H/1920);box(g,0,0,1080,1920,'#172e35');
 tx(g,'WHEN PASSAGE BECOMES RISKY',540,235,54,N.light);
 if(k<.49){let u=k/.49;
  for(let j=0;j<3;j++){let y=625+j*255;line(g,[[100,y],[980,y]],'#52727a',10);for(let n=0;n<7;n++){let x=140+n*120;nsCircle(g,x,y,10,'#66878a');}
   let f=EASE.out(clamp(u*(1-j*.23)));vessel(g,170+610*f,y,0,1.35);
   box(g,820,y-73,150,146,'#9b523e');for(let n=0;n<4;n++)line(g,[[836+n*29,y-52],[836+n*29,y+52]],'#e9bb87',6);
  }
  tx(g,'DELAYS CAN SPREAD',540,1465,52,N.amber);
 }else{
  let u=(k-.49)/.51;
  // Abstract two cost buckets; no fabricated numerical estimate.
  for(let i=0;i<2;i++){let x=135+i*480;tx(g,i?'TRANSPORT':'INSURANCE',x+160,550,46,N.light);
   for(let j=0;j<5;j++){let a=EASE.out(clamp(u*6-j)),y=1285-j*119;g.globalAlpha=a;box(g,x,y,320,100,i?'#b87a48':'#167d78');line(g,[[x+18,y+15],[x+302,y+15]],'#f4dfb7',4);g.globalAlpha=1;}
  }
  tx(g,'COSTS CAN RISE',540,1460,57,N.amber);tx(g,'ILLUSTRATIVE',540,1540,30,N.light);
 }
}
function pipes(g,k,t,S){
 setup(g,S,k,6,'07 / ALTERNATIVES','LIMITED BYPASSES','Illustration of capacity, not a route map');
 if(k<.60){
 let u=k/.60;box(g,90,510,900,810,N.land);
 const routes=[[[170,700],[450,700],[750,970],[910,970]],[[170,1130],[450,1130],[750,870]]];
 routes.forEach((p,i)=>{line(g,p,N.deep,60);line(g,p,i?N.amber:N.teal,28);for(let n=0;n<3;n++){let f=((u*.9+n*.31)%1)*(p.length-1),j=Math.min(p.length-2,Math.floor(f)),a=f-j;let x=p[j][0]+(p[j+1][0]-p[j][0])*a,y=p[j][1]+(p[j+1][1]-p[j][1])*a;nsCircle(g,x,y,39,N.light);}});tx(g,'SOME OIL CAN BYPASS',540,1400,42);
 }else{
 let u=(k-.60)/.40;tx(g,'BYPASS CAPACITY',540,530,50);
 box(g,100,670,880,160,N.deep);box(g,100,670,880*(.9-.25*u),160,N.amber);tx(g,'STRAIT FLOW',540,750,48,N.deep);
 box(g,100,930,880,160,N.deep);box(g,100,930,880*(.35-.18*u),160,N.teal);tx(g,'ALTERNATIVES',540,1010,44,N.light);
 tx(g,'ILLUSTRATIVE: NOT TO SCALE',540,1240,31,N.light);tx(g,'NOT A FULL REPLACEMENT',540,1400,43,N.amber);
 }
}
function world(g,k,t,S){
 // Native shape morph, final graphic match: a local point becomes a world-wide connection.
 const end=NS_SPEECH[NS_SPEECH.length-1].end;
 g.scale(S.W/1080,S.H/1920);box(g,0,0,1080,1920,'#e9dfca');
 tx(g,'GLOBAL IMPACT',540,185,42,N.deep);
 if(t<end){
  tx(g,'A LOCAL PASSAGE',540,345,66,N.deep);
  const u=EASE.inOut(clamp(k*1.55)),a=poly.rect(410,785,260,280),b=poly.circle(540,975,355);
  fillShape(g,morphShape(a,b,u),'#176879');
  for(let i=0;i<6;i++){let angle=i*Math.PI/3-.6,rr=80+245*u,f=(k*1.5+i*.15)%1;
   let p=MOTION.arc(f,540,975,540+Math.cos(angle)*rr,975+Math.sin(angle)*rr,.17);
   line(g,[[540,975],[540+Math.cos(angle)*rr,975+Math.sin(angle)*rr]],N.light,12);nsCircle(g,p[0],p[1],23,N.amber);}
  nsCircle(g,540,975,52,N.red);tx(g,'GLOBAL CONNECTIONS',540,1460,50,N.deep);
 }else{
  const u=clamp((t-end)/(60-end));tx(g,'LOCAL PASSAGE',540,470,65,N.deep);tx(g,'GLOBAL CONSEQUENCES',540,1430,62,N.deep);
  nsCircle(g,540,960,305,'#176879');nsCircle(g,540,960,100,N.amber);
  for(let i=0;i<6;i++){let a=i*Math.PI/3-.5,rr=118+174*EASE.inOut(u),x=540+Math.cos(a)*rr,y=960+Math.sin(a)*rr;line(g,[[540+Math.cos(a)*105,960+Math.sin(a)*105],[x,y]],N.light,18);nsCircle(g,x,y,25,N.light);}
  lightSweep(g,235,655,610,610,u,{strength:.12,angle:30,clip:p=>p.arc(540,960,305,0,Math.PI*2)});
 }
}
function nsCaption(g,t,S){
 // Line timing is measured from WAVs. No invented word alignment. Native font/wrap helpers.
 const c=NS_SPEECH.find(x=>t>=x.start&&t<x.end);if(!c)return;
 g.save();g.setTransform(S.W/1080,0,0,S.H/1920,0,0);
 setType(g,TYPE,'text',43,{weight:600,short:1080});const rows=wrap(g,c.text,820,true);
 const h=rows.length*54+34;box(g,65,1590,950,h,'rgba(9,24,30,.97)');g.fillStyle=N.light;g.textAlign='center';g.textBaseline='middle';
 rows.forEach((r,i)=>g.fillText(r,540,1617+i*54));g.restore();
}
