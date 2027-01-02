import sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
view, out, W, spp, thr = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); S = reset(); S.cycles.samples = spp; S.render.threads = thr; S.render.resolution_x = W; S.render.resolution_y = W * 16 // 9
t0 = time.time(); z = np.load(DATA + '/rock.npz'); AIR = (.36, .41, .46)
sky((.40, .385, .375), (.030, .062, .100), (.34, .20, .10), (-.55, .83, .05)); sun(-78, 21, 7., (1., .78, .57)); sun(62, 30, .35, (.5, .7, 1.), 30); sea(.016, AIR)
EX = 1.5; up = lambda o, dz=0.: (setattr(o, 'scale', (1, 1, EX)), setattr(o, 'location', (0, 0, SEA * (1 - EX) + dz)))
if view == 'whole': up(mesh('whole', z['whole_v'], z['whole_t'], rock('r', 0, .014, AIR))); camera((.8, -8.6, 1.02), (.05, 0, 2.62), 36)
if view in ('open', 'top'):
    lift = [0, .62, 1.38, 2.14, 2.95]
    for i in range(5):
        up(mesh(f's{i}', z[f's{i}_v'], z[f's{i}_t'], rock(f'r{i}', i, .014, AIR)), lift[i])
        if i < 4: up(mesh(f'c{i}', z[f'c{i}_v'], z[f'c{i}_t'], face(f'f{i}', i, .014, AIR), False), lift[i])
        if i: up(mesh(f'u{i}', z[f'c{i-1}_v'], z[f'c{i-1}_t'][:, ::-1].copy(), face(f'g{i}', i, .014, AIR), False), lift[i])
    if view == 'open': camera((.9, -10.2, 2.6), (0, 0, 3.75), 33)
    else: camera((1.9, -4.1, 2.9), (-.2, -.5, 1.5), 30)
S.render.filepath = out; t1 = time.time(); bpy.ops.render.render(write_still=True); print(f'TIME load {t1-t0:.1f} render {time.time()-t1:.1f}')
if len(sys.argv) > 6: S.camera.location.x += .01; t1 = time.time(); bpy.ops.render.render(write_still=True); print(f'TIME second frame {time.time()-t1:.1f}')
