const ARRANGEMENT=[
 {section:'opening',from:0,to:CUES[2],parts:['atmosphere','pulse']},
 {section:'scale',from:CUES[2],to:CUES[4],parts:['atmosphere','pulse','detail']},
 {section:'tension',from:CUES[4],to:CUES[7],parts:['atmosphere','pulse']},
 {section:'resolution',from:CUES[7],to:DURATION,parts:['atmosphere','detail']}
];
function score(ctx,out){
 // Original continuous CineCode synthesis, sparse under dialogue; no external song.
 const progression=['Dm','Bb','F','Csus2'];
 for(let b=0;bar(b)<DURATION-.9;b++){
  const at=bar(b),len=Math.min(2.5,DURATION-at);if(len<.85)continue;
  pad(ctx,out,at,len,chord(progression[Math.floor(b/2)%4],3,{open:true}),.014);
 }
 for(const at of beats('pulse',60/BPM*2))if(at<DURATION-1.4)pluck(ctx,out,at,hz('D3'),.020);
 for(const at of beats('detail',60/BPM*4))if(at<DURATION-1.4)pluck(ctx,out,at,hz('A4'),.012);
}
