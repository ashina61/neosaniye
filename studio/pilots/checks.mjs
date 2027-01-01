import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'

export const digest=value=>createHash('sha256').update(JSON.stringify(value)).digest('hex')
const key=s=>s.toLowerCase().replace(/[^a-z0-9]/g,'')
export function validate(batch,review){
 const used=new Set(review.previous.map(key))
 const schemas={A:['premise','assumption'],B:['input','output'],C:['observation','reveal']}
 for(const format of Object.keys(schemas))assert.equal(batch.filter(b=>b.format===format).length,2)
 assert.equal(batch.length,6)
 for(const b of batch){
   assert.match(b.id,/^[a-z]+$/)
   assert.match(b.url,/^https:\/\/(science|www1?\.grc|spaceplace)\.nasa\.gov\//)
   for(const field of [...schemas[b.format],'tone','assumption','proof'])assert.ok(b[field]?.trim())
   for(const name of new Set([b.id,b.title,b.beats[0],b.beats.join(' ')].map(key))){
     assert(!used.has(key(name)),'Repeated title, hook, episode or script')
     used.add(key(name))
   }
   assert.equal(b.cuts.length,11)
   assert(b.cuts[0]===0&&b.cuts[10]>=25&&b.cuts[10]<=35)
   b.cuts.slice(1).forEach((end,i)=>assert(end-b.cuts[i]>=2&&end-b.cuts[i]<=4))
   assert.equal(b.labels.length,10)
   assert.equal(b.beats.length,10)
   const receipt=review[b.id]
   assert(receipt?.claims?.length,'Missing source review')
   const covered=new Set(receipt.fiction)
   for(const {beats,evidence} of receipt.claims){
     assert(evidence.trim() && beats.length)
     for(const n of beats)covered.add(n)
   }
   for(let n=1;n<=10;n++)assert(covered.has(n),'Unreferenced beat')
   const {hash,...notes}=receipt
   assert.equal(hash,digest([b,notes]),'Recheck evidence and uncertainties after edits')
 }
}
export function streams(data,final=false,seconds=30){
 const video=data.find(s=>s.codec_type==='video'),audio=data.find(s=>s.codec_type==='audio')
 assert(video&&audio,'Missing picture or sound')
 assert.equal(video.width,final?1080:540)
 assert.equal(video.height,final?1920:960)
 assert.equal(video.avg_frame_rate,'24/1')
 assert(Math.abs(video.duration-seconds)<.05 && Math.abs(video.duration-audio.duration)<.08)
 assert(Math.abs(video.start_time-audio.start_time)<.05)
}
