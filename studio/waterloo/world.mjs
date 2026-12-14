// Original historical miniature / editorial reconstruction. Not archival footage.
import { EASE, apply } from './camera.mjs';
const shot=Number(q.get('shot')||1);
scene.background=new THREE.Color('#827f70');scene.fog=new THREE.FogExp2('#a49b83',.015);
const light=new THREE.DirectionalLight('#ffe2ac',3.1);light.position.set(-12,18,10);light.castShadow=true;light.shadow.mapSize.set(2048,2048);Object.assign(light.shadow.camera,{left:-15,right:15,top:15,bottom:-15,far:70});light.shadow.normalBias=.035;
scene.add(light,new THREE.HemisphereLight('#b8d4ea','#514a34',1.5));
const mat=(color,roughness=.82,metalness=0)=>new THREE.MeshStandardMaterial({color,roughness,metalness});
const land=mat('#777854'), sand=mat('#c0aa7d'), gold=mat('#e3b762',.4,.45), dark=mat('#252e36'), navy=mat('#344e70'), red=mat('#9b443e'), ivory=mat('#e1d5b4'), black=mat('#3c3f43');
const group=new THREE.Group();scene.add(group);
function mesh(parent,g,m,x=0,y=0,z=0){const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;parent.add(o);return o;}
const box=(p,w,h,d,x,y,z,m)=>mesh(p,new THREE.BoxGeometry(w,h,d),m,x,y,z);
const cyl=(p,r,h,x,y,z,m)=>mesh(p,new THREE.CylinderGeometry(r,r,h,12),m,x,y,z);
const ball=(p,r,x,y,z,m)=>mesh(p,new THREE.SphereGeometry(r,16,12),m,x,y,z);
const moving=[];
const base=mesh(scene,new THREE.PlaneGeometry(90,90),shot===2||shot===3?mat('#234a58'):land);base.rotation.x=-Math.PI/2;base.position.y=-.09;
function terrain(){const geo=new THREE.PlaneGeometry(36,34,54,54);geo.rotateX(-Math.PI/2);const p=geo.attributes.position;
 for(let i=0;i<p.count;i++){let x=p.getX(i),z=p.getZ(i);p.setY(i,.1+.36*Math.sin(x*.27)*Math.cos(z*.21)+.13*Math.sin(z*.63+x*.22));}geo.computeVertexNormals();mesh(group,geo,land);}
function token(x,z,m){const o=new THREE.Group();group.add(o);o.position.set(x,.25,z);cyl(o,.39,.14,0,.08,0,dark);box(o,.47,.57,.33,0,.43,0,m);ball(o,.16,0,.84,0,ivory);cyl(o,.18,.18,0,1.01,0,black);return o;}
function line(points,color,r=.06){return mesh(group,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points.map(p=>new THREE.Vector3(...p))),40,r,8,false),new THREE.MeshBasicMaterial({color}));}
function flag(x,z,m){const o=new THREE.Group();group.add(o);o.position.set(x,.1,z);cyl(o,.045,3.8,0,1.9,0,gold);const g=new THREE.PlaneGeometry(1.85,1.1,18,10);const banner=mesh(o,g,new THREE.MeshStandardMaterial({color:m,side:THREE.DoubleSide,roughness:.85}),.97,3.1,0);o.userData.banner=banner;return o;}
function card(x,z,heading,detail){const c=document.createElement('canvas');c.width=768;c.height=512;const g=c.getContext('2d');g.fillStyle='#d6c29a';g.fillRect(0,0,768,512);g.strokeStyle='#826a44';g.lineWidth=7;g.strokeRect(24,24,720,464);g.fillStyle='#362d24';g.textAlign='center';g.font='bold 56px Georgia';g.fillText(heading,384,125,670);g.font='30px Georgia';g.fillText(detail,384,190,660);for(let i=0;i<5;i++){g.fillStyle='#8d7959';g.fillRect(115,245+i*32,540-i*39,5);}const tx=new THREE.CanvasTexture(c);tx.colorSpace=THREE.SRGBColorSpace;const o=mesh(group,new THREE.PlaneGeometry(6,4),new THREE.MeshBasicMaterial({map:tx,side:THREE.DoubleSide}),x,.3,z);o.rotation.x=-Math.PI/2;return o;}
function mapShape(pts,m){let s=new THREE.Shape();pts.forEach(([x,y],i)=>i?s.lineTo(x,y):s.moveTo(x,y));s.closePath();const o=mesh(group,new THREE.ExtrudeGeometry(s,{depth:.18,bevelEnabled:false}),m,0,.25,0);o.rotation.x=-Math.PI/2;return o;}
if(shot===1||shot===4||shot===5||shot===6){terrain();}
if(shot===1){for(let j=0;j<3;j++)for(let i=0;i<6;i++)moving.push(token((i-2.5)*.95,2+j*.95,navy));moving.push(flag(-3.9,2,'#344e70'));moving.push(flag(3.9,2,'#9b443e'));}
if(shot===2){mapShape([[-7,-5],[-2,-6],[1,-4],[1,-1],[5,1],[5,5],[1,6],[-4,4],[-6,1]],sand);mapShape([[3,-3],[4,-3],[4.5,-2],[3.5,-1.7]],ivory);
 const route=new THREE.CatmullRomCurve3([[4,.5,2.3],[2,.5,1],[.4,.5,-1.3],[-1,.5,-4]].map(p=>new THREE.Vector3(...p)));group.userData.route=route;line([[4,.5,2.3],[2,.5,1],[.4,.5,-1.3],[-1,.5,-4]],'#e4b86a',.07);moving.push(ball(group,.36,4,.5,2.3,gold));}
if(shot===3){for(let i=0;i<3;i++){const o=card(0,(i-1)*4.1,['FRANCE','ALLIED POWERS','PRUSSIA'][i],['Napoleon','Wellington','Blücher'][i]);moving.push(o);}}
if(shot===4){for(let j=0;j<3;j++)for(let i=0;i<6;i++)moving.push(token((i-2.5)*1.05,-4+j*.9,navy));for(let j=0;j<2;j++)for(let i=0;i<6;i++)moving.push(token((i-2.5)*1.05,3+j*.9,red));moving.push(flag(-4,-2,'#344e70'));}
if(shot===5){for(let j=0;j<2;j++)for(let i=0;i<6;i++)moving.push(token((i-2.5)*1.1,-1+j*1.1,red));moving.push(flag(-3.7,0,'#9b443e'));for(let i=0;i<6;i++)box(group,.85,.45,1.5,(i-2.5)*.95,.2,3.1,dark);}
if(shot===6){for(let j=0;j<3;j++)for(let i=0;i<5;i++)moving.push(token((i-2)*.95+3,1+j*.95,black));for(let i=0;i<8;i++)moving.push(token((i-3.5)*.85-1,-3,red));moving.push(flag(5,1,'#333b43'));}
if(shot===7){moving.push(card(0,-1.9,'22 JUNE 1815','Abdication'));const crown=new THREE.Group();group.add(crown);crown.position.set(0,.5,2.4);cyl(crown,1.15,.25,0,.15,0,gold);for(let i=0;i<8;i++){let a=i*Math.PI/4;mesh(crown,new THREE.ConeGeometry(.26,.8,5),gold,Math.cos(a)*.93,.6,Math.sin(a)*.93);}moving.push(crown);}
if(shot===8){const globe=ball(group,2.55,0,2.9,0,mat('#31596b'));const wire=new THREE.LineSegments(new THREE.WireframeGeometry(new THREE.SphereGeometry(2.58,18,12)),new THREE.LineBasicMaterial({color:'#d0bd91',transparent:true,opacity:.35}));globe.add(wire);moving.push(globe);for(let i=0;i<5;i++){const ring=mesh(group,new THREE.TorusGeometry(3.2,.04,8,64),gold,0,2.9,0);ring.rotation.x=.65+i*.45;moving.push(ring);}}
const home=moving.map(o=>o.position.clone());
function waveFlags(t){moving.forEach(o=>{const b=o.userData.banner;if(!b)return;const p=b.geometry.attributes.position;for(let i=0;i<p.count;i++)p.setZ(i,.15*Math.sin(p.getX(i)*5-t*4)*((p.getX(i)+.925)/1.85));p.needsUpdate=true;b.geometry.computeVertexNormals();});}
const setTime=(t,frame)=>{const u=Math.min(1,t/DURATION),e=EASE.inertia(u);waveFlags(t);
 if(shot===1||shot===4||shot===5||shot===6){moving.forEach((o,i)=>{const p=home[i];const flag=!!o.userData.banner;const dx=shot===6&&i<15?-3.6*e:shot===1?.35*Math.sin(t*2+i):0;const dz=shot===4?(i<18?2.5*e:-.65*e):shot===5?-.75*e:shot===1?-2.9*u:0;o.position.set(p.x+dx,p.y+(flag?0:.09*Math.abs(Math.sin(t*5+i))),p.z+dz);});}
 if(shot===2)moving[0].position.copy(group.userData.route.getPoint(.04+.91*e));
 if(shot===3)moving.forEach((o,i)=>{o.position.x=(i-1)*2.6*(1-e)+.5*Math.sin(t*1.5+i);o.rotation.z=.08*Math.sin(t+i);});
 if(shot===7){moving[0].position.x=-1.4*(1-e);moving[1].rotation.y=t*.55;moving[1].rotation.z=-.65*e;moving[1].position.y=.6-.25*e;}
 if(shot===8){moving[0].rotation.y=t*.6;moving.slice(1).forEach((o,i)=>{o.rotation.y=i*.7+t*.28;o.scale.setScalar(.9+.12*Math.sin(t*2+i));});}
 const pos=shot===1?[7,8,12]:shot===2?[.5,18,11]:shot===3?[1.2,17,13]:shot===4?[7,14,15]:shot===5?[7,7,12]:shot===6?[3,15,16]:shot===7?[4,11,13]:[6,6,14];
 apply(camera,{position:pos,target:shot===8?[0,2.8,0]:[0,.6,0],fov:shot===2||shot===3?48:43});};
