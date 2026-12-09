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
const seaGeo=new THREE.PlaneGeometry(150,150,160,160);seaGeo.rotateX(-Math.PI/2);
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
const setTime=(t,frame)=>{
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
