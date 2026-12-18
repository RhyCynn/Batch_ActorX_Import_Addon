import bpy
from dataclasses import dataclass
from bpy.types import Context, Node, NodeSocket
from magicattr import get

from .core.core import Configuration as config
from .core.logging import Echo, SectionHeader
from .engine.common import (
    dump_json_file,
    dump_yaml_file,
    timestamp_log_file,
)

echo = Echo()


@dataclass
class Indent:
    model_level: int = 0
    mesh_level: int = 0
    animation_level: int = 0


# ----------------------------------------------------------------------------------------
def get_node_size_loc_color(source_node: Node) -> dict[str, float | int]:
    """add the location, size and color of the node to the driver properties"""

    node_props = {}

    node_props["node_location_x"] = float(source_node.location.x)
    node_props["node_location_y"] = float(source_node.location.y)
    node_props["node_height"] = int(source_node.height)
    node_props["node_width"] = int(source_node.width)
    node_props["node_color_r"] = float(source_node.color.r)
    node_props["node_color_g"] = float(source_node.color.g)
    node_props["node_color_b"] = float(source_node.color.b)

    return node_props


# ----------------------------------------------------------------------------------------
# @SectionHeader()
def process_animation_node(animation_node: Node, root: bool) -> dict[str, str | int]:
    leading = True if root else False

    indent = Indent.model_level * "    " + Indent.animation_level * "    "
    echo.message(f"{indent}: {animation_node.name}", leading_line=leading)

    if (
        animation_socket := animation_node.inputs.get("animation_socket")
    ) and animation_socket.is_linked:
        process_animation_node(animation_socket.links[0].from_node, root=False)


# ----------------------------------------------------------------------------------------
# @SectionHeader()
def process_mesh_node(
    mesh_node: Node, root: bool, mesh_list: list
) -> dict[str, str | int]:
    leading = True if root else False

    indent = Indent.model_level * "    " + Indent.mesh_level * "    "
    echo.message(f"{indent}: {mesh_node.name}", leading_line=leading)

    node_props = get_node_size_loc_color(source_node=mesh_node)

    mesh_props = {
        key: getattr(mesh_node.ax_props, key)
        for key in mesh_node.ax_props.keys()
        if key
        not in [
            "ueviewer_mat",
            "texture_path",
            "diffuse_map",
            "specular_map",
            "normal_map",
        ]
    } | node_props

    material_props = {}

    # mesh_list.append(mesh_props)

    if (mesh_socket := mesh_node.inputs.get("mesh_socket")) and mesh_socket.is_linked:
        mesh_list.append(
            process_mesh_node(
                mesh_socket.links[0].from_node, root=False, mesh_list=mesh_list
            )
        )

    return node_props | mesh_props | material_props


# ----------------------------------------------------------------------------------------
# @SectionHeader()
def process_model_node(model_node: Node, root: bool) -> dict[str, str | int]:
    leading = True if root else False

    indent = Indent.model_level * "    "
    echo.message(f"{indent}: {model_node.name}", leading_line=leading)

    node_props = get_node_size_loc_color(source_node=model_node)

    model_props = {
        key: getattr(model_node.ax_props, key)
        for key in model_node.ax_props.keys()
        if key
        not in [
            "ueviewer_mat",
            "texture_path",
            "diffuse_map",
            "specular_map",
            "normal_map",
        ]
    }

    material_props = {}

    # model_props["mesh_list"] = process_mesh_sockets(model_node)
    # echo.items(model_props["mesh_list"], header="mesh_list")

    # model_props.ax_props["mesh_list"] = []

    mesh_list = []

    if (mesh_socket := model_node.inputs.get("mesh_socket")) and mesh_socket.is_linked:
        Indent.mesh_level += 1
        model_props["mesh_list"] = process_mesh_node(
            mesh_node=mesh_socket.links[0].from_node,
            root=True,
            mesh_list=mesh_list,
        )
        Indent.mesh_level -= 1

    # print()
    # print("mesh_list")
    # [print(x) for x in model_node.ax_props["mesh_list"]]

    # if (
    #     animation_socket := model_node.inputs.get("animation_socket")
    # ) and animation_socket.is_linked:
    #     Indent.animation_level += 1
    #     process_animation_node(animation_socket.links[0].from_node, root=True)
    #     Indent.animation_level -= 1

    if (model_socket := model_node.inputs.get("model_socket")) and model_socket.is_linked:
        Indent.model_level += 1
        model_props["child_model"] = process_model_node(
            model_socket.links[0].from_node, root=True
        )
        Indent.model_level -= 1

    return node_props | model_props | material_props


# ----------------------------------------------------------------------------------------
# @SectionHeader()
def process_mesh_sockets(source_node: Node) -> dict[str, str | int]:
    mesh_sockets = [
        x for x in source_node.inputs if x.is_linked and x.name == "mesh_socket"
    ]

    mesh_list = []

    for mesh_socket in mesh_sockets:
        mesh_list.append(
            process_mesh_node(
                mesh_node=mesh_socket.links[0].from_node, root=True, mesh_list=mesh_list
            )
        )

    return mesh_list


# ----------------------------------------------------------------------------------------
# @SectionHeader()
def process_model_sockets(source_node: Node) -> dict[str, str | int]:
    model_sockets = [
        x for x in source_node.inputs if x.is_linked and x.name == "model_socket"
    ]

    model_list = []

    for model_socket in model_sockets:
        model_list.append(
            process_model_node(
                model_node=model_socket.links[0].from_node,
                root=True,
            )
        )

    return model_list


# ----------------------------------------------------------------------------------------
# @SectionHeader()
def get_node_tree_as_dict(context: Context, source_repr: str) -> None:
    echo.message()

    actorx_driver = {}

    # grab the root node first
    import_node = get(bpy, source_repr)
    # actorx_driver["actorx_import"] = process_import_node(import_node)

    # then get the rest of the nodes in the tree
    actorx_driver["model_list"] = process_model_sockets(import_node)
    echo.items(actorx_driver["model_list"], header="model_list")

    actorx_driver["mesh_list"] = process_mesh_sockets(import_node)
    echo.items(actorx_driver["mesh_list"], header="mesh_list")

    # dump the dict to json and / or yaml
    # if config.user_settings["options"]["dump_nodes_to_json"]:
    #     json_file_name = timestamp_log_file(config.user_drivers / "nodes.json")
    #     dump_json_file(json_file_name, actorx_driver)
    # if config.user_settings["options"]["dump_nodes_to_yaml"]:
    #     yaml_file_name = timestamp_log_file(config.user_drivers / "nodes.yaml")
    #     dump_yaml_file(yaml_file_name, actorx_driver)
