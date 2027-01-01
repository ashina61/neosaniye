import fs from 'node:fs'
import assert from 'node:assert/strict'
const briefs=JSON.parse(fs.readFileSync(new URL('briefs.json',import.meta.url)))
const header='episode,format,age_hours,views,engaged_views,avg_percent_viewed,subscribers_gained'
const keys=[24,72].flatMap(age=>briefs.map(b=>[b.id,b.format,age].join(',')))
if(!process.argv[2]){
 console.log(header)
 for(const k of keys)console.log(k+',,,,')
}else{
 const [head,...rows]=fs.readFileSync(process.argv[2],'utf8').trim().split(/\r?\n/)
 assert.equal(head,header)
 const seen=new Set()
 const results=[]
 for(const row of rows){
   const values=row.split(',')
   const key=values.slice(0,3).join(',')
   assert(keys.includes(key)&&!seen.has(key)&&values.length===7,'Unknown or duplicate age / episode')
   seen.add(key)
   if(values.slice(3).every(x=>!x))continue
   assert(values.slice(3).every(x=>/^\d+(\.\d+)?$/.test(x)&&Number.isFinite(+x)),'Enter all four numeric fields')
   const [views,engaged,pct,subs]=values.slice(3).map(Number)
   assert([views,engaged,subs].every(Number.isInteger)&&engaged<=views)
   results.push([row,views?(1000*subs/views).toFixed(2):'NA'])
 }
 console.log(header+',subscribers_per_1000_views')
 for(const pair of results.sort((a,b)=>keys.indexOf(a[0].split(',').slice(0,3).join(','))-keys.indexOf(b[0].split(',').slice(0,3).join(','))))console.log(pair.join(','))
}
