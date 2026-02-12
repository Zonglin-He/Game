# -*- coding: utf-8 -*-

# The Causality of the Coop - Confession Scene / Existential Horror Build

init python:
    def play_if_exists(path, channel="sound"):
        if renpy.loadable(path):
            renpy.sound.play(path, channel=channel)

    # Protagonist state by sanity
    def pro_state_by_sanity(v):
        s = max(0, min(100, int(v)))
        if s == 0:
            return "pro_breakdown"
        if s < 40:
            return "pro_reject"
        return "pro_default"

    # Dual-layer switchers (no scattered if/else)
    def ma_switch(st, at):
        if store.ma_predator_forced or store.in_nightmare_mode or store.sanity <= 25:
            return "ma_inner", 0.05
        return "ma_surface", 0.05

    def arimura_switch(st, at):
        if store.arimura_analyze_mode or store.in_nightmare_mode or store.sanity <= 20:
            return "arimura_inner_fx", 0.05
        return "arimura_surface", 0.05

# Characters
define p = Character("将军", color="#d9f2ff")
define m = Character("马鸡", color="#ff9f7a")
define a = Character("有村鸡", color="#c2d0ff")
define n = Character(None)

# Variables
default sanity = 82
default in_nightmare_mode = False
default ma_predator_forced = False
default arimura_analyze_mode = False

# Assets (strict 11~77)
image pro_default = im.Scale("../picture/11.png", config.screen_width, config.screen_height)
image pro_reject = im.Scale("../picture/22.png", config.screen_width, config.screen_height)

image pro_break_base = im.Scale("../picture/33.png", config.screen_width, config.screen_height)
image pro_break_invert = im.MatrixColor("pro_break_base", im.matrix.invert())
image pro_breakdown = At("pro_break_invert", jitter_glitch)

image ma_surface = im.Scale("../picture/44.png", int(config.screen_width * 0.52), config.screen_height)
image ma_inner = im.Scale("../picture/55.png", int(config.screen_width * 0.52), config.screen_height)

image arimura_surface = im.Scale("../picture/66.png", int(config.screen_width * 0.52), config.screen_height)
image arimura_inner = im.Scale("../picture/77.png", int(config.screen_width * 0.52), config.screen_height)
image arimura_inner_fx = At("arimura_inner", hologram_pulse)

image ma = DynamicDisplayable(ma_switch)
image arimura = DynamicDisplayable(arimura_switch)

# Compatibility aliases for menu art already in screens.rpy
image ma_idle = "ma_surface"
image ma_predator = "ma_inner"
image ari_idle = "arimura_surface"
image ari_observer = "arimura_inner_fx"
image pro_walk = "pro_default"

image bg sunset = Solid("#f6c39a")
image bg confession = Solid("#341a2b")
image bg void = Solid("#08080c")

screen fake_ingredient_error():
    modal True
    zorder 210
    add Solid("#000000")

    vbox:
        xalign 0.5
        yalign 0.5
        spacing 16

        text "SYSTEM ERROR" color "#ff3a3a" size 56
        text "Ingredient Expired" color "#ff8c8c" size 44
        text "Specimen 11 batch integrity check failed." color "#d7d7d7" size 28
        text "Customer delivery aborted." color "#d7d7d7" size 28

        textbutton "重启批次":
            action MainMenu(confirm=False)

label start:
    # Scene 1: Romantic setup
    $ sanity = 82
    $ in_nightmare_mode = False
    $ ma_predator_forced = False
    $ arimura_analyze_mode = False

    scene bg sunset
    with fade

    show ma at ma_left
    show arimura at ari_right
    show expression pro_state_by_sanity(sanity) as pro at pro_center

    $ play_if_exists("audio/bgm_cheerful.ogg", channel="music")

    n "【告白场景】"
    n "夕阳把教室烤成温柔的橙色，像一只刚出炉的错觉。"
    m "将军，今天也一起吃午...晚餐吧？"
    a "我计算了你回家的最优路径。误差小于0.3秒。"
    p "你们今天...都在等我开口吗？"

    # Scene 2: The glitch
    $ renpy.music.stop(fadeout=1.2)
    $ play_if_exists("audio/bgm_glitch.ogg", channel="music")
    scene bg confession
    with Dissolve(0.5)

    n "旋律被拖慢，最后只剩一条低频嗡鸣，像神在管道里呼吸。"

    # Scene 3: Ma confession -> 44 to 55
    m "我当然在等你。"
    m "将军，你今天的纹理看起来好嫩。前臂的油花，真漂亮。"
    m "我想把你剥开，确认你是不是刚好熟。"

    $ ma_predator_forced = True
    $ in_nightmare_mode = True
    $ play_if_exists("audio/sfx_static_loud.ogg", channel="sound")
    show layer master at scene_glitch_shake
    show ma_inner at ma_left, butcher_dolly_zoom
    with vpunch

    m "别跑。肌肉一紧，肉就会柴。"

    # Scene 4: Arimura interruption -> 66 to 77
    $ arimura_analyze_mode = True
    show arimura at ari_right
    with dissolve

    a "Stop. The Customer ordered 'Despair', not 'Pain'."
    a "Subject 11, your serotonin variable is fluctuating."
    a "Fear detected. Excellent. Flavor profile increased."

    # Scene 5: they turn to player
    n "她们同时转头，看向镜头外。"
    m "Player桑，你想怎么吃他？"
    a "Which way do you want him served, Player-san? Rare (Physical) or Uploaded (Digital)?"

    # Scene 6: Breakdown 11 -> 33 with jitter_glitch
    hide pro
    show pro_default as pro at pro_center
    p "等等...窗户里的倒影...为什么像标签纸？"
    p "Specimen...11？"

    $ sanity = 20
    hide pro
    show pro_reject as pro at pro_center
    with hpunch
    p "这张脸是壳。不是我。"

    $ sanity = 0
    hide pro
    scene bg void
    show pro_breakdown as pro
    $ play_if_exists("audio/sfx_static_loud.ogg", channel="sound")
    with vpunch

    n "W̷E̷ ̷A̷R̷E̷ ̷P̷R̷O̷D̷U̷C̷T̷."
    n "你点下选项，不是在推进剧情。你在下单。"

    call screen fake_ingredient_error
    return
