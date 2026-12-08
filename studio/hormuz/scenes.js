const CUES = __BOUNDS__;
const VO = __VOICE__;
const NS_SPEECH = __CAPTIONS__;
const CAPTIONS = null;
const CAPTION_STYLE = {role:'display',accentRole:'display',size:.06,ink:PALETTE.ink,hi:PALETTE.ink,accent:PALETTE.accent,punch:0};
const NS_DRAWS=[hook,map,oil,gas,news,shipping,pipes,world];
const SCENES=NS_DRAWS.map((draw,i)=>({from:CUES[i],to:CUES[i+1],draw,action:['Moving tankers squeeze through a narrow schematic waterway','Coastlines reveal and route traces across map','Oil barrel stacks grow into a trade share','Gas cargo moves from Qatar to world markets','Dated headlines slide across a changing news graphic','Cargo delivery slows as delay indicators accumulate','Alternate land routes illuminate with limited capacity','Connections spread across globe and energy demand icons'][i],amb:{kind:i===1?'water':'air',gain:.045}}));
const SFX=CUES.slice(0,-1).flatMap((a,i)=>[.12,.48,.78].map((q,j)=>({at:a+q*(CUES[i+1]-a),voice:['whoosh','tick','hit'][j],dur:j===0?.4:.15,gain:[.12,.12,.17][j],wet:.12})));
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
 setup(g,S,k,1,'02 / GEOGRAPHY','WHERE IT IS','Schematic map, not to scale',1);
 nsPoly(g,[[0,450],[1080,450],[1080,740],[840,790],[680,740],[550,820],[390,710],[150,650],[0,670]],N.land);
 nsPoly(g,[[0,800],[220,865],[380,1100],[620,1140],[730,880],[820,1040],[1080,1230],[1080,1460],[0,1460]],N.land2);
 tx(g,'IRAN',590,590,64,N.deep);tx(g,'OMAN',820,1260,55,N.deep);tx(g,'PERSIAN GULF',265,920,32);tx(g,'GULF OF OMAN',770,1110,32);
 const pts=[[170,820],[370,940],[550,910],[710,850],[920,965]];line(g,pts,N.teal,6);
 let f=Math.min(3.999,k*4),i=Math.floor(f),u=f-i;let p=pts[i],q=pts[i+1];vessel(g,p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u,.12,.75);
 nsCircle(g,700,850,35+18*k,'rgba(255,179,61,.40)');tx(g,'HORMUZ',700,790,34,N.deep);
}
function oil(g,k,t,S){
 setup(g,S,k,2,'03 / 2025 BASELINE','15 MILLION','Barrels of crude oil per day');
 for(let i=0;i<15;i++){let a=Math.max(0,Math.min(1,k*18-i+.3));let x=120+(i%5)*185,y=680+Math.floor(i/5)*170;g.globalAlpha=.18+.82*a;box(g,x,y,130,132,N.land2);g.beginPath();g.ellipse(x+65,y,65,17,0,0,Math.PI*2);g.fillStyle=N.amber;g.fill();line(g,[[x,y+40],[x+130,y+40]],N.deep,6);line(g,[[x,y+95],[x+130,y+95]],N.deep,6);}g.globalAlpha=1;
 box(g,100,1300,880,45,'#56717a');box(g,100,1300,880*.34*Math.min(1,k*1.6),45,N.teal);tx(g,'34% OF GLOBAL CRUDE TRADE',540,1410,39,N.amber);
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
 for(let i=0;i<3;i++){const x=130+i*300;box(g,x,620,240,280,N.deep);vessel(g,x+120-65*k,750,0,.85);tx(g,['SHIP','INSURE','DELIVER'][i],x+120,970,36,N.light);box(g,x,1080,240,24,'#657a80');box(g,x,1080,240*Math.max(0,Math.min(1,k*1.5-i*.22)),24,N.red);}
 for(let i=0;i<5;i++){let xx=120+i*175,yy=1380-(k*100+i*23);box(g,xx,yy,130,1420-yy,N.amber);}
 tx(g,'COSTS CAN RISE',540,1480,36,N.light);
}
function pipes(g,k,t,S){
 setup(g,S,k,6,'07 / ALTERNATIVES','LIMITED BYPASSES','Some oil can move over land');
 box(g,110,550,860,800,N.land);line(g,[[190,780],[420,780],[690,1020],[890,1020]],N.deep,32);line(g,[[190,780],[190+700*k,780]],N.teal,12);
 line(g,[[300,1160],[520,1160],[760,840]],N.deep,28);let f=Math.min(1,k*1.25);line(g,[[300,1160],[300+220*f,1160]],N.amber,12);
 for(let i=0;i<4;i++){let x=180+i*220;nsCircle(g,x,1270,34,i<Math.floor(k*3)?N.teal:N.deep);}
 tx(g,'NOT A FULL REPLACEMENT',540,1450,36,N.light);
}
function world(g,k,t,S){
 setup(g,S,k,7,'08 / GLOBAL IMPACT','WHY IT MATTERS','Supply, demand and uncertainty',1);
 nsCircle(g,540,945,350,N.deep);g.save();g.beginPath();g.arc(540,945,350,0,Math.PI*2);g.clip();
 for(let i=0;i<5;i++){g.beginPath();g.ellipse(540,945,45+i*73,350,0,0,Math.PI*2);g.strokeStyle='#4f8790';g.lineWidth=3;g.stroke();}
 for(let i=0;i<4;i++){let yy=730+i*135;line(g,[[180,yy],[900,yy]],'#4f8790',3);}
 const r=320;for(let i=0;i<8;i++){let a=i*Math.PI/4-.6;let e=Math.min(1,k*2-i*.10);if(e<=0)continue;let x=540+Math.cos(a)*r*e,y=945+Math.sin(a)*r*e;line(g,[[540,945],[x,y]],N.teal,6);nsCircle(g,x,y,12,N.amber);}nsCircle(g,540,945,36,N.red);g.restore();
 tx(g,'A LOCAL PASSAGE',540,1390,40,N.amber);tx(g,'A GLOBAL CONSEQUENCE',540,1460,44,N.light);
}
function nsCaption(g,t,S){
 const c=NS_SPEECH.find(x=>t>=x.start&&t<x.end);if(!c)return;
 g.save();g.setTransform(S.W/1080,0,0,S.H/1920,0,0);
 g.font='700 43px sans-serif';const rows=[];let row='';
 for(const word of c.text.split(' ')){let next=row?row+' '+word:word;if(g.measureText(next).width>820&&row){rows.push(row);row=word;}else row=next;}if(row)rows.push(row);
 const h=rows.length*54+34;box(g,65,1500,910,h,'rgba(9,24,30,.96)');rows.forEach((r,i)=>tx(g,r,520,1527+i*54,43,N.light));g.restore();
}
