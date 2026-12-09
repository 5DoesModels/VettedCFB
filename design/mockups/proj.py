import math
r=math.radians
p1,p2=r(29.5),r(45.5);n=(math.sin(p1)+math.sin(p2))/2;C=math.cos(p1)**2+2*n*math.sin(p1)
def raw(l,ph):
    l,ph=r(l),r(ph);rho=math.sqrt(C-2*n*math.sin(ph))/n;return rho*math.sin(n*l), (math.sqrt(C)/n) - rho*math.cos(n*l)
cx,cy=raw(-0.6,38.7);K=1300
def proj(lon,lat):
    x,y=raw(lon+96,lat);return 487.5+K*(x-cx),305-K*(y-cy)
