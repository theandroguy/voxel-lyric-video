"""Runs inside Blender (make.py calls it): render scene k of songs/<name>/shots.py as stills or frames."""
import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.environ['PROJ']]; sys.dont_write_bytecode=True
import bpy,kit,shots
k,mode,pct,samples,out=sys.argv[sys.argv.index('--')+1:]; k=int(k); t0,t1=shots.CUT[k],shots.CUT[k+1]; shots.SH[k](t0,t1)
S=kit.S; r=S.render; f0,f1=round(t0*30),round(t1*30)-1; r.resolution_percentage=int(pct); S.eevee.taa_render_samples=int(samples); r.image_settings.file_format='JPEG'; r.image_settings.quality=96
if mode=='still':
    for i,u in enumerate((.3,.62,.9)): S.frame_set(int(f0+(f1-f0)*u)); r.filepath=f'{out}/{k:02d}_{i}.jpg'; bpy.ops.render.render(write_still=True)
else: r.use_overwrite=False; r.filepath=f'{out}/####'; S.frame_start,S.frame_end=f0,f1; bpy.ops.render.render(animation=True)
