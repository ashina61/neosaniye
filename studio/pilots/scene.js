const SCENES = episode.beats.map((action,i)=>({
 chapter:'C1',from:episode.cuts[i],to:episode.cuts[i+1],action,draw:illustrate,
 amb:{kind:episode.format==='B'?'air':'room',gain:.075}
}))
// Each diagram update ticks its digital readout. No simulated impact in vacuum.
const SFX=SCENES.map(({from},i)=>({at:from+.08,voice:'foley',kind:'tap',gain:i===0?.15:.09,wet:.08}))
const impacts={orbit:[3,4],feather:[8],wing:[5,8],chute:[2,7],sky:[5,8],moon:[5,7]}
for(const i of impacts[episode.id]){
 const hit=episode.id==='chute' && i===2
 SFX.push({at:episode.cuts[i],voice:hit?'hit':'whoosh',dur:.45,gain:hit?.45:.22,wet:.12})
}
const ROOM={secs:1,decay:3,tone:4400}
const ARRANGEMENT=[{section:'demo',from:0,to:DURATION,parts:[]}]
function score(){
}
function illustrate(g,k,t){
 const i=SCENES.indexOf(sceneAt(t)), {id,beats}=episode
 const {sin,cos,PI}=Math, white='#fff6de', gold='#ffbc46', red='#ff6154', blue='#6ae6ff'
 g.scale(W/1080,H/1920)
 const fill=(c)=>{g.fillStyle=c;g.fill()}
 function oval(x,y,r,c,h=r){
   g.beginPath();g.ellipse(x,y,r,h,0,0,TAU);fill(c)
 }
 function line(x,y,u,v,c,w=8){
   g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.strokeStyle=c;g.lineWidth=w;g.stroke()
 }
 function arrow(x,y,u,v,c){
   line(x,y,u,v,c,13)
   let a=Math.atan2(v-y,u-x)
   for(let d of [-.55,.55])line(u,v,u-36*cos(a+d),v-36*sin(a+d),c,12)
 }
 function label(s,y,size,c=white,x=510){
   g.font='bold '+size+'px sans-serif';g.fillStyle=c;g.textAlign='center';g.fillText(s,x,y,820)
 }
 const wash={moon:'#826157',orbit:'#187875',wing:'#207c87',sky:'#277bcc',chute:'#963955',feather:'#965344'}[id]
 let bg=g.createLinearGradient(0,0,0,1920)
 bg.addColorStop(0,({moon:'#4a245a',orbit:'#14286a',wing:'#065768',sky:'#134894',chute:'#482042',feather:'#51302a'})[id])
 bg.addColorStop(.47,wash);bg.addColorStop(.74,'#122531');bg.addColorStop(1,'#091820');g.fillStyle=bg;g.fillRect(0,0,1080,1920)
 for(let j=1;j<85;j++)oval(j*193%1080,(j*73+t*3)%1920,j%4+1,'#ffffff30')
 g.save();g.translate(510,830)
 const zoom=1+.045*sin(PI*k)
 // The changing light follows the comparison, from setup to proof.
 const phase=i<3?0:i<6?1:i<8?2:3
 const lamps={orbit:'#1d6994',wing:'#18899c',chute:'#f07832',sky:'#ff7c31',moon:'#c58751',feather:'#fba560'}
 const light=g.createRadialGradient(-360+phase*236,-140,20,-360+phase*236,-140,870)
 light.addColorStop(0,lamps[id]);light.addColorStop(1,'#ffffff00')
 g.globalAlpha=[.15,.42,.24,.48][phase]
 g.fillStyle=light;g.fillRect(-510,-830,1080,1920);g.globalAlpha=1
 g.scale(zoom,zoom)
 if(id==='orbit'){
   let a=t*TAU/7.7-PI/2,x=350*cos(a),y=350*sin(a)
   // Start close on the falling donut, pull out to reveal the whole orbit.
   if(i===0){
     const focus=1-k
     g.translate(-x*focus,-y*focus)
     g.scale(1+.63*focus,1+.63*focus)
   }
   g.beginPath();g.arc(0,0,350,0,TAU);g.strokeStyle='#88cfff77';g.lineWidth=4;g.stroke()
   oval(0,0,225,blue);oval(0,0,216,'#2575e2')
   g.save();g.clip();g.rotate(t*.15)
   for(let j=0;j<8;j++)oval(sin(j*3)*175,cos(j*4)*187,85,'#57d699',54)
   oval(-175,80,230,'#020e4966');g.restore()
   if(i>=3)arrow(x,y,.51*x,.51*y,red)
   if(i>=4)arrow(x,y,x-.53*y,y+.53*x,white)
   oval(x,y,69,gold);oval(x,y-9,65,'#fb83b1');oval(x,y-9,22,'#111835')
   for(let j=0;j<11;j++)oval(x+44*cos(j*4),y-9+44*sin(j*4),6,j%2?white:blue)
 }else if(id==='feather'){
   if(i===0){
     const fall=.3+.7*k
     g.scale(1.42,1.42)
     g.translate(0,.45*(300-530*fall**2))
     for(const x of [-190,190]){
       const y=-300+530*fall**2
       line(x,-284,x,y,'#ffcf7d88',16)
       for(let j=0;j<5;j++)oval(x-94,-302+117*j,8,white)
     }
   }
   if(i===1||i===2){
     g.translate((i===1?1:-1)*310,520)
     g.scale(1.8,1.8)
   }
   if(i===9){g.translate(0,-245);g.scale(1.32,1.32)}
   if(i===3||i===4){
     for(let j=0;j<12;j++)line(-385,j*55-250,-335,j*55-250,white,5)
     for(let x of [-190,190])line(x,-380,x,-380+600*k,'#ffd86388',12)
   }
   if(i===5||i===6){
     g.translate(i===5?100:-100,150-280*k)
     g.scale(1.22,1.22)
   }
   if(i===3)line(-332,-230,310,-230,blue,5)
   if(i===5||i===6)for(let j=0;j<7;j++)oval(-290+j*94,170-k*280,7,'#fff8')
   if(i===8)for(let x of [-190,190])oval(x,300,55+80*k,'#ffbd4566',10)
   let p=i===0 ? .3+.7*k : i<4?0:Math.min(1,(t-episode.cuts[4])/(episode.cuts[8]-episode.cuts[4])),y=-300+530*Math.min(1,p)**2+(i===1||i===2?60*cos(k*PI):0)
   oval(0,585,920,'#403d54',285)
   for(let j=1;j<8;j++)oval(j*143-560,340+j%3*38,54,'#28263a',12)
   line(-190,y-90,-190,y+70,gold,38);line(-265,y-72,-115,y-72,white,62)
   g.save();g.translate(190,y);g.rotate(.52);oval(0,-37,48,blue,113);line(0,-121,0,80,white);g.restore()
   if(i>=4&&i<8)for(let x of [-190,190])arrow(x+114,y-92,x+114,y+61,red)
 }else if(id==='wing'){
   if(i===1||i===4){g.scale(1.55,1.55);g.translate(i===1?65:-75,0)}
   if(i===2)g.translate(0,165)
   if(i===3)g.translate(108,-68)
   if(i===6)g.translate(-138,-40)
   if(i===7)g.translate(-60,-140)
   if(i===9)g.translate(0,80)
   for(let j=-3;j<=3;j++)for(let n=0;n<10;n++){
     let x=(n*120+t*289+j*19)%1200-600
     let y=j*62-70+(j<=0?-96:48)*Math.exp(-x*x/50000)+Math.max(x,0)*.44
     line(x,y,x+44,y+(x>220?19:0),blue,6)
   }
   g.beginPath();g.moveTo(-233,0);g.bezierCurveTo(-260,-160,80,-74,288,85);g.quadraticCurveTo(-205,3,-233,0);fill(white)
   line(-188,-32,159,34,red,11)
   if(i===3)arrow(-390,-212,-150,-212,gold)
   if(i===4||i===5)oval(270,83,32+12*sin(k*PI),gold)
   if(i===2)line(-320,180,340,180,white,3)
   if(i===0||i>=5)arrow(285,135,393,327,gold)
   if(i>=8)arrow(-44,-110,-44,-357,red)
 }else if(id==='chute'){
   if(i===7){g.fillStyle='#112433';g.fillRect(-118,10,236,90);label('2×',77,56,gold,0)}
   if(i===1)g.translate(180,55)
   if(i===2)g.translate(-68,46)
   if(i===3||i===5)g.translate(0,i===3?120:65)
   if(i===6)g.translate(0,-50)
   if(i===9)g.scale(.78,.78)
   if(i===0)g.translate(0,100*(1-k))
   if(i===5)g.scale(.82,.82)
   if(i===4||i===6)g.translate(0,72*sin(k*TAU))
   if(i===8)g.scale(1.1,.8+.18*cos(PI*k))
   for(let s of [1,2]){
     let x=s===1?-220:220,r=101*Math.sqrt(s)*(i===0||i===2? Math.min(1,.28+k*1.12):1)
     if(i===1&&s===2)continue
     for(let j=0;j<7;j++)line(x-120+j*40,380-(t*340+j*75)%320,x-120+j*40,294-(t*340+j*75)%320,'#ffffffbb',15)
     oval(x,-160,r,s===1?gold:red)
     for(let j=0;j<8;j++)line(x,-160,x+r*cos(j*PI/4),-160+r*sin(j*PI/4),white,3)
     label(s+'A',-347,54,white,x)
     if(i===3||i===5)oval(x,218,73,'#122531')
     if(i===3)label('ρ',245,84,blue,x)
     if(i===4)arrow(x,320,x,100,white)
     if(i===5)label('Cd',245,78,blue,x)
     if(i===0||i>=6)arrow(x,350,x,350-s*162,blue)
   }g.globalAlpha=1
 }else if(id==='sky'){
   if(i===2||i===3){g.scale(1.4,1.4);g.translate(i===2?-150:85,110)}
   if(i===7)g.translate(0,-152)
   if(i===8)g.translate(65,-65)
   if(i===9)g.translate(0,-220)
   if(i===4)g.translate(-65,55)
   if(i===9)g.scale(.88,.88)
   if(i===6)g.translate(0,65*cos(k*PI))
   let f=i===0?k:Math.min(1,Math.max(0,(t-episode.cuts[5])/8)),x=-365*f+90*(1-f)*cos(t*.9),y=-315+495*f+48*sin(t*1.3)
   oval(0,630,780,'#358dff66',770);oval(0,630,720,'#277177',350)
   for(let j=-4;j<=4;j++)line(x+j*8,y,260+j*8,302,f>.6?'#ff783baa':white,7)
   for(let j=0;j<37;j++){
     let u=(j*.618+t*.39)%1
     oval(x+(260-x)*u+sin(j*5)*u*290,y+(302-y)*u-170*u,13,blue)
   }
   oval(x,y,135,'#ffbc4633');oval(x,y,91,f>.65?'#ff8745':gold)
 }else{
   let a=t*TAU/6.25
   if(i===5){
     // Rotate the camera with the Earth-Moon line: the marked lunar face
     // stays inward even as the pair moves relative to the distant stars.
     g.translate(0,60*sin(PI*k))
     g.scale(1+.13*k,1+.13*k)
     oval(-240,0,180,'#226cbb')
     oval(-284,-25,92,'#259f88',62);oval(-178,55,52,'#1d6b64',75)
     oval(250,0,138,white)
     oval(291,-42,33,'#baaab1');oval(302,48,19,'#baaab1')
     oval(123,0,24,red)
     arrow(86,0,-42,0,red)
     label('EARTH',242,37,blue,-240)
     label('NEAR SIDE',242,37,gold,250)
   }else if(i===6){
     // An inertial close-up isolates the Moon's rotation, with stationary
     // reference ticks and a rotating surface marker. No extra orbital turn.
     g.beginPath();g.arc(0,0,342,0,TAU)
     g.strokeStyle='#bca4e999';g.lineWidth=14;g.stroke()
     for(let h=0;h<12;h++){
       let b=h*TAU/12
       line(310*cos(b),310*sin(b),335*cos(b),335*sin(b),h%3?white:gold,h%3?6:12)
     }
     g.save();g.rotate(a)
     oval(0,0,220,white)
     oval(72,-77,57,'#baaab1');oval(93,69,34,'#baaab1')
     oval(-190,0,28,red)
     line(0,0,-162,0,'#a65c61',12)
     g.restore()
     label('ROTATION',440,44,gold,0)
   }else{
   if(i===0||i===9){
     const close=i===0?1.3-.3*k:1+.28*k
     g.scale(close,close)
     g.translate(-170*(close-1)*cos(a),-170*(close-1)*sin(a))
   }
   if(i===3||i===4){g.scale(.78,.78);g.translate(i===3?-102:105,35)}
   if(i===4){
     // Show the path swept out since the start of the orbital view.
     g.beginPath();g.moveTo(0,0)
     g.arc(0,0,310,episode.cuts[3]*TAU/6.25,a)
     g.closePath();fill('#ffdc77aa')
   }
   if(i===8){
     g.translate(-40,0);g.scale(.94,.94)
   }
   if(i===1||i===2){
     g.beginPath();g.arc(0,0,390,0,TAU);g.clip()
     g.scale(1.85,1.85)
     g.translate(-270*cos(a),-270*sin(a))
   }
   if(i===7){
     g.beginPath();g.arc(0,0,308,0,TAU)
     g.strokeStyle='#cda2fe88';g.lineWidth=34;g.stroke()
     for(let h=0;h<4;h++){
       oval(310*cos(h*PI/2),310*sin(h*PI/2),49,'#fff4')
       oval(279*cos(h*PI/2),279*sin(h*PI/2),12,red)
     }
   }
   oval(0,0,115,blue)
   g.save();g.rotate(t*.9);oval(-25,10,72,'#259f88',44);oval(56,-38,29,'#1d6b64',45);g.restore()
   g.beginPath();g.arc(0,0,310,0,TAU);g.strokeStyle='#ffffff66';g.stroke()
   g.rotate(a);g.translate(310,0);oval(0,0,86,white)
   oval(31,-32,23,'#baaab1');oval(35,28,14,'#baaab1')
   oval(-56,0,19,red)
   if(i>=5)arrow(-92,0,-182,0,red)
   }
 }
 g.restore()
 label(episode.format==='A'?'WHAT IF  /  MODEL':episode.format==='B'?'TEST BENCH  /  MODEL':'AFTER HOURS  /  MODEL',236,34,blue)
 label(episode.labels[i],344,68,gold)
 if(['sky','moon','feather'].includes(id)||(id==='orbit'&&i===0)){g.fillStyle='#080e22bb';g.fillRect(0,1320,1080,340)}
 let words=beats[i].split(' '),m=Math.ceil(words.length/2)
 label(words.slice(0,m).join(' '),words.length===1?1470:1430,65)
 if(words.length>1)label(words.slice(m).join(' '),1510,65)
 for(let j=0;j<10;j++)line(130+j*77,1600,188+j*77,1600,j<=i?gold:'#39415b',8)
}
