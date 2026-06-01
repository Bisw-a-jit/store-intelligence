import pandas as pd
from shapely.geometry import Point, Polygon
import os

def load_zones(frame_width=1920, frame_height=1080):
    w, h = frame_width, frame_height
    zones = {
        "entrance":   Polygon([(0,0),(w*0.2,0),(w*0.2,h*0.2),(0,h*0.2)]),
        "skincare":   Polygon([(w*0.2,0),(w*0.5,0),(w*0.5,h*0.4),(w*0.2,h*0.4)]),
        "makeup":     Polygon([(w*0.5,0),(w*0.8,0),(w*0.8,h*0.4),(w*0.5,h*0.4)]),
        "haircare":   Polygon([(w*0.8,0),(w,0),(w,h*0.4),(w*0.8,h*0.4)]),
        "fragrance":  Polygon([(0,h*0.2),(w*0.2,h*0.2),(w*0.2,h*0.6),(0,h*0.6)]),
        "checkout":   Polygon([(w*0.7,h*0.6),(w,h*0.6),(w,h),(w*0.7,h)]),
        "trial_room": Polygon([(0,h*0.6),(w*0.3,h*0.6),(w*0.3,h),(0,h)]),
        "general":    Polygon([(w*0.2,h*0.4),(w*0.7,h*0.4),(w*0.7,h),(w*0.2,h)]),
    }
    return zones

def get_zone(cx, cy, zones):
    pt = Point(cx, cy)
    for name, poly in zones.items():
        if poly.contains(pt):
            return name
    return "floor"