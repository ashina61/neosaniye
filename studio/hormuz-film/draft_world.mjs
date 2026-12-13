// Story-specific world for the native CineCode Film-mode starter.
// No changes to capture, looks, camera or post-processing engines.
import { EASE, apply, orbit, handheld } from './camera.mjs';
const bg = new THREE.Color('#91a9b4');
scene.background = bg;
scene.fog = new THREE.FogExp2('#a4b9bd', .012);
const key = new THREE.DirectionalLight('#ffe2ad', 3.1);
key.position.set(-18,24,12);
key.castShadow=true; key.shadow.mapSize.set(2048,2048);
Object.assign(key.shadow.camera,{left:-15,right:15,top:15,bottom:-15,far:80});
scene.add(key,new THREE.HemisphereLight('#c6e7ff','#725d46',1.65));
const mat=(color,roughness=.75,metalness=0)=>new THREE.MeshStandardMaterial({color,roughness,metalness});
const rust=mat('#943f32',.65,.2), hull=mat('#223b46',.44,.36), deck=mat('#9f7660'), ivory=mat('#e3e5d9'), dark=mat('#182f39'), pipe=mat('#aaa59a',.4,.6);
function mesh(parent,geometry,material,x,y,z){const m=new THREE.Mesh(geometry,material);m.position.set(x,y,z);m.castShadow=true;m.receiveShadow=true;parent.add(m);return m;}
function box(parent,w,h,d,x,y,z,m){return mesh(parent,new THREE.BoxGeometry(w,h,d),m,x,y,z);}
const seaGeo=new THREE.PlaneGeometry(150,150,72,72);seaGeo.rotateX(-Math.PI/2);
const sea=mesh(scene,seaGeo,mat('#286d7f',.32,.18),0,0,0);sea.castShadow=false;
const ship=new THREE.Group();scene.add(ship);
const outline=new THREE.Shape();
outline.moveTo(-1.25,4.6);outline.lineTo(1.25,4.6);outline.lineTo(1.5,3.7);outline.lineTo(1.5,-3.2);outline.quadraticCurveTo(1.1,-4.8,0,-5.5);outline.quadraticCurveTo(-1.1,-4.8,-1.5,-3.2);outline.lineTo(-1.5,3.7);outline.closePath();
function hullPart(y,depth,m){const geo=new THREE.ExtrudeGeometry(outline,{depth,bevelEnabled:true,bevelSegments:2,steps:1,bevelSize:.10,bevelThickness:.09,curveSegments:16});const o=mesh(ship,geo,m,0,y,0);o.rotation.x=Math.PI/2;return o;}
hullPart(.38,.43,rust);hullPart(.83,.42,hull);hullPart(.96,.08,deck);
box(ship,2.25,.7,1.4,0,1.4,3.1,ivory);box(ship,2.45,.48,.85,0,2,3.05,ivory);
for(let i=0;i<7;i++)box(ship,.24,.19,.035,-.99+i*.33,2.04,2.61,dark);
box(ship,.4,.9,.43,.67,2.25,3.6,rust);box(ship,.13,1.4,.13,-.5,2.45,3.1,pipe);
for(let j=0;j<6;j++){let z=-3.25+j*.91;for(let side of [-1,1]){box(ship,.88,.16,.65,side*.67,1.11,z,deck);mesh(ship,new THREE.CylinderGeometry(.19,.19,.14,16),pipe,side*.67,1.28,z);}}
for(let side of [-1,1]){box(ship,.055,.055,7.9,side*1.36,1.24,-.05,pipe);for(let j=0;j<18;j++)box(ship,.04,.27,.04,side*1.36,1.11,-3.8+j*.45,pipe);}
box(ship,.17,.17,6.6,0,1.2,-.45,pipe);
const wakes=[];const foamMat=new THREE.MeshBasicMaterial({color:'#dbf4ef',transparent:true,opacity:.7,depthWrite:false});
for(let i=0;i<26;i++){const o=mesh(scene,new THREE.PlaneGeometry(.08,.6),foamMat.clone(),0,.04,0);o.rotation.x=-Math.PI/2;o.castShadow=false;wakes.push(o);}
const coastMat=mat('#a79070',.99);
for(let side of [-1,1]){
 const geom=new THREE.PlaneGeometry(35,100,32,80);geom.rotateX(-Math.PI/2);const p=geom.attributes.position;
 for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),edge=Math.max(0,(side*x+17.5)/35);p.setY(i,Math.pow(edge,.7)*(2.6+1.2*Math.sin(z*.27)+.8*Math.cos(x*.47+z*.13))-.25);}
 geom.computeVertexNormals();mesh(scene,geom,coastMat,side*28,0,0);
}
const pos=seaGeo.attributes.position;
const maritimeTime=(t,frame)=>{
 const u=Math.min(1,t/DURATION),e=EASE.inertia(u);
 ship.position.set(-.35+.65*e,.035*Math.sin(t*2),4-8*e);
 ship.rotation.z=.012*Math.sin(t*1.6);
 for(let i=0;i<pos.count;i++){let x=pos.getX(i),z=pos.getZ(i);pos.setY(i,.045*Math.sin(x*.9+z*.44-t*2)+.023*Math.sin(z*1.8-x*.4+t*1.6));}
 pos.needsUpdate=true;seaGeo.computeVertexNormals();
 wakes.forEach((m,i)=>{let a=(t*.62+Math.floor(i/2)/13)%1,side=i%2?1:-1;m.position.set(ship.position.x+side*(.34+a*2.6),.085,ship.position.z+4.6+a*7);m.rotation.z=side*.33;m.scale.set(1+a*1.8,1+a*2,1);m.material.opacity=(1-a)*.55;});
 const target=[ship.position.x,.7,ship.position.z-.6];
 const overhead=q.get('shot')==='atlas';
 const position=overhead?orbit(target,e,23,12,24,31):orbit(target,e,14,36,53,7.5);
 apply(camera,{position,target,fov:overhead?47:43,...handheld(t,.4,SEED)});
};

 // Draft worlds: separate subject and composition per beat; native Film mode owns rendering.
const shot=Number(q.get('shot')||1), chart=new THREE.Group();scene.add(chart);
const amber=mat('#dcac58',.55,.12), pale=mat('#e6d6b6'), blue=mat('#327c89'), steel=mat('#7a9ea0'), red=mat('#b75847');
const moving=[];
function cube(w,h,d,x,y,z,m,parent=chart){return box(parent,w,h,d,x,y,z,m);}
function sphere(r,x,y,z,m,parent=chart){return mesh(parent,new THREE.SphereGeometry(r,24,16),m,x,y,z);}
function cylinder(r,h,x,y,z,m,parent=chart){return mesh(parent,new THREE.CylinderGeometry(r,r,h,24),m,x,y,z);}
function tube(points,r,m){return mesh(chart,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points.map(p=>new THREE.Vector3(...p))),32,r,8,false),m,0,0,0);}
const maritime=shot===1||shot===4;
if(shot===4){
 // Distinct LNG cargo tanks, larger round pressure vessels.
 for(let i=0;i<4;i++){let z=-2.8+i*1.65;sphere(.82,0,1.12,z,ivory,ship);box(ship,1.8,.16,1.55,0,1,z,steel);}
}
if(!maritime){
 ship.visible=false;sea.visible=false;wakes.forEach(m=>m.visible=false);
 scene.children.filter(o=>o.isMesh&&o.material===coastMat).forEach(o=>o.visible=false);
 scene.fog=null;scene.background=new THREE.Color(shot===5?'#604e3d':'#264952');
 cube(30,.25,30,0,-.2,0,mat('#23454c'));
}
if(shot===2){
 // Stylized geographic relief, explicitly labeled schematic, not navigational.
 const coast=(pts)=>{let a=new THREE.Shape();pts.forEach(([x,y],i)=>i?a.lineTo(x,y):a.moveTo(x,y));a.closePath();let g=new THREE.ExtrudeGeometry(a,{depth:.25,bevelEnabled:false});let m=mesh(chart,g,pale,0,.18,0);m.rotation.x=-Math.PI/2;};
 coast([[-12,8],[12,8],[12,2],[7,1],[4,2],[2,.4],[-1,1.6],[-5,2.7],[-12,3]]);
 coast([[-12,-8],[12,-8],[12,-3],[8,-2],[5,-3],[2,-1.8],[-1,-2.6],[-6,-3],[-12,-2.7]]);
 tube([[-10,.05,0],[-5,.05,0],[0,.05,.5],[5,.05,0],[10,.05,-.5]],.07,amber);
 for(let i=0;i<5;i++)moving.push(cube(1.05,.25,.4,-9+i*3,.3,0,amber));
}
if(shot===3){
 // Fifteen physical units then 34 of 100 trade-share units.
 const barrels=new THREE.Group(),grid=new THREE.Group();chart.add(barrels,grid);
 for(let i=0;i<15;i++){let x=(i%5-2)*1.4,z=(Math.floor(i/5)-1)*1.8;const b=new THREE.Group();barrels.add(b);b.userData.home=[x,z];cylinder(.57,1.1,0,.55,0,amber,b);for(let y of [.23,.87])cylinder(.59,.08,0,y,0,dark,b);moving.push(b);}
 for(let i=0;i<100;i++)cube(.65,.28,.65,(i%10-4.5)*.76,.18,(Math.floor(i/10)-4.5)*.76,i<34?amber:steel,grid);
 chart.userData.barrels=barrels;chart.userData.grid=grid;
}
if(shot===5){
 // Documentary records represented as graphic cards, not fabricated archival images.
 for(let i=0;i<3;i++){let card=cube(5,.2,2.4,0,.15+i*.13,-3+i*2.7,i===1?pale:steel);moving.push(card);for(let j=0;j<4;j++)cube(3.9-j*.45,.03,.08,0,.28+i*.13,-3+i*2.7-.65+j*.31,dark);}
}
if(shot===6){
 // Port: shipping containers, moving crane trolley and cargo.
 for(let i=0;i<12;i++)cube(1.25,.85,2.35,(i%4-1.5)*1.4,.48+Math.floor(i/8)*.88,-2+Math.floor(i/4)%2*2.55,i%3===0?red:i%3===1?blue:amber);
 for(let x of [-4,4])cube(.25,5,.25,x,2.5,0,steel);
 cube(8.4,.27,.35,0,5,0,amber);moving.push(cube(.7,.35,.7,-3,4.8,0,dark));moving.push(cube(1.2,.85,2.1,-3,3,0,red));
 moving.push(cube(.04,1.4,.04,-3,4,0,ivory));
}
if(shot===7){
 for(let i=0;i<3;i++){let x=-3+i*3;cylinder(.65,1.8,x,.9,-3,pale);cylinder(.7,.12,x,1.85,-3,steel);}
 const route=[[-3,.2,-3],[-3,.2,0],[0,.2,1.8],[3,.2,1.8],[3,.2,3]];
 tube(route,.23,amber);tube([[0,.2,-3],[0,.2,0],[3,.2,1.8]],.12,steel);
 const curve=new THREE.CatmullRomCurve3(route.map(p=>new THREE.Vector3(p[0],.66,p[2])),false,'centripetal');
 chart.userData.flow=curve;
 for(let i=0;i<5;i++){const bead=sphere(.43,-3,.66,-3,new THREE.MeshBasicMaterial({color:'#fff1a8'}));moving.push(bead);}
 for(let i=0;i<3;i++){const valve=new THREE.Group();chart.add(valve);valve.position.set(-3+i*3,2.05,-3);box(valve,1.25,.12,.23,0,0,0,red);box(valve,.23,.12,1.25,0,0,0,red);moving.push(valve);}
}
if(shot===8){
 const globe=sphere(2.5,0,2.8,0,blue);
 const wire=new THREE.LineSegments(new THREE.WireframeGeometry(new THREE.SphereGeometry(2.52,16,10)),new THREE.LineBasicMaterial({color:'#c8e2dc',transparent:true,opacity:.25}));globe.add(wire);
 moving.push(globe);
 for(let i=0;i<6;i++){let a=i*Math.PI/3;const g=new THREE.Group();chart.add(g);g.rotation.y=a;let ring=mesh(g,new THREE.TorusGeometry(3.25,.032,8,80),amber,0,2.8,0);ring.rotation.x=Math.PI/3;moving.push(g);}
}
const setTime=(t,frame)=>{
 if(maritime){maritimeTime(t,frame);if(shot===4)apply(camera,{position:[9,3.4,ship.position.z+6-2*t/DURATION],target:[0,1.25,ship.position.z],fov:47});return;}
 const u=Math.min(1,t/DURATION),e=EASE.inertia(u);
 if(shot===2)moving.forEach((o,i)=>{o.position.x=-10+((i*3.8+u*10)%20);o.position.z=.18*Math.sin(o.position.x*.4);});
 if(shot===3){let a=chart.userData.barrels,b=chart.userData.grid;a.visible=u<.52;b.visible=!a.visible;
  moving.forEach((o,i)=>{const [x,z]=o.userData.home;const entry=Math.max(0,Math.min(1,(u-i*.021)/.15));const p=EASE.inertia(entry);
   o.position.set(x+(x<0?-1:1)*(1-p)*5, (1-p)*3+.12*Math.sin(t*4+i)*p,z+(1-p)*2);o.rotation.y=(1-p)*2.5+t*.13; o.rotation.z=(1-p)*.38; o.visible=entry>0;});
  b.children.forEach((o,i)=>{const row=Math.floor(i/10),col=i%10;const entry=Math.max(0,Math.min(1,(u-.52-(row+col)*.012)/.16));const p=EASE.inertia(entry);
   const wave=.5+.5*Math.sin(t*5-col*.8-row*.45);o.visible=entry>0;o.scale.set(.8+.2*p,.3+.7*p+(i<34?2.8*wave*p:.22*wave*p),.8+.2*p);
   o.position.set((col-4.5)*.76,.18+(1-p)*2.8+(i<34?.18*wave:0),(row-4.5)*.76+(1-p)*4);});}
 if(shot===5)moving.forEach((o,i)=>{o.position.x=Math.sin((u+i*.15)*Math.PI)*.9;});
 if(shot===6){let x=-3+6*e;moving[0].position.x=x;moving[1].position.x=x;moving[1].position.y=3-.9*Math.sin(u*Math.PI);moving[2].position.x=x;moving[2].scale.y=(4.8-moving[1].position.y)/1.4;moving[2].position.y=(4.8+moving[1].position.y)/2;}
 if(shot===7){for(let i=0;i<5;i++){const p=(u*2.05+i*.19)%1;moving[i].position.copy(chart.userData.flow.getPoint(p));moving[i].scale.setScalar(.85+.25*Math.sin(t*6-i));}for(let i=5;i<8;i++)moving[i].rotation.y=t*1.7+(i-5)*.8;}
 if(shot===8){moving[0].rotation.y=t*.45;moving.slice(1).forEach((o,i)=>o.rotation.y=i*Math.PI/3+t*.11);}
 let target=shot===8?[0,2.4,0]:[0,.7,0];
 const position=shot===2?[1.5+2*e,23,10]:shot===3?[3.5,12.5,10]:shot===5?[4-2*e,12,10]:shot===6?[11-3*e,7,13]:shot===7?[4,11,10]:[8-2*e,5,11];
 apply(camera,{position,target,fov:shot===2?55:46});
};
