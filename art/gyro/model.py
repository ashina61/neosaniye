import bpy as b
from math import pi
from mathutils import Vector

b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.render.engine = 'CYCLES'
s.cycles.samples = 2
s.cycles.use_denoising = False
s.cycles.max_bounces = 0
s.view_settings.view_transform = 'Standard'
s.render.film_transparent = True
s.render.resolution_x = s.render.resolution_y = 640
s.render.resolution_percentage = 100
s.render.fps = 24
s.frame_end = 96
b.ops.object.camera_add(location=(0,-9,3))
s.camera = b.context.object
s.camera.rotation_euler = (-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.camera.data.type = 'ORTHO'
s.camera.data.ortho_scale = 5
s.world = b.data.worlds.new('Studio')
s.world.color = (.18,.2,.28)
for xyz, watts in [((-4,-4,6),850),((3,2,3),1200)]:
    b.ops.object.light_add(type='AREA', location=xyz)
    light = b.context.object
    light.rotation_euler = (-light.location).to_track_quat('-Z','Y').to_euler()
    light.data.energy = watts
    light.data.size = 4

def finish(color, parent=None):
    obj = b.context.object
    obj.parent = parent
    m = b.data.materials.new('Enamel')
    m.diffuse_color = (*color,1)
    m.metallic = .32
    m.roughness = .27
    obj.data.materials.append(m)
    b.ops.object.shade_smooth()
    return obj

gold = (1,.32,.025)
ice = (.65,.87,1)
teal = (.015,.62,.56)
parent = None
for i, color in enumerate([ice,teal,gold]):
    b.ops.mesh.primitive_torus_add(major_radius=2-i*.45, minor_radius=.075+i*.025,major_segments=96)
    parent = finish(color,parent)
    parent.rotation_euler.x = pi/2
    parent.driver_add('rotation_euler',2 if i==0 else 1).driver.expression = f'{i+1}*2*pi*(frame-1)/96'
    for sign in (-1,1):
        b.ops.mesh.primitive_uv_sphere_add(radius=.14, location=(sign*(2-i*.45),0,0))
        finish(gold if i!=2 else ice,parent)
b.ops.mesh.primitive_uv_sphere_add(radius=.59)
finish(gold,parent)
b.ops.mesh.primitive_cylinder_add(radius=.075,depth=2.2,rotation=(0,pi/2,0))
finish(ice,parent)
