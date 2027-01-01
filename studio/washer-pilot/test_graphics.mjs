// Frame-level check of the real label function without a browser dependency.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import vm from 'node:vm'
import test from 'node:test'

test('ratio and pull agree at every animation tick',()=>{
  const source=fs.readFileSync(new URL('washer.js',import.meta.url),'utf8')
  class StubImage{decode(){return Promise.resolve()}}
  const labels=[]
  const ctx=new Proxy({
    createLinearGradient:()=>({addColorStop(){}}),
    measureText:()=>({width:30}),
    fillText:s=>{if(s.startsWith('Speed '))labels.push(s)}
  },{get:(target,name)=>target[name]??(()=>{})})
  const context=vm.createContext({
    Image:StubImage,W:540,H:960,DURATION:46,
    document:{createElement:()=>({getContext:()=>ctx})},
    studio:{shots:[],cards:[{t0:18,t1:21.5,label:'speed',color:[255,122,84],a:'Speed',b:'Force',tag:'OFFSET'}],
      anchors:Array.from({length:1072},()=>({}))}
  })
  vm.runInContext(source,context)
  for(let n=432;n<516;n++)context.washerShot(ctx,0,n/24)
  assert.equal(labels.length,84)
  for(const label of labels){
    const [speed,force]=label.match(/[0-9]+[.][0-9]+/g).map(Number)
    assert.equal(force,Number((speed*speed).toFixed(1)))
  }
  assert.match(labels.at(-1),/2\.0×   Pull 4\.0×/)
})
