import {test} from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {validate,streams} from './checks.mjs'
const load=name=>JSON.parse(fs.readFileSync(new URL(name+'.json',import.meta.url)))
test('reviewed batch',()=>validate(load('briefs'),load('review')))
for(const [name,mutate] of Object.entries({
 duplicate:b=>b[0].title=b[1].title,
 source:b=>delete b[2].url,
 uncertainty:b=>delete b[2].assumption,
 drift:b=>b[3].beats[4]='Changed claim',
 cadence:b=>b[4].cuts[1]=5,
 coverage:(_,r)=>r.sky.claims.pop(),
 schema:b=>delete b[5].reveal,
 balance:b=>b[0].format='C'
}))test(name,()=>{
 const b=load('briefs'),r=load('review')
 mutate(b,r)
 assert.throws(()=>validate(b,r))
})
const a={codec_type:'audio',duration:'30',start_time:'0'}
const v={...a,codec_type:'video',width:540,height:960,avg_frame_rate:'24/1'}
test('reject absent audio, wrong duration, drift and upscaled draft metadata',()=>{
 streams([v,a])
 for(const pair of [[v],[a,{...v,duration:20}],[v,{...a,start_time:1}],[a,{...v,width:1080}]]){
   assert.throws(()=>streams(pair))
 }
 assert.throws(()=>streams([v,a],true))
 streams([{...v,width:1080,height:1920},a],true)
})
