from casioplot import clear_screen, getkey, set_pixel, show_screen
from . import a, b, c, d, e, f, g, h
WIDTH=384
HEIGHT=192
PALETTE=a.P+b.P+c.P+d.P+e.P+f.P+g.P+h.P
A="0123456789ABCDEF"
def draw(x,y,scale=1,present=True):
 if type(scale)!=int or scale<1: raise ValueError('scale must be a positive integer')
 if scale!=1: raise ValueError('runtime scaling is disabled')
 for M in (a,b,c,d,e,f,g,h):
  M.draw(x,y,scale,PALETTE)
 for px in range(WIDTH):
  set_pixel(px,0,(0,0,0))
  set_pixel(px,HEIGHT-1,(0,0,0))
 if present: show_screen()
if __name__=='__main__':
 clear_screen()
 draw(0,0,1)
 while getkey()==95:pass
 while getkey()!=95:pass
