// Three independent scene sets for the native CineCode starter.
// Native scene sets; time is deterministic and independent of playback order.
import * as THREE from 'three';
import {apply, orbit, dolly, EASE} from './camera.mjs';

export async function buildWorld({scene, camera, look, shot, duration}) {
  const group=new THREE.Group();scene.add(group);
  const mesh=(geometry,material,x=0,y=0,z=0,parent=group)=>{
    const m=new THREE.Mesh(geometry,material);m.position.set(x,y,z);parent.add(m);return m;
  };
  const mat=(color,extra={})=>new THREE.MeshStandardMaterial({color,roughness:.65,...extra});
  const sun=new THREE.DirectionalLight(0xffe6c6,3.0);sun.position.set(-4,7,5);scene.add(sun);
  scene.add(new THREE.HemisphereLight(0xc9e6ff,0x536074,1.65));
  const fill=new THREE.DirectionalLight(0x8ab5e8,.7);fill.position.set(4,2,-4);scene.add(fill);
  const point=(i)=>{const v=Math.sin(i*127.1+19.7)*43758.5453;return v-Math.floor(v);};
  if(shot===1) {
    scene.background=new THREE.Color(0x0c182a);
    const texture=await new THREE.TextureLoader().loadAsync('./assets/earth.jpg');texture.colorSpace=THREE.SRGBColorSpace;
    const earth=mesh(new THREE.SphereGeometry(1.6,96,64),mat(0xffffff,{map:texture,roughness:.95}));
    const halo=mesh(new THREE.SphereGeometry(1.635,96,64),new THREE.ShaderMaterial({
      transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
      uniforms:{},vertexShader:'varying vec3 n; varying vec3 v; void main(){n=normalize(normalMatrix*normal);vec4 p=modelViewMatrix*vec4(position,1.);v=normalize(-p.xyz);gl_Position=projectionMatrix*p;}',
      fragmentShader:'varying vec3 n; varying vec3 v; void main(){float a=pow(1.-abs(dot(normalize(n),normalize(v))),3.);gl_FragColor=vec4(.21,.57,1.,a*.65);}'
    }));
    const ring=new THREE.Group();group.add(ring);ring.rotation.x=Math.PI/2;ring.rotation.z=-.23;
    mesh(new THREE.TorusGeometry(1.67,.011,8,160),new THREE.MeshBasicMaterial({color:0xffcd82}),0,0,0,ring);
    const dots=[];for(let i=0;i<18;i++){const a=i*Math.PI/9;dots.push(mesh(new THREE.SphereGeometry(.027,10,8),new THREE.MeshBasicMaterial({color:0xffdbae}),1.67*Math.cos(a),1.67*Math.sin(a),0,ring));}
    const stars=[];for(let i=0;i<750;i++){stars.push((point(i*3)-.5)*30,(point(i*3+1)-.5)*30,-5-point(i*3+2)*20);}
    const sg=new THREE.BufferGeometry();sg.setAttribute('position',new THREE.Float32BufferAttribute(stars,3));scene.add(new THREE.Points(sg,new THREE.PointsMaterial({size:.025,color:0xd1e7ff})));
    return (t)=>{const k=Math.min(1,t/duration);earth.rotation.y=.35+t*.16;ring.rotation.y=t*.19;
      apply(camera,{position:orbit([0,0,0],EASE.inertia(k),6.2,-10,25,.6),target:[0,-.1,0],fov:53});};
  }
  if(shot===2) {
    // Ground-level miniature: a street, buildings, vehicles and air tracers.
    scene.background=new THREE.Color(0x829cae);scene.fog=new THREE.Fog(0x829cae,15,52);
    mesh(new THREE.BoxGeometry(26,.3,45),mat(0x49525a),0,-.2,-8);
    mesh(new THREE.BoxGeometry(5.5,.03,45),mat(0x232a30),0,0,-8);
    const paint=mat(0xd9c997);
    for(let z=-27;z<12;z+=3)mesh(new THREE.BoxGeometry(.08,.025,1.4),paint,0,.025,z);
    for(let side of [-1,1]) for(let i=0;i<11;i++){
      const x=side*(4.4+point(i+side*50)*.9),z=5-i*3.1,h=2.1+point(i+19)*5.6;
      mesh(new THREE.BoxGeometry(2.4,h,2.5),mat([0x7f8d94,0xaea18b,0x536e7d,0xa2a7aa][i%4]),x,h/2,z);
      for(let row=0;row<Math.floor(h/.7);row++)for(let j=0;j<3;j++)
        mesh(new THREE.BoxGeometry(.02,.32,.38),mat(0x274758,{metalness:.25,roughness:.25}),x-side*1.21,.48+row*.69,z+(j-1)*.65);
      mesh(new THREE.BoxGeometry(1.0,.12,2.5),mat(0xb9b8ae),side*3.3,.06,z);
    }
    const cars=[];
    for(let i=0;i<4;i++){const car=new THREE.Group();group.add(car);
      mesh(new THREE.BoxGeometry(.86,.34,1.65),mat([0xd45b38,0xd9e1e4,0x375e7b,0xe0b76b][i],{metalness:.4}),0,.35,0,car);
      mesh(new THREE.BoxGeometry(.74,.32,.78),mat(0x243b4b,{roughness:.22}),0,.64,-.13,car);
      for(let x of [-.43,.43])for(let z of [-.53,.53]){const w=mesh(new THREE.CylinderGeometry(.22,.22,.13,16),mat(0x181b1f),x,.21,z,car);w.rotation.z=Math.PI/2;}
      cars.push(car);
    }
    const debris=[];for(let i=0;i<45;i++)debris.push(mesh(new THREE.BoxGeometry(.14,.035,.26),mat(i%2?0xd8d9ca:0xad9270)));
    return t=>{let k=Math.min(1,t/duration);for(let i=0;i<cars.length;i++){cars[i].position.set(i%2?1.4:-1.4,.02,5-i*5-t*(1.3+i*.16));cars[i].rotation.y=i%2?Math.PI:0;}
      debris.forEach((m,i)=>{m.position.set(-3+6*point(i)+(t*.85*(1+point(i+100)))%4, .25+2.4*point(i+1)+.3*Math.sin(t*3+i),-12+17*point(i+55)-t*.6);m.rotation.set(t+i,t*1.7+i,t*.8);});
      apply(camera,{position:dolly([2.4,2.3,9],[0,1.4,-6],EASE.inertia(k),15.3,10.6),target:[0,1.4,-6],fov:56});};
  }
  if(shot===3) {
    // Separate ocean environment. Analytic swell illustration, not a fluid forecast.
    scene.background=new THREE.Color(0x9bb6c5);scene.fog=new THREE.Fog(0x9bb6c5,19,72);
    const seaGeo=new THREE.PlaneGeometry(36,45,112,112);seaGeo.rotateX(-Math.PI/2);
    const sea=mesh(seaGeo,mat(0x14627b,{roughness:.24,metalness:.22}),0,0,-8);
    const land=mesh(new THREE.BoxGeometry(18,1.3,35),mat(0xb6a995),-13,.25,-7);
    for(let i=0;i<26;i++){let z=5-i*1.1,h=.7+point(i+20)*2.6;mesh(new THREE.BoxGeometry(.75,h,.8),mat([0xd8c6a6,0xe0dbce,0xa2aba8][i%3]),-6.8-point(i+3)*3,h/2+.9,z);}
    const foam=[];const foamMat=new THREE.MeshBasicMaterial({color:0xd5f1f1});
    for(let i=0;i<100;i++)foam.push(mesh(new THREE.SphereGeometry(.055,6,4),foamMat));
    const crest=t=>7-12*Math.min(1,t/duration);
    const waveHeight=(x,z,t)=>.32*Math.sin(x*.8+z*.27-t*2.4)+2.15*Math.exp(-((x-crest(t))**2)/2.6)*(1+.16*Math.sin(z*.7-t));
    return t=>{const pos=seaGeo.attributes.position;for(let i=0;i<pos.count;i++){const x=pos.getX(i),z=pos.getZ(i)-8;pos.setY(i,waveHeight(x,z,t));}pos.needsUpdate=true;seaGeo.computeVertexNormals();
      foam.forEach((m,i)=>{const z=-25+30*point(i),x=crest(t)+.6*(point(i+10)-.5);m.position.set(x,waveHeight(x,z,t)+.12,z);m.scale.set(2.4,1,1.8);});
      apply(camera,{position:orbit([1,.4,-4],EASE.inertia(Math.min(1,t/duration)),12,26,67,6.5),target:[1,.4,-4],fov:55});};
  }
  if(shot===4) {
    // Inertia on a physical tabletop: the turntable brakes, a loose sphere travels on.
    scene.background=new THREE.Color(0x8a9ca2);scene.fog=new THREE.Fog(0x8a9ca2,12,38);
    const desk=mesh(new THREE.BoxGeometry(9,.4,7),mat(0x77868b),0,-.25,0);
    const disc=new THREE.Group();group.add(disc);
    mesh(new THREE.CylinderGeometry(2.3,2.3,.16,100),mat(0x183645,{metalness:.35}),0,.12,0,disc);
    const brass=mat(0xe0ba72,{metalness:.7,roughness:.35});
    for(let j=0;j<24;j++){let a=j*Math.PI/12;const marker=mesh(new THREE.BoxGeometry(.08,.025,.25),brass,2.1*Math.cos(a),.215,2.1*Math.sin(a),disc);marker.rotation.y=-a+Math.PI/2;}
    for(let j=0;j<4;j++)mesh(new THREE.TorusGeometry(.5+j*.45,.012,8,100),brass,0,.212,0,disc).rotation.x=-Math.PI/2;
    const ball=mesh(new THREE.SphereGeometry(.26,40,24),mat(0xd9aa4c,{metalness:.58,roughness:.22}));
    const trail=Array.from({length:16},()=>mesh(new THREE.SphereGeometry(.045,12,8),new THREE.MeshBasicMaterial({color:0xc77331})));
    const brake=mesh(new THREE.BoxGeometry(.45,.15,.5),mat(0xa63225),2.47,.23,0);
    const pos=(t)=>{const stop=duration*.4,w=1.2,a=.7+w*Math.min(stop,t),dt=Math.max(0,t-stop);return [1.45*Math.cos(a)-dt*1.45*w*Math.sin(a),.48,1.45*Math.sin(a)+dt*1.45*w*Math.cos(a)];};
    return t=>{disc.rotation.y=1.2*Math.min(t,duration*.4);brake.position.x=2.8-.35*Math.min(1,t/(duration*.4));ball.position.set(...pos(t));trail.forEach((m,i)=>{m.visible=t>duration*.4&&t>i*.09;m.position.set(...pos(Math.max(0,t-i*.09)));m.position.y=.25;});
      apply(camera,{position:orbit([0,0,0],EASE.inertia(t/duration),7,12,39,5.6),target:[0,.12,0],fov:51});};
  }
  if(shot===5) {
    // Atmospheric cross-section, air motion relative to a stopped surface.
    scene.background=new THREE.Color(0xb0cad7);scene.fog=new THREE.Fog(0xb0cad7,17,52);
    mesh(new THREE.BoxGeometry(25,1,18),mat(0x64756a),0,-.5,0);
    const hills=[];
    for(let i=0;i<13;i++){let x=-11+i*1.7,h=1.1+point(i+55)*2;let m=mesh(new THREE.ConeGeometry(1.9,h,5),mat(i%2?0x9a9c84:0x748475),x,h/2,-3+point(i)*4);m.rotation.y=i;}
    const bands=[];
    for(let j=0;j<5;j++)for(let i=0;i<12;i++){
      const m=mesh(new THREE.CapsuleGeometry(.035,.65,4,8),new THREE.MeshBasicMaterial({color:[0xc7f5fa,0x95dfe8,0x63bacb,0x4089a3,0xe8ecdb][j]}));m.rotation.z=-Math.PI/2;bands.push({m,j,i});}
    const cloudMat=new THREE.MeshStandardMaterial({color:0xe4eef1,roughness:1});
    const clouds=[];for(let i=0;i<32;i++){let m=mesh(new THREE.SphereGeometry(.55,12,8),cloudMat);m.scale.set(2.3,.58,1.4);clouds.push(m);}
    return t=>{bands.forEach(({m,j,i})=>{m.position.set(-12+((i*2+t*(2.8+j*.7))%24),.9+j*.8+.12*Math.sin(t*2+i),2.5-j*.65);});
      clouds.forEach((m,i)=>{m.position.set(-13+((i*.9+t*2.8)%26),4.7+point(i)*.8,-4+4*point(i+40));});
      apply(camera,{position:dolly([8,5,15],[0,2.4,0],EASE.inertia(t/duration),16,12),target:[0,2.4,0],fov:52});};
  }
  if(shot===6) {
    // Final diagram: fixed globe, animated independent momentum arcs.
    scene.background=new THREE.Color(0x253b4d);
    const texture=await new THREE.TextureLoader().loadAsync('./assets/earth.jpg');texture.colorSpace=THREE.SRGBColorSpace;
    const earth=mesh(new THREE.SphereGeometry(1.45,96,64),mat(0xffffff,{map:texture}));earth.rotation.y=.8;
    const rings=[];const beads=[];
    for(let j=0;j<3;j++){const ring=new THREE.Group();group.add(ring);ring.rotation.x=Math.PI/2;ring.position.y=(j-1)*.63;
      let radius=Math.sqrt(1.7**2-ring.position.y**2);
      mesh(new THREE.TorusGeometry(radius,.015,8,128),new THREE.MeshBasicMaterial({color:0x79bacb,transparent:true,opacity:.5}),0,0,0,ring);
      for(let i=0;i<8;i++){let m=mesh(new THREE.ConeGeometry(.055,.21,12),new THREE.MeshBasicMaterial({color:0xffca79}),0,0,0,ring);beads.push({m,i,j,radius});}
      rings.push(ring);}
    return t=>{beads.forEach(({m,i,j,radius})=>{let a=i*Math.PI/4+t*(.6+j*.18);m.position.set(radius*Math.cos(a),radius*Math.sin(a),0);m.rotation.z=a;});
      apply(camera,{position:orbit([0,0,0],EASE.inertia(t/duration),6.1,18,37,.7),target:[0,0,0],fov:53});};
  }
  throw new Error('Unknown film shot '+shot);
}
