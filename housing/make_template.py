# 1:1 drilling and foam template (needs pycairo): make_template.py <template_data.json> <out.pdf>
import cairo,json,math,sys
T=json.load(open(sys.argv[1])); k=72/25.4
s=cairo.PDFSurface(sys.argv[2],210*k,297*k); c=cairo.Context(s); c.scale(k,k); c.select_font_face('Sans')
def line(x,y,X,Y,w=.1,dash=()): c.set_line_width(w); c.set_dash(dash); c.move_to(x,y); c.line_to(X,Y); c.stroke(); c.set_dash([])
def circ(x,y,r,w=.1): c.set_line_width(w); c.new_path(); c.arc(x,y,r,0,7); c.stroke()
def ell(x,y,a,b,w=.1,dash=()):
    c.set_line_width(w); c.set_dash(dash); c.new_path()
    for i in range(181): q=i*math.pi/90; c.line_to(x+a*math.cos(q),y+b*math.sin(q))
    c.close_path(); c.stroke(); c.set_dash([])
def txt(x,y,t,z=3.2,al=0,col=0):
    c.set_font_size(z); c.set_source_rgb(col,col,col); e=c.text_extents(t); c.move_to(x-al*e.x_advance,y); c.show_text(t); c.set_source_rgb(0,0,0); c.new_path()
txt(15,16,'roomie housing: drilling and foam template',5)
txt(15,22,'Print at 100 % (actual size). Check the ruler before you cut or drill.')
line(15,30,115,30,.2)
for i in range(0,101,5): line(15+i,30,15+i,30-(3 if i%10==0 else 1.8),.15)
for i in (0,50,100): txt(15+i,34,'%d mm'%i,2.8,.5)
# drilling template, seen from outside
ox,oy=105,92
txt(15,45,'1  Drilling template: deep housing part, seen from OUTSIDE',4)
c.set_line_width(.2)
for x,z in T['outline']: c.line_to(ox+x,oy+z)
c.close_path(); c.stroke()
line(ox-39.9,oy,ox+39.9,oy,.1,[3,1]); line(ox,oy-39.9,ox,oy+39.9,.1,[3,1])
txt(ox,oy-41,'USB / SD side',3,.5,.35) ; txt(ox,oy+45.5,'THUMBWHEEL side',3,.5)
c.save(); c.translate(ox-42,oy); c.rotate(-math.pi/2); txt(0,0,'GREEN button',3,.5); c.restore()
c.save(); c.translate(ox+42,oy); c.rotate(math.pi/2); txt(0,0,'RED button',3,.5); c.restore()
def hole(x,y,d):
    circ(x,y,d/2); line(x-.45,y,x+.45,y,.08); line(x,y-.45,x,y+.45,.08)
px,py=ox+T['pipe'][0]-T['c'][0],oy+T['pipe'][1]-T['c'][1]
hole(px,py,T['pipe_d']); line(px-2.2,py-2.2,px-5,py-6,.1); txt(px-12,py-7,'light pipe Ø 3.96 mm',2.8)
mx,my=ox+T['mic'][0]-T['c'][0],oy+T['mic'][1]-T['c'][1]
for x,y in T['holes']: hole(mx+x,my+y,T['d'])
line(mx+5.2,my-1,mx+10,my-4,.1); txt(mx+10.5,my-3.6,'10 x Ø 1.5 mm',2.8)
# foam
txt(15,152,'2  Foam ring: cut the inner opening first, then the outside (4 copies)',4)
for i in range(4):
    x,y=35+i*42,170; ell(x,y,T['fout'][0]/2,T['fout'][1]/2); ell(x,y,T['fin'][0]/2,T['fin'][1]/2)
    txt(x,y+10,'thumbwheel side: trim thinner',2.4,.5)
txt(15,186,'Outside %g x %g mm, opening %g x %g mm, foam 6 mm thick; about 3 to 3.5 mm on the thumbwheel side.'%(*T['fout'],*T['fin']),2.9)
txt(15,200,'3  How to use it',4)
for i,t in enumerate(['Cut out the housing outline and lay it on the outside of the deep part. Line the dashed lines up with the middle',
 'of the four sides and fix the paper with tape, flat in the centre and bent down at the edges.',
 'Mark every hole with a sharp point, then drill 1 mm pilot holes straight down (parallel to the side walls\' height,',
 'not square to the curved surface). Finish with 1.5 mm.',
 'Light pipe: drill 3.9 mm, then widen carefully until the pipe presses in firmly. Try it on a test piece first.',
 'Stick the foam ring inside the housing so that all 10 holes open inside it.']): txt(15,207+i*5.2,t,3)
s.finish()
