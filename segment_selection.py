import math

def nearest_segment(point,vertices,tolerance=12):
    if len(vertices)<2:
        return None
    best=None
    x,y=point
    for i,(a,b) in enumerate(zip(vertices,vertices[1:]+vertices[:1])):
        dx,dy=b[0]-a[0],b[1]-a[1]
        length=dx*dx+dy*dy
        t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/length)) if length else 0
        distance=math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
        if distance<=tolerance and (best is None or distance<best[0]):
            best=(distance,i)
    return best[1] if best else None
