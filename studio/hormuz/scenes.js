const CUES = __BOUNDS__;
const VO = __VOICE__;
const NS_SPEECH = __CAPTIONS__;
const CAPTIONS = null;
const CAPTION_STYLE = {role:'display',accentRole:'display',size:.06,ink:PALETTE.ink,hi:PALETTE.ink,accent:PALETTE.accent,punch:0};
const NS_DRAWS=[hook,map,oil,gas,news,shipping,pipes,world];
const SCENES=NS_DRAWS.map((draw,i)=>({from:CUES[i],to:CUES[i+1],draw,action:['Moving tankers squeeze through a narrow schematic waterway','Coastlines reveal and route traces across map','Oil barrel stacks grow into a trade share','Gas cargo moves from Qatar to world markets','Dated headlines slide across a changing news graphic','Cargo delivery slows as delay indicators accumulate','Alternate land routes illuminate with limited capacity','Connections spread across globe and energy demand icons'][i],amb:{kind:i===1?'water':'air',gain:.045}}));
const SFX=CUES.slice(0,-1).flatMap((a,i)=>[.12,.48,.78].map((q,j)=>({at:a+q*(CUES[i+1]-a),voice:(i===0||i===4||i===7?['whoosh','tick','hit']:['tick','foley','hit'])[j],kind:'tap',dur:j===0?.4:.15,gain:[.10,.09,.15][j],wet:.10})));
const ROOM={secs:.8,decay:3,tone:4800};
const ARRANGEMENT=[{section:'sound design',from:0,to:DURATION,parts:[]}];
function score(ctx,out) {
 // No music in provisional review.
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
 setup(g,S,k,0,'01 / THE CHOKEPOINT','ONE NARROW PASSAGE','Global energy moves through it.');
 // Large high-contrast top-down passage, tankers move from frame one.
 nsPoly(g,[[0,420],[1080,420],[1080,730],[790,800],[600,660],[370,840],[0,780]],N.land);
 nsPoly(g,[[0,1160],[350,1030],[555,1190],[780,980],[1080,1080],[1080,1500],[0,1500]],N.land2);
 for(let i=0;i<3;i++){let x=-150+1320*((k*.85+i*.32+.10)%1);let y=940+65*Math.sin(x*.005);line(g,[[x-150,y],[x-55,y]],N.teal,8);vessel(g,x,y,.12,1.25);}
 tx(g,'STRAIT OF HORMUZ',540,1420,44,N.deep);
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
 setup(g,S,k,2,'03 / 2025 BASELINE','CRUDE OIL TRADE','Historical figures, not live traffic');
 if(k<.57){
 let u=k/.57;tx(g,'≈ '+(15*u).toFixed(1)+' MILLION',540,555,88,N.amber);
 for(let i=0;i<15;i++){let a=Math.max(0,Math.min(1,u*15-i));let x=120+(i%5)*185,y=720+Math.floor(i/5)*170+170*(1-a);g.globalAlpha=a;box(g,x,y,130,132,N.land2);g.beginPath();g.ellipse(x+65,y,65,17,0,0,Math.PI*2);g.fillStyle=N.amber;g.fill();line(g,[[x,y+40],[x+130,y+40]],N.deep,6);line(g,[[x,y+95],[x+130,y+95]],N.deep,6);}g.globalAlpha=1;tx(g,'BARRELS PER DAY',540,1370,44);
 }else{
 let u=(k-.57)/.43;let q=Math.min(1,u/.78);
 g.beginPath();g.arc(540,935,300,0,Math.PI*2);g.strokeStyle='#456773';g.lineWidth=115;g.stroke();
 g.beginPath();g.arc(540,935,300,-Math.PI/2,-Math.PI/2+Math.PI*2*.34*q);g.strokeStyle=N.teal;g.lineWidth=115;g.stroke();
 tx(g,Math.round(34*q)+'%',540,935,128,N.light);tx(g,'OF GLOBAL CRUDE TRADE',540,1390,43,N.amber);
 }
}
function gas(g,k,t,S){
 setup(g,S,k,3,'04 / NATURAL GAS','LNG DEPENDS ON IT','Qatar is a major exporter',1);
 const x=180+690*k;box(g,80,600,200,320,N.land2);for(let i=0;i<3;i++){nsCircle(g,128+i*52,595,25,N.light);box(g,108+i*52,600,40,200,N.light);}
 tx(g,'QATAR',180,1000,43,N.light);line(g,[[260,880],[950,880]],N.teal,8);
 vessel(g,x,880,0,1.3);for(let i=0;i<3;i++)nsCircle(g,x-35+i*38,845,18,N.teal);
 for(let i=0;i<5;i++){let yy=1140+i*55;line(g,[[120,yy],[120+Math.max(0,k-i*.08)*850,yy]],i%2?N.amber:N.teal,10);}
}
function news(g,k,t,S){
 setup(g,S,k,4,'05 / 8 DECEMBER 2026','SHIPPING UNDER STRAIN','Reported developments, not live footage');
 const y=600-140*k;box(g,80,y,920,330,N.light);tx(g,'2026',125,y+62,60,N.deep,'left');tx(g,'WAR AND RESTRICTIONS',125,y+150,46,N.deep,'left');tx(g,'Shipping disrupted',125,y+230,40,N.deep,'left');
 const q=Math.max(0,Math.min(1,(k-.25)*1.65));const x=1080-1000*q;box(g,x,1000,920,350,N.land2);tx(g,'DECEMBER 8',x+45,1060,43,N.deep,'left');tx(g,'QATARI LNG TANKER',x+45,1160,46,N.deep,'left');tx(g,'Fresh incident reported',x+45,1250,38,N.deep,'left');box(g,80,1430,920*q,8,N.red);
}
function shipping(g,k,t,S){
 setup(g,S,k,5,'06 / SUPPLY CHAIN','DELAYS CAN SPREAD','Risk changes the cost of delivery',1);
 if(k<.48){
 let u=k/.48;tx(g,'SHIPPING DELAYS',540,525,50);
 for(let j=0;j<3;j++){let y=690+j*220;box(g,80,y-70,920,140,N.deep);let f=(u*.72+j*.24)%1;vessel(g,160+680*f,y,0,1.45);line(g,[[100,y+93],[100+880*f,y+93]],N.teal,14);}
 }else{
 let u=(k-.48)/.52;tx(g,'INSURANCE + TRANSPORT',540,525,48);
 for(let i=0;i<4;i++){let x=120+i*220,h=(130+i*70)*(0.25+.75*u)+110*u;box(g,x,1260-h,165,h,i%2?N.amber:N.red);}
 line(g,[[150,1190],[360,1080-150*u],[580,920-200*u],[830,790-190*u]],N.light,12);tx(g,'COSTS CAN RISE',540,1400,48,N.light);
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
 // Distinct final composition: bright editorial globe, followed by a moving conclusion card.
 const end=NS_SPEECH[NS_SPEECH.length-1].end;
 g.scale(S.W/1080,S.H/1920);box(g,0,0,1080,1920,'#f1e6cb');
 tx(g,'08 / GLOBAL IMPACT',70,150,34,N.deep,'left');
 if(t<end){
   tx(g,'A GLOBAL CONNECTION',70,263,62,N.deep,'left');
   tx(g,'Supply, demand and uncertainty',70,360,37,N.deep,'left');
   const cx=540,cy=970,r=365;
   nsCircle(g,cx,cy,r,'#176879');
   g.save();g.beginPath();g.arc(cx,cy,r,0,Math.PI*2);g.clip();
   for(let i=0;i<4;i++){g.beginPath();g.ellipse(cx,cy,60+i*94,r,0,0,Math.PI*2);g.strokeStyle='#73b8b8';g.lineWidth=5;g.stroke();}
   for(let i=0;i<5;i++){let yy=700+i*135;line(g,[[140,yy],[940,yy]],'#73b8b8',5);}
   // Abstract links expand at different rates; no claims about individual trade routes.
   for(let i=0;i<6;i++){let a=i*Math.PI/3-.65,e=Math.max(0,Math.min(1,k*2.5-i*.14));if(e<=0)continue;let x=cx+Math.cos(a)*310*e,y=cy+Math.sin(a)*310*e;line(g,[[cx,cy],[x,y]],N.light,14);nsCircle(g,x,y,24,N.amber);let f=(k*2.3+i*.17)%1;nsCircle(g,cx+(x-cx)*f,cy+(y-cy)*f,28,N.amber);}
   nsCircle(g,cx,cy,52,N.red);g.restore();
   tx(g,'LOCAL PASSAGE',540,1420,48,N.deep);
 }else{
   const u=Math.max(0,Math.min(1,(t-end)/(60-end)));
   tx(g,'LOCAL PASSAGE',540,465,68,N.deep);
   tx(g,'GLOBAL CONSEQUENCES',540,1400,65,N.deep);
   // Keep the conclusion readable for the whole closing hold. The causal arrows complete their journey.
   nsCircle(g,540,940,300,'#176879');
   nsCircle(g,540,940,100,N.amber);
   for(let i=0;i<6;i++){let a=i*Math.PI/3-.5,rr=120+170*u;let x=540+Math.cos(a)*rr,y=940+Math.sin(a)*rr;line(g,[[540+Math.cos(a)*110,940+Math.sin(a)*110],[x,y]],N.light,20);nsCircle(g,x,y,24,N.light);}
   box(g,125,1515,830,100,N.deep);tx(g,'THE WORLD WATCHES HORMUZ',540,1565,42,N.light);
 }
 box(g,75,1740,930,5,'#c8bda8');box(g,75,1740,930*(7+k)/8,5,'#176879');
}
function nsCaption(g,t,S){
 const c=NS_SPEECH.find(x=>t>=x.start&&t<x.end);if(!c)return;
 g.save();g.setTransform(S.W/1080,0,0,S.H/1920,0,0);
 g.font='700 43px sans-serif';const rows=[];let row='';
 for(const word of c.text.split(' ')){let next=row?row+' '+word:word;if(g.measureText(next).width>820&&row){rows.push(row);row=word;}else row=next;}if(row)rows.push(row);
 const h=rows.length*54+34;box(g,65,1500,910,h,'rgba(9,24,30,.96)');rows.forEach((r,i)=>tx(g,r,520,1527+i*54,43,N.light));g.restore();
}
