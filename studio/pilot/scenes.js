const CUES = { hook: 0, light: 6, orbit: 13, phases: 22, reveal: 28, end: DURATION };
const VO = [];
const NS_SPEECH = [];
const CAPTIONS = null;
const CAPTION_STYLE = { role:'display', accentRole:'display', size:0.062, caps:false, ink:PALETTE.ink, hi:PALETTE.ink, accent:PALETTE.accent, punch:0.07 };
const SCENES = [
 {from:0,to:6,draw:nsHook,action:'a crescent changes its illuminated fraction',amb:{kind:'air',gain:0.07}},
 {from:6,to:13,draw:nsLight,action:'parallel rays travel toward the sunlit hemisphere',in:{type:'cut'},amb:{kind:'air',gain:0.06}},
 {from:13,to:22,draw:nsOrbit,action:'the moon moves around Earth with its lit side facing the Sun',in:{type:'cut'},amb:{kind:'room',gain:0.05}},
 {from:22,to:28,draw:nsPhases,action:'phase discs illuminate one by one',in:{type:'cut'},amb:{kind:'air',gain:0.05}},
 {from:28,to:36,draw:nsReveal,action:'a lunar phase grows from crescent to full',in:{type:'cut'},amb:{kind:'air',gain:0.06}}
];
const SFX = [{at:6,voice:'whoosh',dur:0.7,gain:0.18,wet:0.1},{at:13,voice:'hit',gain:0.25,wet:0.15},{at:22,voice:'tick',gain:0.2,wet:0.1},{at:28,voice:'hit',gain:0.3,wet:0.2}];
const ROOM = {secs:1.4,decay:2.5,tone:4000};
const ARRANGEMENT = [{section:'sound design',from:0,to:DURATION,parts:[]}];
function score(ctx,out) {
  // No music in this provisional draft.
}
function nsBase(g,S,heading,sub){
 g.scale(S.W/1080,S.H/1920);
 const grad=g.createLinearGradient(0,0,1080,1920);grad.addColorStop(0,'#10202d');grad.addColorStop(1,'#2c4150');g.fillStyle=grad;g.fillRect(0,0,1080,1920);
 const r=rng(71);for(let i=0;i<110;i++){let x=70+r()*940,y=340+r()*1130;g.fillStyle='rgba(238,225,198,'+(0.1+r()*0.3)+')';g.fillRect(x,y,1+r()*3,1+r()*3);}
 g.strokeStyle='#668196';g.lineWidth=2;g.strokeRect(60,80,960,1700);
 nsText(g,'NEOSANIYE  /  SPACE SCIENCE',90,155,28,'#e2aa58','left');
 nsText(g,heading,540,290,60,'#eee1c6');if (!NS_SPEECH.length) nsText(g,sub,540,1590,37,'#eee1c6');
}
function nsText(g,s,x,y,sz,c,align='center'){g.font='600 '+sz+'px sans-serif';g.textAlign=align;g.textBaseline='middle';g.fillStyle=c;g.fillText(s,x,y,900);}
function nsDisk(g,x,y,r,phase,rotation=0){
 g.save();g.translate(x,y);g.rotate(rotation);
 g.beginPath();g.arc(0,0,r,0,Math.PI*2);g.clip();
 g.fillStyle='#253847';g.fillRect(-r,-r,2*r,2*r);
 // Orthographic phase terminator, sampled horizontally along the sphere.
 let p=Math.max(0,Math.min(1,phase));g.beginPath();
 for(let j=0;j<=100;j++){let y=-r+2*r*j/100,h=Math.sqrt(Math.max(0,r*r-y*y));let x=h*(1-2*p);if(j===0)g.moveTo(x,y);else g.lineTo(x,y);}
 for(let j=100;j>=0;j--){let y=-r+2*r*j/100;g.lineTo(Math.sqrt(Math.max(0,r*r-y*y)),y);}g.closePath();
 const fill=g.createLinearGradient(-r,-r,r,r);fill.addColorStop(0,'#fff0d0');fill.addColorStop(1,'#b4a78c');g.fillStyle=fill;g.fill();
 const rand=rng(181);for(let i=0;i<68;i++){let xx=(rand()*2-1)*r,yy=(rand()*2-1)*r,rr=(0.025+rand()*0.09)*r;if(xx*xx+yy*yy>r*r*.9)continue;g.beginPath();g.arc(xx,yy,rr,0,Math.PI*2);g.fillStyle='rgba(52,50,47,0.17)';g.fill();g.strokeStyle='rgba(235,219,184,0.15)';g.lineWidth=2;g.stroke();}
 g.restore();g.strokeStyle='#8f9da5';g.lineWidth=3;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.stroke();
}
function nsHook(g,k,t,S){nsBase(g,S,'THE CHANGING MOON','Where does the missing part go?');nsDisk(g,540,910,350,0.15+0.76*(0.5+0.5*Math.sin(t*0.65-0.5)));nsText(g,'SAME MOON',540,1370,35,'#e2aa58');}
function nsLight(g,k,t,S){nsBase(g,S,'ONE SUNLIT HALF','Sunlight illuminates half the Moon.');nsDisk(g,680,930,285,.5,Math.PI);for(let i=0;i<7;i++){let y=690+i*80;let x=90+((t*130+i*70)%180);g.strokeStyle='#e2aa58';g.lineWidth=5;g.beginPath();g.moveTo(x,y);g.lineTo(x+100,y);g.lineTo(x+80,y-13);g.moveTo(x+100,y);g.lineTo(x+80,y+13);g.stroke();}nsText(g,'SUNLIGHT',220,550,35,'#e2aa58');}
function nsOrbit(g,k,t,S){nsBase(g,S,'A MOVING VIEWPOINT','Orbit changes our viewing angle.');const cx=570,cy=950,R=310;g.strokeStyle='#668196';g.setLineDash([14,15]);g.lineWidth=3;g.beginPath();g.arc(cx,cy,R,0,Math.PI*2);g.stroke();g.setLineDash([]);g.fillStyle='#4e7990';g.beginPath();g.arc(cx,cy,105,0,Math.PI*2);g.fill();g.fillStyle='#94b19f';g.beginPath();g.ellipse(cx-15,cy-20,45,20,-.5,0,Math.PI*2);g.fill();nsText(g,'EARTH',cx,cy+150,33,'#eee1c6');let a=-Math.PI/2+k*Math.PI*2;let mx=cx+Math.cos(a)*R,my=cy+Math.sin(a)*R;g.strokeStyle='#e2aa58';g.lineWidth=3;g.beginPath();g.moveTo(cx,cy);g.lineTo(mx,my);g.stroke();nsDisk(g,mx,my,64,.5,Math.PI);nsText(g,'SUNLIGHT FROM LEFT',540,500,31,'#e2aa58');nsText(g,'Not to scale',540,1430,26,'#b5c3cb');}
function nsPhases(g,k,t,S){nsBase(g,S,'FOUR PHASE VIEWS','A different portion comes into view.');let labels=['CRESCENT','FIRST QUARTER','FULL','LAST QUARTER'];let phases=[.18,.5,1,.5];for(let i=0;i<4;i++){let x=310+(i%2)*460,y=700+Math.floor(i/2)*520;g.globalAlpha=0.38+0.62*Math.min(1,Math.max(0,k*4.6-i));nsDisk(g,x,y,165,phases[i],i===3?Math.PI:0);nsText(g,labels[i],x,y+215,30,'#eee1c6');}g.globalAlpha=1;}
function nsReveal(g,k,t,S){nsBase(g,S,'THE MOON STAYS ROUND','Only our view of its lit half changes.');nsDisk(g,540,925,330,.1+.9*(.5-.5*Math.cos(Math.PI*k)));nsText(g,'LIGHT + VIEWING ANGLE',540,1390,36,'#e2aa58');}

// Phrase-level captions follow individually generated and measured narration clips.
// Draw after the scene with a phone-safe margin, away from the Shorts action buttons.
function nsCaption(g,t,S) {
 const c=NS_SPEECH.find(x=>t>=x.start&&t<x.end);
 if(!c)return;
 g.save();g.setTransform(S.W/1080,0,0,S.H/1920,0,0);
 g.font='600 42px sans-serif';g.textAlign='center';g.textBaseline='middle';
 const words=c.text.split(' '),lines=[];let row='';
 for(const w of words){let next=row?row+' '+w:w;if(g.measureText(next).width>750&&row){lines.push(row);row=w;}else row=next;}
 if(row)lines.push(row);
 const y=1515, h=lines.length*55+34;
 g.fillStyle='rgba(12,24,34,0.92)';g.fillRect(95,y-20,820,h);
 g.fillStyle='#fff4dd';lines.forEach((line,i)=>g.fillText(line,505,y+18+i*55));
 g.restore();
}
