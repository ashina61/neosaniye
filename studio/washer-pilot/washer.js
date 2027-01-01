// Native Quick scenes use the original render sequence, one source frame per two ticks.
const plates = [], marks = {}
function readImage(url) {
  const im = new Image()
  im.src = url
  return im
}
for(let j=0;j<536;j++) plates.push(readImage('assets/frames/'+String(j).padStart(4,'0')+'.jpg'))
for(const key of ['accent','ink']) marks[key]=readImage('assets/example/logo-'+key+'.png')
const loaded=Promise.all([...plates,...Object.values(marks)].map(im=>im.decode()))
const SCENES=studio.shots.map(([action,f,n])=>({action,chapter:'C1',from:f/24,to:(f+n)/24,draw:washerShot}))
const ROOM={secs:.28,decay:3,tone:4200}
const SFX=[]
const ARRANGEMENT=[{section:'mechanism',from:0,to:DURATION,parts:[]}]
function score(){
}
function washerShot(g,k,t){
  // The motion stays in sync, then the final glass remains on screen.
  const f=Math.min(1071,Math.round(t*24))
  const c=studio.cards.find(s=>s.t0<=t && t<s.t1)
  const smooth=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)}
  const cream='#f0ecda',gold='#ffc44c'
  g.save()
  g.scale(W/1080,H/1920)
  g.drawImage(plates[Math.floor(f/2)],0,0,1080,1920)
  const shade=g.createLinearGradient(0,0,0,1920)
  for(const [y,a] of [[0,.9],[230,.87],[450,.54],[555,0],[1300,0],[1550,.78],[1920,.8]]){
    shade.addColorStop(y/1920,'rgba(2,13,23,'+a+')')
  }
  g.fillStyle=shade
  g.fillRect(0,0,1080,1920)
  function words(msg,x,y,size,ink,align='center',width=940){
    g.textAlign=align
    g.textBaseline='middle'
    do{g.font='bold '+size--+'px "DejaVu Sans",sans-serif'}while(g.measureText(msg).width>width && size>26)
    g.lineJoin='round';g.strokeStyle='#000915bb';g.lineWidth=6;g.strokeText(msg,x,y+2)
    g.fillStyle=ink;g.fillText(msg,x,y)
  }
  for(const [key,tint] of [['ink',cream],['accent',gold]]){
    const m=document.createElement('canvas')
    m.width=124;m.height=94
    const ctx=m.getContext('2d')
    ctx.drawImage(marks[key],0,0,124,94)
    ctx.globalCompositeOperation='source-in';ctx.fillStyle=tint;ctx.fillRect(0,0,124,94)
    g.drawImage(m,83,105)
  }
  g.globalAlpha=smooth((t-.4)/.4)*(1-smooth((t-2.4)/.5))+smooth((t-(DURATION-3.2))/.5)
  if(g.globalAlpha>.01)words('NeoSaniye',231,152,49,cream,'left')
  g.globalAlpha=1
  if(c){
    const color='rgb('+c.color.join(',')+')'
    const show=c.t0===0||c.still?1:smooth((t-c.t0)/.22)
    const y=16*(1-show)
    g.globalAlpha=show
    words(c.tag,958,152,34,color,'right',390)
    words(c.a,540,300+y,92,cream)
    words(c.b,540,397+y,c.small||58,color)
    const point=studio.anchors[f][c.anchor]
    if(point){
      const [ax,ay]=[Math.max(50,Math.min(1020,point[0])),Math.max(470,Math.min(1380,point[1]))]
      const side=c.side||(ax<560?100:936)
      const points=[[ax,ay],[ay>1290?ax:side,ay],[ay>1290?ax:side,1404],[508,1404],[508,1440]]
      const lengths=points.slice(1).map(([x,y],i)=>Math.hypot(x-points[i][0],y-points[i][1]))
      let remaining=lengths.reduce((a,b)=>a+b)*smooth((t-c.t0)/.42)
      g.beginPath();g.moveTo(ax,ay)
      for(let i=0;i<4&&remaining>0;i++){
        const u=Math.min(1,remaining/(lengths[i]||1))
        g.lineTo(...points[i].map((v,j)=>v+u*(points[i+1][j]-v)))
        remaining-=lengths[i]
      }
      g.lineWidth=10;g.strokeStyle='#041223bb';g.stroke()
      g.lineWidth=4;g.strokeStyle=color;g.stroke()
      g.beginPath();g.arc(ax,ay,12,0,2*Math.PI);g.fillStyle=color;g.fill()
    }
    let label=c.label
    if(label==='speed'){
      const ratio=Math.round(10*(1+smooth((t-c.t0-.45)/1.1)))/10
      label='Speed '+ratio.toFixed(1)+'×   Pull '+(ratio*ratio).toFixed(1)+'×'
    }
    if(label)words(label,508,1508,62,color,'center',820)
  }
  g.globalAlpha=1;g.fillStyle='#5c7482';g.fillRect(94,1642,852,7)
  g.fillStyle=gold;g.fillRect(94,1642,852*t/DURATION,7)
  g.restore()
}
