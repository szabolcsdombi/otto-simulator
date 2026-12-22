import math
import os
import sys

import moderngl
import ottosim
import pygame

data = os.path.join(os.path.dirname(__file__), 'data')
shaders = os.path.join(os.path.dirname(__file__), 'shaders')

ctx = moderngl.get_context()

for name in os.listdir(shaders):
    with open(os.path.join(shaders, name)) as f:
        ctx.shaders[name] = f.read()

size = pygame.display.get_window_size()
scale = size[1] / 1080.0


def make_screen(lines):
    font = pygame.font.Font(None, int(64 * scale))
    surface = pygame.Surface(size)
    for i, line in enumerate(lines):
        text = font.render(line, True, 'white')
        surface.blit(text, ((size[0] - text.get_width()) // 2, size[1] // 2 - int(40 * scale) * len(lines) + i * int(80 * scale)))
    return ctx.texture(size, 'rgba8unorm', pygame.image.tobytes(surface, 'RGBA', True))


start_screen = make_screen(['Click to Start'])
paused_screen = make_screen(['Paused', 'press [ENTER] to continue', 'press [ESCAPE] to exit'])

ctx.screen.size = size
image = ctx.texture(size, 'rgba8unorm', multisampled=True)
depth = ctx.texture(size, 'depth24plus', multisampled=True)
framebuffer = ctx.framebuffer([image, depth])
framebuffer.clear_color = (0.0, 0.0, 0.0, 1.0)

uniform_buffer = ctx.buffer(size=64)
vertex_buffer = ctx.buffer(open(os.path.join(data, 'otto.mesh.bin'), 'rb').read())
vertex_array = ctx.vertex_array(vertex_buffer.bind('3f 3f 4nu1', 0, 1, 2))

shapes = []
for first, count in [(0, 774), (774, 180), (954, 336), (1290, 180), (1470, 336), (1806, 1248)]:
    pipeline = ctx.pipeline(
        'otto.vert',
        'otto.frag',
        uniform_buffers={'Common': 0},
        uniforms={'position': 'vec3', 'rotation': 'vec4'},
        vertex_array=vertex_array,
        framebuffer=framebuffer,
        resources=ctx.resources(uniform_buffers={0: uniform_buffer}),
        first=first,
        vertices=count,
        depth_test=True,
        cull_face='back',
    )
    pipeline['position'] = (0.0, 0.0, 0.0)
    pipeline['rotation'] = (0.0, 0.0, 0.0, 1.0)
    shapes.append(pipeline)

ui_texture = ctx.texture(size, 'rgba8unorm')
ui = ctx.pipeline(
    'ui.vert',
    'ui.frag',
    samplers={'Texture': 0},
    vertex_array=ctx.empty_vertex_array,
    framebuffer=ctx.framebuffer([image]),
    resources=ctx.resources(samplers={0: ctx.sampler(ui_texture)}),
    vertices=3,
    blend={
        'src': 'src_alpha',
        'dst': 'one_minus_src_alpha',
        'src_alpha': 'zero',
        'dst_alpha': 'one',
    },
)


def jump(t, b):
    return [0.0, math.cos(t * math.pi * 3.0) * 0.5 * b, 0.0, -math.cos(t * math.pi * 3.0) * 0.5 * b]


def dance(t, b):
    return [0.0, math.sin(t * math.pi * 3.0) * 0.5 * b, 0.0, math.sin(t * math.pi * 3.0) * 0.5 * b]


def balance(t, b):
    return [0.0, -0.8 * b + math.sin(t * 4.2) * 0.2 * b, 0.0, 0.8 * b + math.sin(t * 4.2) * 0.2 * b]


def turn_left(t, b):
    return [math.sin(t * math.pi * 3.0) * 0.5 * b, math.cos(t * math.pi * 3.0) * 0.25 * b, 0.0, 0.0]


def turn_right(t, b):
    return [0.0, 0.0, math.sin(t * math.pi * 3.0) * 0.5 * b, math.cos(t * math.pi * 3.0) * 0.25 * b]


def walk(t, b, k=0.0):
    return [
        math.sin(t * math.pi * 3.0) * 0.5 * b,
        math.cos(t * math.pi * 3.0) * 0.5 * b * (1.0 + k),
        -math.sin(t * math.pi * 3.0) * 0.5 * b,
        -math.cos(t * math.pi * 3.0) * 0.5 * b * (1.0 - k),
    ]


motions = [jump, dance, balance, turn_left, turn_right]
labels = [('Jump', '1'), ('Dance', '2'), ('Balance', '3'), ('Left', '4'), ('Right', '5'), ('Walk', '6'), ('Reset', 'Space')]

button_size = (int(200 * scale), int(80 * scale))
button_gap = int(16 * scale)
buttons_left = (size[0] - len(labels) * button_size[0] - (len(labels) - 1) * button_gap) // 2
buttons_top = int(48 * scale)
buttons = [pygame.Rect(buttons_left + i * (button_size[0] + button_gap), buttons_top, *button_size) for i in range(len(labels))]

label_font = pygame.font.Font(None, int(44 * scale))
hint_font = pygame.font.Font(None, int(28 * scale))


def draw_ui(held, hover):
    surface = pygame.Surface(size, pygame.SRCALPHA)
    for i, (rect, (label, hint)) in enumerate(zip(buttons, labels)):
        on = i < len(held) and held[i]
        fill = (235, 235, 235, 230) if on else (40, 40, 40, 200)
        color = (20, 20, 20) if on else (230, 230, 230)
        pygame.draw.rect(surface, fill, rect, border_radius=int(16 * scale))
        if i == hover:
            pygame.draw.rect(surface, (255, 255, 255, 255), rect, width=max(int(3 * scale), 1), border_radius=int(16 * scale))
        text = label_font.render(label, True, color)
        surface.blit(text, (rect.centerx - text.get_width() // 2, rect.y + int(14 * scale)))
        text = hint_font.render(hint, True, color)
        surface.blit(text, (rect.centerx - text.get_width() // 2, rect.bottom - text.get_height() - int(10 * scale)))
    ui_texture.write(pygame.image.tobytes(surface, 'RGBA', True))


def hit(pos):
    for i, rect in enumerate(buttons):
        if rect.collidepoint(pos):
            return i
    return -1


env = ottosim.make('Otto-v0')
env.reset()


class g:
    state = 'start'
    t = 0.0
    held = (False, False, False, False, False, False)
    blending = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    prev_action = (0.0, 0.0, 0.0, 0.0)
    hover = -1
    ui = None
    heading = 0.0


def get_yaw():
    head = memoryview(env.bones()).cast('f')
    return 2.0 * math.atan2(head[5], head[6])


def reset():
    env.reset()
    g.heading = get_yaw()
    g.t = 0.0
    g.blending = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    g.prev_action = (0.0, 0.0, 0.0, 0.0)


def frame():
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        escape = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        enter = event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN
        click = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1

        if g.state == 'start':
            if escape and sys.platform != 'emscripten':
                pygame.quit()
                raise SystemExit
            if enter or click:
                g.state = 'play'
        elif g.state == 'paused':
            if escape and sys.platform != 'emscripten':
                pygame.quit()
                raise SystemExit
            if escape:
                reset()
                g.state = 'start'
            if enter or click:
                g.state = 'play'
        elif escape:
            g.state = 'paused'
        elif click and hit(event.pos) == 6:
            reset()
        elif event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_r):
            reset()

    if g.state != 'play':
        ctx.start_frame()
        ctx.copy_texture(start_screen if g.state == 'start' else paused_screen, ctx.screen)
        ctx.end_frame()
        pygame.display.flip()
        return

    g.hover = hit(pygame.mouse.get_pos())
    keys = pygame.key.get_pressed()
    mouse = pygame.mouse.get_pressed()[0]
    g.held = tuple(keys[pygame.K_1 + i] or (mouse and g.hover == i) for i in range(6))
    g.blending = tuple(min(max(b + (0.1 if on else -0.1), 0.0), 1.0) for b, on in zip(g.blending, g.held))

    for k in range(5):
        yaw = get_yaw()
        if not g.held[5] or g.held[3] or g.held[4]:
            g.heading = yaw
        steer = min(max(-2.0 * math.remainder(yaw - g.heading, math.tau), -0.8), 0.8)
        g.t += 1.0 / 300.0
        c = (k + 1) / 5.0
        total = sum(g.blending)
        new_action = [0.0, 0.0, 0.0, 0.0]
        for motion, b in zip(motions, g.blending):
            new_action = [x + y for x, y in zip(new_action, motion(g.t, b))]
        new_action = [x + y for x, y in zip(new_action, walk(g.t, g.blending[5], steer))]
        if total > 1.0:
            new_action = [x / total for x in new_action]
        action = [u * c + v * (1.0 - c) for u, v in zip(new_action, g.prev_action)]
        g.prev_action = tuple(new_action)
        env.step(action)

    ui_state = (g.held, g.hover)
    if ui_state != g.ui:
        g.ui = ui_state
        draw_ui(*ui_state)

    bones = memoryview(env.bones()).cast('f')
    for i in range(5):
        shapes[i]['position'] = tuple(bones[i * 7 : i * 7 + 3])
        shapes[i]['rotation'] = tuple(bones[i * 7 + 3 : i * 7 + 7])

    ctx.start_frame()
    uniform_buffer.write(moderngl.camera((0.0, -0.34, 0.16), (0.0, 0.0, 0.07), fov=45.0, aspect=size[0] / size[1]))
    framebuffer.clear()
    for shape in shapes:
        shape.run()
    ui.run()
    ctx.present(image)
    ctx.end_frame()
    pygame.display.flip()
