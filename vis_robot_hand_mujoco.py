import mujoco
import numpy as np
import glfw
from OpenGL.GL import *
import transform3d 
[ 0.42539772,  0.29364078,  0.64455079, -1.61522511,  2.66876378,
       -0.00619505]
# raise

# 加载模型
model = mujoco.MjModel.from_xml_path('right_hand_tac3D_with_site.xml')
data = mujoco.MjData(model)

# 初始化 GLFW
if not glfw.init():
    raise Exception("Failed to initialize GLFW")

# 创建主窗口（初始不可见）
glfw.window_hint(glfw.VISIBLE, glfw.FALSE)
window = glfw.create_window(1200, 900, "MuJoCo Hand Visualization", None, None)
glfw.window_hint(glfw.VISIBLE, glfw.TRUE)
if not window:
    glfw.terminate()
    raise Exception("Failed to create GLFW window")

glfw.make_context_current(window)

# 创建可视化上下文
scene = mujoco.MjvScene(model, maxgeom=1000)
context = mujoco.MjrContext(model, mujoco.mjtFontScale.mjFONTSCALE_150.value)

# 设置相机
camera = mujoco.MjvCamera()
camera.type = mujoco.mjtCamera.mjCAMERA_FREE
camera.lookat = [0.3610493, -0.4910307, 0.20272994]
camera.distance = 0.5
camera.azimuth = 120
camera.elevation = 10

# 设置初始关节角度
initial_joint_positions = np.zeros(23)

data.qpos[:len(initial_joint_positions)] = initial_joint_positions

# 前向计算
mujoco.mj_forward(model, data)

# 渲染初始帧
viewport = mujoco.MjrRect(0, 0, 1200, 900)
mujoco.mjv_updateScene(model, data, mujoco.MjvOption(), None, camera, mujoco.mjtCatBit.mjCAT_ALL.value, scene)
mujoco.mjr_render(viewport, scene, context)

# 读取像素数据
width, height = 1200, 900
rgb = np.zeros((height, width, 3), dtype=np.uint8)
depth = np.zeros((height, width, 1), dtype=np.float32)
mujoco.mjr_readPixels(rgb, depth, viewport, context)
rgb = np.flipud(rgb)  # 垂直翻转图像

# 创建图像显示窗口
image_window = glfw.create_window(width, height, "Press any key to continue", None, None)
if not image_window:
    glfw.terminate()
    raise Exception("Failed to create image window")

glfw.make_context_current(image_window)

# 创建并绑定纹理
texture = glGenTextures(1)
glBindTexture(GL_TEXTURE_2D, texture)
glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, width, height, 0, GL_RGB, GL_UNSIGNED_BYTE, rgb)
glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

# 渲染纹理
glClear(GL_COLOR_BUFFER_BIT)
glEnable(GL_TEXTURE_2D)
glBindTexture(GL_TEXTURE_2D, texture)
glBegin(GL_QUADS)
glTexCoord2f(0, 0); glVertex2f(-1, -1)
glTexCoord2f(1, 0); glVertex2f(1, -1)
glTexCoord2f(1, 1); glVertex2f(1, 1)
glTexCoord2f(0, 1); glVertex2f(-1, 1)
glEnd()
glfw.swap_buffers(image_window)

# 等待按键
while not glfw.window_should_close(image_window):
    glfw.poll_events()
    if glfw.get_key(image_window, glfw.KEY_A) == glfw.PRESS:
        glfw.set_window_should_close(image_window, True)

# 清理图像窗口
glfw.destroy_window(image_window)

# 切换到主窗口上下文并显示
glfw.make_context_current(window)
glfw.show_window(window)

glfw.terminate()
