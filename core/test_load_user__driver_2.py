import json
import bpy


# --------------------------------------------------------------------------------------------------
def load_driver_file(driver_file: str) -> dict[str, any] | None:
    if not driver_file:
        print("driver not found")
        return
    with open(driver_file, "r") as input_file:
        print("driver found")
        return json.load(input_file)


# --------------------------------------------------------------------------------------------------
def load_material_properties(driver_item: dict, node_tree: bpy.types.NodeTree):
    material_list = [
        "ueviewer_mat",
        "texture_path",
        "diffuse_map",
        "specular_map",
        "normal_map",
    ]

    # ----------------------------------------------------------------------------------------------
    for material_item in material_list:
        print()
        print(f"      {material_item}: {driver_item[material_item]['display_name']}")
        # for k, v in material_list.items():
        #     print(f"   {k}: {v}")


# --------------------------------------------------------------------------------------------------
def load_animation_properties(animation_list: list, node_tree: bpy.types.NodeTree):
    def create_node(animation_item: dict):
        new_node = node_tree.nodes.new("ActorXAnimationNode")
        new_node.location = (animation_item["node_location_x"], animation_item["node_location_y"])
        new_node.color = (
            animation_item["node_color_r"],
            animation_item["node_color_g"],
            animation_item["node_color_b"],
        )
        new_node.ax_animation_props["node_uuid"] = animation_item["node_uuid"]
        new_node.ax_animation_props["parent_node_uuid"] = animation_item["parent_node_uuid"]

    # ----------------------------------------------------------------------------------------------
    for animation_item in animation_list:
        print()
        print(f"   animation_item: {animation_item['display_name']}")
        # for k, v in animation_list.items():
        #     print(f"   {k}: {v}")

        create_node(animation_item=animation_item)


# --------------------------------------------------------------------------------------------------
def load_mesh_properties(mesh_list: list, node_tree: bpy.types.NodeTree):
    def create_node(mesh_item: dict):
        new_node = node_tree.nodes.new("ActorXMeshNode")
        new_node.location = (mesh_item["node_location_x"], mesh_item["node_location_y"])
        new_node.color = (
            mesh_item["node_color_r"],
            mesh_item["node_color_g"],
            mesh_item["node_color_b"],
        )
        new_node.ax_mesh_props["node_uuid"] = mesh_item["node_uuid"]
        new_node.ax_mesh_props["parent_node_uuid"] = mesh_item["parent_node_uuid"]

    # ----------------------------------------------------------------------------------------------
    for mesh_item in mesh_list:
        print()
        print(f"   mesh_item: {mesh_item['display_name']}")
        # for k, v in mesh_list.items():
        #     print(f"   {k}: {v}")

        create_node(mesh_item=mesh_item)

        load_material_properties(driver_item=mesh_item, node_tree=node_tree)


# --------------------------------------------------------------------------------------------------
def load_model_properties(model_list: list, node_tree: bpy.types.NodeTree):
    def create_node(model_item: dict):
        new_node = node_tree.nodes.new("ActorXModelNode")
        new_node.location = (model_item["node_location_x"], model_item["node_location_y"])
        new_node.color = (
            model_item["node_color_r"],
            model_item["node_color_g"],
            model_item["node_color_b"],
        )
        new_node.ax_model_props["node_uuid"] = model_item["node_uuid"]
        new_node.ax_model_props["parent_node_uuid"] = model_item["parent_node_uuid"]

    # ----------------------------------------------------------------------------------------------
    for model_item in model_list:
        print()
        print(f"model_item: {model_item['display_name']}")

        # for k, v in model_item.items():
        #     print(f"   {k}: {v}")

        create_node(model_item=model_item)

        load_material_properties(driver_item=model_item, node_tree=node_tree)

        mesh_list = [m for m in model_item["mesh_list"]]
        load_mesh_properties(mesh_list=mesh_list, node_tree=node_tree)

        animation_list = [m for m in model_item["animation_list"]]
        load_animation_properties(animation_list=animation_list, node_tree=node_tree)


# --------------------------------------------------------------------------------------------------
def process_import_driver(driver_file_name: str, node_tree: bpy.types.NodeTree):
    print()
    print()

    if driver_data := load_driver_file(driver_file_name):
        model_list = [m for m in driver_data["model_list"]]

        load_model_properties(model_list=model_list, node_tree=node_tree)

        mesh_list = [m for m in driver_data["mesh_list"]]

        load_mesh_properties(mesh_list=mesh_list, node_tree=node_tree)


# --------------------------------------------------------------------------------------------------
driver_file_name = "D:/_development/Blender. Addons. Projects/addons/Batch_ActorX_Import_Addon/user_drivers/full h20 f04 h02 import.json"
node_tree = bpy.data.node_groups["ActorX Import Node Tree"]
process_import_driver(driver_file_name=driver_file_name, node_tree=node_tree)
