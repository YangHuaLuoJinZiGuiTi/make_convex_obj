# Get convex hulls of a 3D model using CoACD
import coacd
import trimesh
import numpy as np
def get_sensors_convex(input_file="assets/Tac3D-DL1-model.obj",
                       output_file = "assets/sensor_simplified.stl"):
    """
    input_file: str, path to the input 3D model file (e.g., .obj)
    output_file: str, path to save the simplified convex hull model
    This function uses CoACD to simplify the input 3D model into convex hulls.
    """

    mesh = trimesh.load(input_file, force="mesh")
    mesh = coacd.Mesh(mesh.vertices, mesh.faces)
    result = coacd.run_coacd(
        mesh,
        threshold=0.1,           # 提高凸度阈值 (默认约0.05)
        max_convex_hull=2,        # 最大凸包数量限制
        preprocess_mode='auto',   # 启用自动预处理
        preprocess_resolution=20, # 预处理分辨率(可降低)
        resolution=1000,          # 体素化分辨率(可适当降低)
        mcts_nodes=10,            # 减少MCTS搜索节点
        mcts_iterations=50,       # 减少MCTS迭代次数
        mcts_max_depth=3,         # 限制分解深度
        pca=False,                # 关闭PCA轴对齐
        merge=True,               # 保持合并功能
        decimate=0.8,             # 保持网格简化
        max_ch_vertex=500,        # 限制凸包最大顶点数
        seed=42,                   # 固定随机种子

    )
    
    mesh_parts = []
    for vs, fs in result:
        mesh_parts.append(trimesh.Trimesh(vs, fs))
    scene = trimesh.Scene()
    np.random.seed(0)
    for p in mesh_parts:
        p.visual.vertex_colors[:, :3] = (np.random.rand(3) * 255).astype(np.uint8)
        scene.add_geometry(p)
    scene.export(output_file)



def check(file_path = "assets/sensor.stl"):
    """
    Check .stl object's physical size and return the longest edge length.
    """

    real_sensor = file_path
    mesh = trimesh.load(real_sensor)  # 替换为你的 STL 文件路径

    # 2. 计算边界框尺寸
    bbox_size = mesh.bounding_box.extents  # 返回 [长, 宽, 高]

    # 3. 找到最长边
    longest_length = np.max(bbox_size)  # 最长边

    # 4. 打印结果
    print("边界框尺寸 (长, 宽, 高):", bbox_size)
    print("最长边:", longest_length)
    return longest_length * 1e-3

def scale_sensor(file_path = "assets/sensor.stl",
          scale_leghth = 1e-3,
          output_path = "assets/sensor_scaled.stl"):
    input_path = file_path  # 替换为你的 STL 文件路径
    mesh = trimesh.load(input_path)


    if not mesh.is_watertight:
        print("警告: 模型未封闭，可能影响后续操作！")

    scale_factor = scale_leghth  # 缩放比例，例如缩小到50%
    mesh.apply_scale(scale_factor)  # 均匀缩放
    mesh.export(output_path)
    print(f"缩放后的模型已保存到: {output_path}")
    original_bbox_size = mesh.bounding_box.extents
    print("原始边界框尺寸:", original_bbox_size)
    print("缩放后边界框尺寸:", mesh.bounding_box.extents)
    return output_path

def align_sensor(tip_file = "assets/tip.obj", 
                 sensor_file = "assets/sensor_simplified_scaled.stl",
                 export_file = "assets/sensor_aligned.stl",
                 show=False):
    """
    Align the center of sensor_file to the center of tip_file, and export to export_file.
    NOTE: show=False to generate file.
    """

    mesh_a = trimesh.load(sensor_file)
    mesh_b = trimesh.load(tip_file)

    # 2. 计算模型 B 的几何中心
    b_center = mesh_b.bounding_box.centroid  # 包围盒中心

    # 3. 计算模型 A 的几何中心
    a_center = mesh_a.bounding_box.centroid

    # 4. 计算平移向量
    translation = b_center - a_center

    # 5. 将模型 A 平移到模型 B 的几何中心
    mesh_a.apply_translation(translation)
    if show:
        scene = trimesh.Scene([mesh_a, mesh_b])
        scene.show()
    mesh_a.export(export_file)


if __name__ == "__main__":

    # 1. get sensor's convex hulls
    input_file = "assets/Tac3D-DL1-model.obj"
    output_file = "assets/sensor_simplified.stl"
    get_sensors_convex(input_file, output_file)


    # 2. scale sensor according to the real size

    # 2. align sensors
    align_sensor(
        tip_file=input_file,
        sensor_file=output_file,
        export_file="assets/sensor_aligned_2025_7_19.stl",
        show=False
    )

    # 3. Manual adjust rotation in MeshMixer

    # 4. Substitute assets in xml file

    # real_longest_length = check()

    # __ = check(output)
    # path = scale_sensor(file_path="assets/")

    # align_sensor(tip_file="assets/thumb_tip.obj",
    #              export_file="assets/th_sensors.obj")
    
    # align_sensor(tip_file="assets/thumb_tip.obj",
    #              sensor_file="assets/vis_sensor_align.stl",
    #              export_file="assets/th_sensors_vis.obj")
    # get_sensors_convex()

    # scale_sensor(file_path="./assets/Tac3D-DL1-model.obj",
    #                 scale_leghth=1e-3,
    #                 output_path="./assets/sensor_scaled_vis.stl")
    
    # align_sensor(tip_file="./assets/th_sensor_tip.obj",
    #              sensor_file="./assets/sensor_scaled_vis.stl",
    #              export_file="./assets/th_sensor_vis.stl",
    #              show=False)