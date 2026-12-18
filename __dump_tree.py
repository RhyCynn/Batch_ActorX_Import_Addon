# ----------------------------------------------------------------------------------------
# SPDX-FileCopyrightText: 2026 RhyCynn
#
# SPDX-License-Identifier: MIT
# ----------------------------------------------------------------------------------------

import bpy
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

"""
serialize the nodes attributes to a dictionary for the following reasons:

- addon updates: structural changes to nodes and properties can break imports
  from previous versions. to fix this nodes are serialized, deleted, updated
  and reloaded.

- saving nodes to json and / or yaml: creates a portable version of the node
  tree that can be loaded into different versions of blender or by another
  individual. note: this does not save the shader node tree.

note: in order to get the actual value of an EnumProperty instead of an index we have to
      use the attributes of the properties instead of the dictionary items.

      example: with the Axis Forward dropdown control we want the actual value e.g. "-x":
          'ax_props.from_axis_forward' will give the desired value as opposed to
          'ax_props["from_axis_forward"]' that gives the index of the selected item"""

# magicattr.get is used because the selected import node is retrieved from bpy.data
# using nested attributes created as a string by the nodes repr.
# I couldn't figure out a better way to accurately identify a node for this purpose.
# none access from operators are handled the same way since and operator cannot be passed an argument.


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


# ----------------------------------------------------------------------------------------------
def walk_animation_node(socket: NodeSocket, model_driver: dict) -> None:
    """process an animation node. chained nodes are processed recursively."""

    animation_node = socket.links[0].from_node

    get_node_size_loc_color(
        source_node=animation_node, target_properties=animation_node.ax_props
    )

    # gets the string values for EnumProperties instead the the index values
    animation_driver = {
        key: getattr(animation_node.ax_props, key)
        for key in animation_node.ax_props.keys()
    }

    model_driver["animation_list"].append(animation_driver)

    if config.debug_flags["echo_driver_items_on_dump"]:
        echo.items(animation_driver, header="Animation Driver")

    # process child animation nodes
    if (
        animation_socket := animation_node.inputs.get("animation_socket")
    ) and animation_socket.is_linked:
        walk_animation_node(socket=animation_socket, model_driver=model_driver)


# ----------------------------------------------------------------------------------------------
def walk_mesh_node(socket: NodeSocket, model_driver: dict, import_driver: dict):
    """process a mesh node. chained nodes are processed recursively."""

    # ------------------------------------------------------------------------------------------
    def load_mesh_properties(ax_props):
        # gets the string values for EnumProperties instead the the index values
        mesh_driver = {
            key: getattr(ax_props, key)
            for key in ax_props.keys()
            if key
            not in [
                "ueviewer_mat",
                "texture_path",
                "diffuse_map",
                "specular_map",
                "normal_map",
            ]
        }

        mesh_driver["ueviewer_mat"] = {
            key: getattr(ax_props.ueviewer_mat, key)
            for key in ax_props.ueviewer_mat.keys()
        }

        mesh_driver["texture_path"] = {
            key: getattr(ax_props.texture_path, key)
            for key in ax_props.texture_path.keys()
        }

        mesh_driver["diffuse_map"] = {
            key: getattr(ax_props.diffuse_map, key) for key in ax_props.diffuse_map.keys()
        }

        mesh_driver["specular_map"] = {
            key: getattr(ax_props.specular_map, key)
            for key in ax_props.specular_map.keys()
        }

        mesh_driver["normal_map"] = {
            key: getattr(ax_props.normal_map, key) for key in ax_props.normal_map.keys()
        }

        if model_driver:
            model_driver["mesh_list"].append(mesh_driver)
        else:
            import_driver["mesh_list"].append(mesh_driver)

        return mesh_driver

    # ------------------------------------------------------------------------------------------
    mesh_node = socket.links[0].from_node
    # ax_props = mesh_node.ax_props

    get_node_size_loc_color(mesh_node, mesh_node.ax_props)

    mesh_data = load_mesh_properties(mesh_node.ax_props)

    if config.debug_flags["echo_driver_items_on_dump"]:
        echo.items(mesh_data, header="Mesh Data")

    if (mesh_socket := mesh_node.inputs.get("mesh_socket")) and mesh_socket.is_linked:
        walk_mesh_node(
            socket=mesh_socket, model_driver=model_driver, import_driver=import_driver
        )


# ----------------------------------------------------------------------------------------------
def walk_model_node(model_socket, import_driver, parent=None):
    """process a model node. chained nodes are processed recursively."""

    # ------------------------------------------------------------------------------------------
    def load_model_properties(ax_props):
        # the note at the top explains this oddity
        model_data = {
            key: getattr(ax_props, key)
            for key in ax_props.keys()
            if key
            not in [
                "ueviewer_mat",
                "texture_path",
                "diffuse_map",
                "specular_map",
                "normal_map",
            ]
        }

        model_data["ueviewer_mat"] = {
            key: getattr(ax_props.ueviewer_mat, key)
            for key in ax_props.ueviewer_mat.keys()
        }

        model_data["texture_path"] = {
            key: getattr(ax_props.texture_path, key)
            for key in ax_props.texture_path.keys()
        }

        model_data["diffuse_map"] = {
            key: getattr(ax_props.diffuse_map, key) for key in ax_props.diffuse_map.keys()
        }

        model_data["specular_map"] = {
            key: getattr(ax_props.specular_map, key)
            for key in ax_props.specular_map.keys()
        }

        model_data["normal_map"] = {
            key: getattr(ax_props.normal_map, key) for key in ax_props.normal_map.keys()
        }

        import_driver["model_list"].append(model_data)

        return model_data

    # ------------------------------------------------------------------------------------------
    model_node = model_socket.links[0].from_node
    # ax_props = model_node.ax_props

    node_props = get_node_size_loc_color(source_node=model_node)

    model_data = load_model_properties(model_node.ax_props)

    if config.debug_flags["echo_driver_items_on_dump"]:
        echo.items(model_data, header="Model Data")

    # process all mesh nodes and their child nodes on the model node
    model_data["mesh_list"] = []

    if (mesh_socket := model_node.inputs.get("mesh_socket")) and mesh_socket.is_linked:
        walk_mesh_node(mesh_socket, model_data, None)

    # process all animation nodes and their child nodes on the model node
    model_data["animation_list"] = []

    animation_sockets = [
        x for x in model_node.inputs if x.is_linked and x.name == "animation_socket"
    ]

    for animation_socket in animation_sockets:
        walk_animation_node(animation_socket, model_data)

    # process all model nodes and their child nodes on the model node
    if (
        child_model_socket := model_node.inputs.get("model_socket")
    ) and child_model_socket.is_linked:
        walk_model_node(child_model_socket, import_driver, parent=model_node)


# ----------------------------------------------------------------------------------------
def process_mesh_node(mesh_node: Node) -> dict[str, str | int]:
    """process all mesh nodes and their child nodes"""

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

    # TODO: add material props

    # DEBUG DUMP
    if config.debug_flags["echo_driver_items_on_dump"]:
        echo.items(mesh_props, header="Mesh Properties")


    if (mesh_socket := mesh_node.inputs.get("mesh_socket")) and mesh_socket.is_linked:
        process_mesh_node(mesh_node=mesh_socket.links[0].from_node)



# ----------------------------------------------------------------------------------------
def process_model_node(model_node: Node, parent: None) -> dict[str, str | int]:
    """process all model nodes and their child nodes"""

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
    } | node_props

    # TODO: add material props

    # DEBUG DUMP
    if config.debug_flags["echo_driver_items_on_dump"]:
        echo.items(model_props, header="Model Properties")

    model_props["mesh_list"] = []

    if (mesh_socket := model_node.inputs.get("mesh_socket")) and mesh_socket.is_linked:
        model_props["mesh_list"] = process_mesh_node(
            mesh_node=mesh_socket.links[0].from_node, mesh_list=[]
        )

    # TODO: add animation node

    if (
        child_model_socket := model_node.inputs.get("model_socket")
    ) and child_model_socket.is_linked:
        model_props["child_model"] = process_model_node(
            model_node=child_model_socket.links[0].from_node, parent=model_node
        )

    return model_props


# ----------------------------------------------------------------------------------------
def process_mesh_sockets(source_node: Node) -> dict[str, str | int]:
    """process all mesh nodes and their child nodes on the import node"""

    mesh_sockets = [
        x for x in source_node.inputs if x.is_linked and x.name == "mesh_socket"
    ]

    root_mesh_list = []

    for mesh_socket in mesh_sockets:
        root_mesh_list.append(process_mesh_node(mesh_socket.links[0].from_node, mesh_list=[]))

    return root_mesh_list


# ----------------------------------------------------------------------------------------
def process_model_sockets(source_node: Node) -> dict[str, str | int]:
    """process all model sockets on the import node"""

    model_sockets = [
        x for x in source_node.inputs if x.is_linked and x.name == "model_socket"
    ]

    root_model_list = []

    for model_socket in model_sockets:
        root_model_list.append(
            process_model_node(model_node=model_socket.links[0].from_node, parent=None)
        )

    return root_model_list


# ----------------------------------------------------------------------------------------
def process_import_node(import_node: Node) -> dict[str, str | int]:
    node_props = get_node_size_loc_color(source_node=import_node)

    # we need the value from any EnumProperty, not the index,
    # thus getattr instead of .items()
    import_props = {
        key: getattr(import_node.ax_props, key) for key in import_node.ax_props.keys()
    }

    # DEBUG DUMP
    if config.debug_flags["echo_driver_items_on_dump"]:
        echo.items(import_props, header="Import Properties")

    return import_props | node_props


# ----------------------------------------------------------------------------------------
@SectionHeader()
def get_node_tree_as_dict_2(context: Context, source_repr: str) -> None:
    """traverse the node tree, adding the nodes attributes to a dictionary.
    optionally dump the dictionary to a json and / or yaml file."""

    actorx_driver = {}

    # grab the root node first
    import_node = get(bpy, source_repr)
    actorx_driver["actorx_import"] = process_import_node(import_node)

    # then get the rest of the nodes in the tree
    actorx_driver["model_list"] = process_model_sockets(import_node)
    actorx_driver["mesh_list"] = process_mesh_sockets(import_node)

    # dump the dict to json and / or yaml
    if config.user_settings["options"]["dump_nodes_to_json"]:
        json_file_name = timestamp_log_file(config.user_drivers / "nodes.json")
        dump_json_file(json_file_name, actorx_driver)
    if config.user_settings["options"]["dump_nodes_to_yaml"]:
        yaml_file_name = timestamp_log_file(config.user_drivers / "nodes.yaml")
        dump_yaml_file(yaml_file_name, actorx_driver)
