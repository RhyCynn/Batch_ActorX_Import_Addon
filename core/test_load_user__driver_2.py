import json
import bpy

from magicattr import set

from .logging import Echo
from .core import Configuration as config

echo = Echo()


# --------------------------------------------------------------------------------------------------
def load_driver_file(driver_file: str) -> dict[str, any] | None:
    if not driver_file:
        print("driver not found")
        return
    with open(driver_file, "r") as input_file:
        print("driver found")
        return json.load(input_file)


# --------------------------------------------------------------------------------------------------
def load_material_properties(new_node: bpy.types.Node, driver_item: dict):
    material_list = [
        "ueviewer_mat",
        "texture_path",
        "diffuse_map",
        "specular_map",
        "normal_map",
    ]

    for material_item in material_list:
        [
            set(new_node.ax_props, f"{material_item}.{k}", v)
            for k, v in driver_item[material_item].items()
        ]


# --------------------------------------------------------------------------------------------------
def load_animation_properties(animation_list: list, node_tree: bpy.types.NodeTree):
    def create_node(animation_item: dict):
        new_node = node_tree.nodes.new("ActorXAnimationNode")
        # new_node.location = (animation_item["node_location_x"], animation_item["node_location_y"])
        # new_node.color = (
        #     animation_item["node_color_r"],
        #     animation_item["node_color_g"],
        #     animation_item["node_color_b"],
        # )
        # new_node.ax_props["node_uuid"] = animation_item["node_uuid"]
        # new_node.ax_props["parent_node_uuid"] = animation_item["parent_node_uuid"]

        [
            setattr(new_node.ax_props, k, v)
            for k, v in animation_item.items()
            if k
            not in [
                "ueviewer_mat",
                "texture_path",
                "diffuse_map",
                "specular_map",
                "normal_map",
                "mesh_list",
                "animation_list",
            ]
        ]

        new_node.location = (animation_item["node_location_x"], animation_item["node_location_y"])
        new_node.color = (
            animation_item["node_color_r"],
            animation_item["node_color_g"],
            animation_item["node_color_b"],
        )

        target_node = next(
            x
            for x in node_tree.nodes
            if x.ax_props["node_uuid"] == new_node.ax_props["parent_node_uuid"]
        )

        if target_node:
            links = node_tree.links
            links.new(new_node.outputs["animation_socket"], target_node.inputs["animation_socket"])

        if config.debug_flags["echo_node_connections"]:
            echo.value("Source Node", new_node.name)
            echo.value("Target Node", target_node.name)

    # ----------------------------------------------------------------------------------------------
    for animation_item in animation_list:
        create_node(animation_item=animation_item)


# --------------------------------------------------------------------------------------------------
def load_mesh_properties(mesh_list: list, node_tree: bpy.types.NodeTree):
    def create_node(mesh_item: dict):
        new_node = node_tree.nodes.new("ActorXMeshNode")

        [
            setattr(new_node.ax_props, k, v)
            for k, v in mesh_item.items()
            if k
            not in [
                "ueviewer_mat",
                "texture_path",
                "diffuse_map",
                "specular_map",
                "normal_map",
            ]
        ]

        load_material_properties(new_node=new_node, driver_item=mesh_item)

        # [
        #     setattr(new_node.ax_props.ueviewer_mat, k, v)
        #     for k, v in mesh_item["ueviewer_mat"].items()
        # ]

        # [
        #     setattr(new_node.ax_props.texture_path, k, v)
        #     for k, v in mesh_item["texture_path"].items()
        # ]

        # [setattr(new_node.ax_props.diffuse_map, k, v) for k, v in mesh_item["diffuse_map"].items()]

        # [
        #     setattr(new_node.ax_props.specular_map, k, v)
        #     for k, v in mesh_item["specular_map"].items()
        # ]

        # [setattr(new_node.ax_props.normal_map, k, v) for k, v in mesh_item["normal_map"].items()]

        new_node.location = (mesh_item["node_location_x"], mesh_item["node_location_y"])
        new_node.color = (
            mesh_item["node_color_r"],
            mesh_item["node_color_g"],
            mesh_item["node_color_b"],
        )

        target_node = next(
            x
            for x in node_tree.nodes
            if x.ax_props["node_uuid"] == new_node.ax_props["parent_node_uuid"]
        )

        if target_node:
            links = node_tree.links
            links.new(new_node.outputs["mesh_socket"], target_node.inputs["mesh_socket"])

        if config.debug_flags["echo_node_connections"]:
            echo.value("        Source Node", new_node.name)
            echo.value("        Target Node", target_node.name)

    # ----------------------------------------------------------------------------------------------
    for mesh_item in mesh_list:
        create_node(mesh_item=mesh_item)

        # load_material_properties(driver_item=mesh_item, node_tree=node_tree)


# --------------------------------------------------------------------------------------------------
def load_model_properties(model_list: list, node_tree: bpy.types.NodeTree):
    def create_node(model_item: dict):
        new_node = node_tree.nodes.new("ActorXModelNode")
        # new_node.location = (model_item["node_location_x"], model_item["node_location_y"])
        # new_node.color = (
        #     model_item["node_color_r"],
        #     model_item["node_color_g"],
        #     model_item["node_color_b"],
        # )
        # new_node.ax_props["node_uuid"] = model_item["node_uuid"]
        # new_node.ax_props["parent_node_uuid"] = model_item["parent_node_uuid"]

        # for k, v in model_item.items():
        #     print(k, v)

        # for k, v in model_item.items():
        #     print(k, ":", v)
        #     setattr(new_node.ax_props, k, v)

        [
            setattr(new_node.ax_props, k, v)
            for k, v in model_item.items()
            if k
            not in [
                "ueviewer_mat",
                "texture_path",
                "diffuse_map",
                "specular_map",
                "normal_map",
                "mesh_list",
                "animation_list",
            ]
        ]

        load_material_properties(new_node=new_node, driver_item=model_item)

        # [
        #     setattr(new_node.ax_props.ueviewer_mat, k, v)
        #     for k, v in model_item["ueviewer_mat"].items()
        # ]

        # [
        #     setattr(new_node.ax_props.texture_path, k, v)
        #     for k, v in model_item["texture_path"].items()
        # ]

        # [setattr(new_node.ax_props.diffuse_map, k, v) for k, v in model_item["diffuse_map"].items()]

        # [
        #     setattr(new_node.ax_props.specular_map, k, v)
        #     for k, v in model_item["specular_map"].items()
        # ]

        # [setattr(new_node.ax_props.normal_map, k, v) for k, v in model_item["normal_map"].items()]

        new_node.location = (model_item["node_location_x"], model_item["node_location_y"])
        new_node.color = (
            model_item["node_color_r"],
            model_item["node_color_g"],
            model_item["node_color_b"],
        )

        target_node = next(
            x
            for x in node_tree.nodes
            if x.ax_props["node_uuid"] == new_node.ax_props["parent_node_uuid"]
        )

        if target_node:
            links = node_tree.links
            links.new(new_node.outputs["model_socket"], target_node.inputs["model_socket"])

        if config.debug_flags["echo_node_connections"]:
            echo.value("    Source Node", new_node.name)
            echo.value("    Target Node", target_node.name)

    # ----------------------------------------------------------------------------------------------
    for model_item in model_list:
        create_node(model_item=model_item)

        # load_material_properties(driver_item=model_item, node_tree=node_tree)

        mesh_list = [m for m in model_item["mesh_list"]]
        load_mesh_properties(mesh_list=mesh_list, node_tree=node_tree)

        animation_list = [m for m in model_item["animation_list"]]
        load_animation_properties(animation_list=animation_list, node_tree=node_tree)


# --------------------------------------------------------------------------------------------------
def load_import_properties(import_node_data: dict, node_tree: bpy.types.NodeTree):
    new_node = node_tree.nodes.new("ActorXImportNode")
    new_node.location = (import_node_data["node_location_x"], import_node_data["node_location_y"])
    new_node.color = (
        import_node_data["node_color_r"],
        import_node_data["node_color_g"],
        import_node_data["node_color_b"],
    )
    new_node.ax_props["node_uuid"] = import_node_data["node_uuid"]
    new_node.ax_props["parent_node_uuid"] = import_node_data["parent_node_uuid"]


# --------------------------------------------------------------------------------------------------
# def process_import_driver(driver_file_name: str, node_tree: bpy.types.NodeTree):
def process_import_driver(driver: str) -> None:
    # def add_new_node_tree(node_tree: bpy.types.NodeTree)-> None:
    def add_new_node_tree()-> bpy.types.NodeTree:
        for window in bpy.context.window_manager.windows:
            for area in window.screen.areas:
                if area.ui_type == 'ActorXImportNodeTree':
                    new_tree = bpy.data.node_groups.new("ActorX Import Node Tree", "ActorXImportNodeTree")
                    area.spaces.active.node_tree = bpy.data.node_groups.get(new_tree.name)

                    return new_tree

    # ----------------------------------------------------------------------------------------------
    # driver_file_name = "D:/_development/Blender. Addons. Projects/addons/Batch_ActorX_Import_Addon/user_drivers/full h20 f04 h02 import.json"
    # process_import_driver(driver_file_name=driver_file_name, node_tree=node_tree)

    if driver_data := load_driver_file(driver):
        # node_tree = bpy.data.node_groups["ActorX Import Node Tree"]
        new_tree = add_new_node_tree()

        load_import_properties(driver_data["actorx_import"], node_tree=new_tree)
        model_list = [m for m in driver_data["model_list"]]

        load_model_properties(model_list=model_list, node_tree=new_tree)

        mesh_list = [m for m in driver_data["mesh_list"]]

        load_mesh_properties(mesh_list=mesh_list, node_tree=new_tree)


# --------------------------------------------------------------------------------------------------
# for window in bpy.context.window_manager.windows:
#     for area in window.screen.areas:
#         if area.ui_type == 'ActorXImportNodeTree':
#             new_tree = bpy.data.node_groups.new("ActorX Import Node Tree", "ActorXImportNodeTree")
#             area.spaces.active.node_tree = bpy.data.node_groups.get(new_tree.name)
#             # area.spaces.active.node_tree = bpy.data.node_groups["ActorX Import Node Tree"]