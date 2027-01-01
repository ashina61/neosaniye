import fs from 'node:fs'
import {execFileSync as run} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import {validate,streams,digest} from './checks.mjs'

process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const read=p=>fs.readFileSync(p,'utf8')
const episodes=JSON.parse(read('briefs.json'))
const review=JSON.parse(read('review.json'))
validate(episodes,review)
const [selector,step='list']=process.argv.slice(2)
const selected=episodes.filter(b=>['all',b.id,b.format].includes(selector))
if(!selected.length)throw Error('Choose all, A/B/C or an episode id')
if(!['list','stills','voice','draft','qc','final-qc'].includes(step))throw Error('Unknown stage')

function report(dir,b,file,final){
 const probe=JSON.parse(run('ffprobe',['-v','error','-show_streams','-of','json',file]))
 streams(probe.streams,final,b.cuts.at(-1))
 const timing=dir+'/audio/narration-timing.json'
 if(fs.existsSync(timing))b.cuts=JSON.parse(read(dir+'/audio/cuts.json'))
 const voiced=fs.existsSync(timing) && JSON.parse(read(timing)).captions.length===10 && JSON.parse(read(timing)).captions.every((c,i)=>
   c.text===b.beats[i]&&c.start>=b.cuts[i]&&c.end<=b.cuts[i+1])
 const log=read(dir+'/logs/make-'+(final?'final':'draft')+'.log')
 const master=log.split('\n').find(l=>l.includes('re-measured from')&&l.includes(file.split('/').pop()))
 const qc={id:b.id,file,master,voiced,queue:false,status:'HOLD',review:[
   'Check the first two seconds at phone size and follow the mechanism.',
   'Verify captions clear the controls and match speech. Check scientific caveats.',
   'Listen on headphones and phone for clicks, ducking and intelligibility.',
   'Review native QC, source notes, licensing and independent viewer notes before approval.'
 ]}
 fs.writeFileSync(dir+'/review/pilot-QC.json',JSON.stringify(qc,null,2))
 console.log(qc)
 const values=master?.match(/I=([-\d.]+) LUFS.*true peak=([-\d.]+)/)
 if(!values||Math.abs(Number(values[1])+14)>1||Number(values[2])>-1)throw Error('Inspect master')
 if((final||process.env.REQUIRE_VOICE==='1')&&!voiced)throw Error('No verified narration')
}

fs.mkdirSync('../../productions',{recursive:true})
for(const b of selected){
 const dir='../../productions/science-'+b.id
 const path=dir+'/film.html'
 console.log(b.format,b.id,b.title)
 if(step==='list')continue
 if(step==='qc'||step==='final-qc'){
   const final=step==='final-qc'
   const prefix=final?'final':'draft'
   const files=fs.readdirSync(dir+'/renders').filter(f=>new RegExp('^'+prefix+'-v[0-9]+[.]mp4$').test(f))
   files.sort((a,b)=>a.localeCompare(b,'en',{numeric:true}))
   if(!files.length)throw Error('Render required')
   report(dir,b,dir+'/renders/'+files.at(-1),final)
   continue
 }
 const template=read('../../cinecode/templates/quick/film.html')
 const film=template.replace('const VO = [];','const NS_SPEECH = [];\nconst VO = [];').replace('Untitled',b.title).replace("|| 'cinematic-realistic'","|| 'anime-cel'")
   .replace('DURATION = 8','DURATION = '+b.cuts.at(-1)).replace("lang: 'tr'","lang: 'en'")
   .replace(/const SCENES = \[[\s\S]*?(?=\/\/ ===+ HELPERS \(picture\))/,()=> 'const episode='+JSON.stringify(b)+'\n'+read('scene.js'))
 if(!film.includes('const episode='))throw Error('Unsupported CineCode starter')
 const native=(...args)=>run('python3',['tools/make.py',...args],{cwd:dir,stdio:'inherit',env:{...process.env,CINECODE_NO_OPEN:'1'}})
 const stamp=dir+'/review/checked.json'
 if(step==='stills'){
   if(!fs.existsSync(dir))run('python3',['../cinecode/scripts/init_film.py','science-'+b.id,'--quick'],{cwd:'../../productions'})
   if(![template,film].includes(read(path)))throw Error('Preserve existing film')
   fs.writeFileSync(path,film)
   const state=dir+'/STATE.md'
   if(!read(state).includes('## Science pilot card')){
     fs.appendFileSync(state,[
       '', '## Science pilot card', b.title, b.assumption, b.tone,
       'Pace: through to draft only. Purpose: cinematic science demonstration.',
       'Sound design: synthetic by choice for the digital diagram display. A quiet tick follows each changed label. The swipes mark changes in the display, never environmental audio in space.',
       'No music. No field recordings. Listen to provisional narration before approval.',
       'Ending: hold the result for two seconds after the punchline.',
       'See review/card.json for sources, shot labels and planned timing. Measured cues in audio/cuts.json supersede planned cuts.'
     ].join('\n')+'\n')
   }
   const audit=b.labels.map((label,i)=>b.cuts[i]+'s '+label+' / ambient bed and diagram marker')
   fs.writeFileSync(dir+'/review/sound-audit.md',audit.join('\n')+'\nOriginal Web Audio. Check spot effects against motion. No recorded samples or music.\n')
   fs.writeFileSync(dir+'/review/card.json',JSON.stringify({brief:b,sources:review[b.id]},null,2))
   native('stills','--at',b.cuts.slice(0,-1).map((start,i)=>(start+b.cuts[i+1])/2).join(','))
   fs.writeFileSync(stamp,JSON.stringify([digest(film),digest(film)]))
   continue
 }
 const [source,current]=JSON.parse(read(stamp))
 if(source!==digest(film)||current!==digest(read(path)))throw Error('Review stills again')
 if(step==='voice'){
   if(source!==current)throw Error('Voice already prepared')
   run('python3',['voice.py',b.id],{stdio:'inherit'})
   const actual=JSON.parse(read(dir+'/audio/cuts.json'))
   const audit=b.labels.map((label,i)=>actual[i].toFixed(3)+'s '+label+' / ambience and display tick')
   fs.writeFileSync(dir+'/review/sound-audit.md',audit.join('\n')+'\nReview transitions against the corresponding display changes.\n')
   fs.writeFileSync(stamp,JSON.stringify([source,digest(read(path))]))
 }else{
   if(fs.existsSync(dir+'/renders/draft-v1.mp4'))throw Error('Review existing draft before another render')
   native('draft','--workers','2')
 }
}
