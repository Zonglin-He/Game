# -*- coding: utf-8 -*-

init python:
    def jitter_step(trans, st, at):
        # jitter_glitch: every 0.05s random offset in [-10, 10]
        trans.xoffset = renpy.random.randint(-10, 10)
        trans.yoffset = renpy.random.randint(-10, 10)
        return 0.05

transform ma_left:
    xalign 0.04
    yalign 1.0
    zoom 0.88

transform ari_right:
    xalign 0.96
    yalign 1.0
    xzoom -1.0
    zoom 0.90

transform pro_center:
    xalign 0.5
    yalign 1.0

transform hologram_pulse:
    alpha 0.80
    linear 0.45 alpha 1.00
    linear 0.45 alpha 0.80
    repeat

transform jitter_glitch:
    function jitter_step
    repeat

# Backward compatible alias
transform breakdown_jitter:
    function jitter_step
    repeat

transform butcher_dolly_zoom:
    # Vertigo-like dolly zoom: zpos -500 -> -100 with compensating zoom change
    perspective True
    zpos -500
    zoom 1.24
    linear 0.26 zpos -100 zoom 0.86

transform scene_glitch_shake:
    xoffset 0
    yoffset 0
    linear 0.03 xoffset -8 yoffset 4
    linear 0.03 xoffset 10 yoffset -5
    linear 0.03 xoffset -6 yoffset 8
    linear 0.03 xoffset 7 yoffset -4
    linear 0.03 xoffset 0 yoffset 0
