const nsLayers=['ink','accent'].map(key=>{
 const img=new Image();img.src='assets/logo-'+key+'.png';return img
})
const nsCache=new Map()
function nsLayer(n,color){
 const key=n+color
 if(!nsCache.has(key)){
  const canvas=document.createElement('canvas');canvas.width=384;canvas.height=290
  const g=canvas.getContext('2d');g.drawImage(nsLayers[n],0,0)
  g.globalCompositeOperation='source-in';g.fillStyle=color;g.fillRect(0,0,384,290)
  nsCache.set(key,canvas)
 }
 return nsCache.get(key)
}
function nsBrand(c,t,day){
 const ease=x=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)}
 const reveal=ease((t-.06)/.48)
 const title=ease((t-.43)/.42)*(1-ease((t-2.27)/.5))+ease((t-27.5)/.55)
 const ink=day?'#081b2b':'#faf7e8',accent=day?'#a34100':'#ffc149'
 c.save();c.translate(83,105);c.globalAlpha=.77+.23*title
 c.save();c.beginPath();c.rect(0,0,124*reveal,96);c.clip()
 c.drawImage(nsLayer(0,ink),0,0,124,93.65);c.restore()
 const pop=ease((t-.33)/.25)+.32*Math.exp(-(((t-.58)/.115)**2))+.36*Math.exp(-(((t-27.67)/.15)**2))
 c.save();c.translate(79,52);c.scale(pop,pop)
 c.drawImage(nsLayer(1,accent),-79,-52,124,93.65);c.restore()
 if(title>0){
 c.beginPath();c.rect(144,0,307*title,96);c.clip()
 c.font='bold 49px "DejaVu Sans"';c.textAlign='left';c.fillStyle=ink
 c.fillText('NeoSaniye',148-24*(1-title),65)
 }
 c.restore()
}
