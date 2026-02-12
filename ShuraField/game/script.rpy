# -*- coding: utf-8 -*-

# The Causality of the Coop: Arimura & Ma-Chicken's Shura Field
# Ren'Py script

init python:
    # 根据理智值自动选择主角立绘
    def sanity_check(value):
        v = max(0, min(100, int(value)))
        if v == 0:
            return "pro_breakdown"  # 5.jpg
        if v <= 39:
            # 低理智阶段：以逃避现实为主
            return "pro_reject"      # 2.jpg
        if v <= 79:
            return "pro_paranoia"    # 3.jpg
        return "pro_default"         # 6.jpg

    def play_if_exists(path, channel="sound"):
        if renpy.loadable(path):
            renpy.sound.play(path, channel=channel)

    def heroine_sprite(candidates, tint, label):
        w = int(config.screen_width * 0.52)
        h = config.screen_height
        for path in candidates:
            if renpy.loadable(path):
                return im.Scale(path, w, h)
        # 没有对应立绘时，用风格化占位图避免报错
        return Composite(
            (w, h),
            (0, 0), Solid(tint),
            (42, 36), Text(label, size=62, color="#ffffff", outlines=[(2, "#111111", 0, 0)]),
            (42, 116), Text("占位立绘: 请将角色图放入 picture/ 目录", size=24, color="#fff2f2"),
        )

init -2:
    # 日漫风格 UI：高对比 namebox + 深色半透明文本框 + 亮色选项按钮
    style window:
        background Frame(Solid("#0a1024dd"), 24, 24)
        left_padding 42
        right_padding 42
        top_padding 26
        bottom_padding 30

    style namebox:
        background Frame(Solid("#ff4f7acb"), 16, 16)
        left_padding 18
        right_padding 18
        top_padding 8
        bottom_padding 8

    style say_label:
        color "#fff4f7"
        size 40
        bold True
        outlines [(2, "#2b1020", 0, 0)]

    style say_dialogue:
        color "#f4f8ff"
        size 36
        outlines [(2, "#0a0f1f", 0, 0)]
        line_spacing 2

    style choice_button:
        background Frame(Solid("#1b274be6"), 16, 16)
        hover_background Frame(Solid("#ff5f8fd9"), 16, 16)
        insensitive_background Frame(Solid("#30374aa6"), 16, 16)
        left_padding 24
        right_padding 24
        top_padding 14
        bottom_padding 14
        xminimum 860

    style choice_button_text:
        color "#f8fbff"
        hover_color "#fff7fb"
        size 34
        outlines [(2, "#10152b", 0, 0)]

# 角色定义
define p = Character("将军", color="#d9f2ff")
define m = Character("马鸡", color="#ff9f7a")
define a = Character("有村鸡", color="#c2d0ff")
define n = Character(None)

# 图片定义：使用 im.Scale 适配屏幕
# 你的图片目录在项目根 ./picture，脚本在 ./game，所以用 ../picture/
image pro_denial = im.Crop(
    im.MatrixColor(
        im.Scale("../picture/1.jpg", int(config.screen_width * 1.16), config.screen_height),
        im.matrix.contrast(1.08) * im.matrix.saturation(1.05),
    ),
    int(config.screen_width * 0.08), 0, config.screen_width, config.screen_height
)      # 绝望否认（轻裁切，强化对比）
image pro_reject = im.Crop(
    im.MatrixColor(
        im.Scale("../picture/2.jpg", int(config.screen_width * 1.10), config.screen_height),
        im.matrix.tint(1.0, 0.62, 0.62) * im.matrix.contrast(1.12),
    ),
    int(config.screen_width * 0.05), 0, config.screen_width, config.screen_height
)      # 现实拒绝（红偏色）
image pro_paranoia = im.Crop(
    im.MatrixColor(
        im.Scale("../picture/3.jpg", int(config.screen_width * 1.12), config.screen_height),
        im.matrix.tint(0.78, 0.86, 1.0) * im.matrix.contrast(1.18),
    ),
    int(config.screen_width * 0.06), 0, config.screen_width, config.screen_height
)    # 妄想侧目（冷色压迫）
image pro_tortured = im.Crop(
    im.MatrixColor(
        im.Scale("../picture/4.jpg", int(config.screen_width * 1.08), config.screen_height),
        im.matrix.saturation(0.72) * im.matrix.brightness(-0.06),
    ),
    int(config.screen_width * 0.04), 0, config.screen_width, config.screen_height
)    # 折磨后（去饱和）
image pro_default = im.Crop(
    im.MatrixColor(
        im.Scale("../picture/6.jpg", int(config.screen_width * 1.06), config.screen_height),
        im.matrix.contrast(1.04),
    ),
    int(config.screen_width * 0.03), 0, config.screen_width, config.screen_height
)     # 高理智默认（轻裁切）
image pro_resist = im.Crop(
    im.MatrixColor(
        im.Scale("../picture/7.jpg", int(config.screen_width * 1.12), config.screen_height),
        im.matrix.contrast(1.14) * im.matrix.saturation(1.08),
    ),
    int(config.screen_width * 0.06), 0, config.screen_width, config.screen_height
)      # 抵抗剧情（强化张力）
image pro_walk = im.Crop(
    im.Scale("../picture/8.jpg", int(config.screen_width * 1.05), config.screen_height),
    int(config.screen_width * 0.02), 0, config.screen_width, config.screen_height
)        # 过场转移

image pro_breakdown:
    contains:
        im.Crop(
            im.MatrixColor(
                im.Scale("../picture/5.jpg", int(config.screen_width * 1.20), config.screen_height),
                im.matrix.contrast(1.20) * im.matrix.saturation(1.15),
            ),
            int(config.screen_width * 0.10), 0, config.screen_width, config.screen_height
        )
    contains:
        im.Crop(
            im.MatrixColor(
                im.Scale("../picture/5.jpg", int(config.screen_width * 1.20), config.screen_height),
                im.matrix.tint(1.0, 0.25, 0.25),
            ),
            int(config.screen_width * 0.10), 0, config.screen_width, config.screen_height
        )
        alpha 0.24
        xoffset 10

# 女主立绘（优先加载真实素材；若未放置则用占位）
image ma_idle = heroine_sprite(
    ["../picture/ma_chicken.png", "../picture/ma_chicken.jpg", "../picture/ma.png"],
    "#ff6f8ab8",
    "马鸡",
)
image ma_predator = heroine_sprite(
    ["../picture/ma_chicken_predator.png", "../picture/ma_predator.png", "../picture/ma_chicken_angry.png"],
    "#ff4a6bc2",
    "马鸡·捕食",
)
image ari_idle = heroine_sprite(
    ["../picture/arimura_chicken.png", "../picture/arimura_chicken.jpg", "../picture/arimura.png"],
    "#93a7ffc0",
    "有村鸡",
)
image ari_observer = heroine_sprite(
    ["../picture/arimura_observer.png", "../picture/arimura_glasses.png", "../picture/arimura_chicken_cold.png"],
    "#778dffc8",
    "有村鸡·观测",
)

# 简化背景
image bg classroom = Solid("#e8ecf4")
image bg cage = Solid("#1d1a1f")
image bg blood = Solid("#3c0006")
image bg abyss = Solid("#070707")

transform ma_pose:
    xalign 0.04
    yalign 1.0
    zoom 0.96
    yoffset 0
    block:
        linear 0.9 yoffset -6
        linear 0.9 yoffset 0
        repeat

transform ari_pose:
    xalign 0.96
    yalign 1.0
    zoom 0.96
    xzoom -1.0
    yoffset 0
    block:
        linear 1.0 yoffset -5
        linear 1.0 yoffset 0
        repeat

# “假崩溃”界面
screen fake_crash_screen():
    modal True
    zorder 200

    add Solid("#000000")

    vbox:
        xalign 0.5
        yalign 0.5
        spacing 18

        text "REN'PY RUNTIME EXCEPTION" color "#ff3b3b" size 44
        text "Traceback (most recent call last):" color "#d0d0d0" size 26
        text "  File \"game/script.rpy\", line 999, in <module>" color "#d0d0d0" size 24
        text "    raise LivestockClassificationError('Subject: Protagonist')" color "#d0d0d0" size 24
        text "LivestockClassificationError: sanity underflow (<= 0)" color "#ff6b6b" size 28

        textbutton "[重启叙事]":
            action Return()

# 默认变量
default sanity = 92

default current_sprite = "pro_default"

default glitch_unlocked = False

label start:
    $ current_sprite = sanity_check(sanity)

    scene bg classroom
    with fade

    show expression "pro_walk" as protag
    with dissolve
    show ma_idle at ma_pose

    n "【Classroom Cage】"
    n "午后的教室像一只被擦亮的笼子，阳光把每一张课桌都标记成可食用。"
    p "我只是一个普通学生。"
    p "普通到会把梦和作业一起忘在抽屉里。"

    # Cheerful BGM（若文件存在则播放）
    $ play_if_exists("audio/bgm_cheerful.ogg", channel="music")

    hide protag
    show expression current_sprite as protag

    show ma_idle at ma_pose
    with dissolve
    m "喂！今天放学一起走吧！我连零食都准备好了！"
    m "你的手臂今天看起来好...多汁。你是不是锻炼了？纹理一定很漂亮。"

    p "她在笑。可是她的瞳孔，细得像针。"

    # The Glitch: 音乐失真（用停顿+故障文本模拟）
    $ renpy.music.stop(fadeout=1.0)
    $ play_if_exists("audio/bgm_glitch.ogg", channel="music")

    n "磁带开始倒转。教室的白噪音里，混进羽毛摩擦骨头的声音。"

    $ sanity -= 18
    $ current_sprite = sanity_check(sanity)
    hide protag
    show expression current_sprite as protag

    p "我闻到一点铁锈味。像血。"

    show ari_observer at ari_pose
    with dissolve
    a "修正：不是铁锈，是你对终末的先验恐惧。"
    a "你的多巴胺水平下降到40%%。恐惧反应良好。"
    a "别担心，我会在马鸡吃掉你额叶之前，先提取你的灵魂数据。"

    m "你又在说那种冷冰冰的话！"
    m "他答应和我回家。我连刀...咳，我是说零食盒，都磨好...不是，准备好了！"

    p "你们的“喜欢”，一个想咬碎我，一个想备份我。"
    p "那我算什么？"

    a "分类学回答：鸡舍中的可回收样本。"

    # 接触触发黏腻音效（如文件存在）
    n "马鸡的指尖碰到我的手腕。"
    $ play_if_exists("audio/sfx_squelch.ogg", channel="sound")

    $ sanity -= 20
    $ current_sprite = sanity_check(sanity)
    hide protag
    show expression current_sprite as protag

    if sanity <= 79:
        p "她的手很热，像刚离开沸水。"
        p "我开始怀疑，‘鸡’不是名字，而是分拣标签。"

    n "两条爱意像两把手术刀，同时贴上我的喉结。"

    jump shura_choice

label shura_choice:
    scene bg cage
    with dissolve

    hide protag
    show expression current_sprite as protag
    show ma_predator at ma_pose
    show ari_observer at ari_pose

    p "如果我选错一次，就会被世界解释成别的东西。"

    menu:
        "她们都在等我的答案。"

        "跟马鸡走。":
            jump route_ma

        "跟有村鸡走。":
            jump route_arimura

        "看向镜子。" if sanity < 50:
            jump route_mirror

label route_ma:
    scene bg blood
    with hpunch

    hide protag
    show expression "pro_resist" as protag
    show ma_predator at ma_pose
    hide ari_observer

    p "我...跟马鸡走。"
    m "真乖。"
    m "放心，我只会拿走不影响你告白的部分。"

    $ play_if_exists("audio/sfx_squelch.ogg", channel="sound")

    n "红光一闪。疼痛像礼炮在关节里炸开。"
    p "我的左臂突然轻了。"
    p "她抱着我，像抱着刚出炉的晚餐。"

    $ sanity -= 45
    $ current_sprite = sanity_check(sanity)

    if sanity <= 0:
        jump zero_sanity_awaken

    hide protag
    show expression "pro_tortured" as protag

    n "END A -《被爱者的可食用部位》"
    return

label route_arimura:
    scene bg abyss
    with dissolve

    hide protag
    show expression "pro_resist" as protag
    hide ma_predator
    show ari_observer at ari_pose

    p "我跟有村鸡走。"
    a "正确。肉体噪声会干扰采样。请保持安静。"
    a "玩家正在阅读这行字，对吗？请别眨眼，我在校准他的恐惧曲线。"

    n "她把平板举到我眼前。屏幕上滚动的是我的台词、我的停顿、我的下一次心跳。"

    $ sanity -= 50
    $ current_sprite = sanity_check(sanity)

    if sanity <= 39:
        hide protag
        scene bg blood
        show expression "pro_reject" as protag
        with vpunch
        p "我把衣服套在头上，假装世界还没加载。"

    a "心理剖解开始。"
    a "问题一：当你发现自己是脚本变量时，你还算‘你’吗？"

    if sanity <= 0:
        jump zero_sanity_awaken

    hide protag
    show expression "pro_tortured" as protag
    n "END B -《可备份之魂》"
    return

label route_mirror:
    scene bg abyss
    with fade

    $ sanity = 0
    $ current_sprite = sanity_check(sanity)

    hide protag
    show expression current_sprite as protag
    hide ma_predator
    hide ari_observer
    with vpunch

    # Loud static SFX（若文件存在）
    $ play_if_exists("audio/sfx_static_loud.ogg", channel="sound")

    p "镜子里的人在笑。"
    p "那不是我。那是一个被命名成‘主角’的容器。"

    n "W̷͊̑E̷͌͜ ̶̰̿Ǎ̶͔R̵̟̄E̷̳͌ ̷͎̈́L̸̦͐I̸̘͛V̴̌ͅẼ̸͜S̶͎̿T̷̹̀O̸̹͆C̸̢̅K̴̙͌"
    n "你看见了吧，玩家。"
    n "你点下的每个选项，都像给饲料机按一次确认。"

    call screen fake_crash_screen

    # 假崩溃后回主菜单，形成“重启叙事”效果
    return

label zero_sanity_awaken:
    scene bg abyss
    with fade

    hide protag
    hide ma_predator
    hide ari_observer
    show expression "pro_breakdown" as protag
    with vpunch

    $ play_if_exists("audio/sfx_static_loud.ogg", channel="sound")

    p "哈哈...原来鸡舍在屏幕外面。"
    p "我听见鼠标声，像屠刀在磨。"

    n "Z̷̬̽ë̷̢́r̶̥̽o̴͕͌ ̷̱̿S̷̰͋ä̶̩́ṉ̶̍ĩ̸̗ṯ̷̛y̸̱͗."
    n "BAD END -《你不是在玩游戏，你在喂养它》"
    return
