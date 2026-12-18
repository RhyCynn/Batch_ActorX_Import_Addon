# --------------------------------------------------------------------------------------------------
# SPDX-FileCopyrightText: 2026 RhyCynn
#
# SPDX-License-Identifier: MIT
# --------------------------------------------------------------------------------------------------

import bpy
from bpy.types import Context, Node, NodeSocket

from .core.core import Configuration as config
from .core.logging import Echo, SectionHeader
from .engine.common import (
    dump_json_file,
    dump_yaml_file,
    timestamp_log_file,
)

echo = Echo()

"""dump the node tree to a json and / or yaml file.

note: in order to get the actual value of an EnumProperty instead of an index we have to
      use the attributes of the properties instead of the dictionary items.

      example: with the Axis Forward dropdown control we want the actual value e.g. "-x":
          'ax_props.from_axis_forward' will give the desired value as opposed to
          'ax_props["from_axis_forward"]' that gives the index of the selected item"""


# --------------------------------------------------------------------------------------------------
def get_node_attributes(source_node: Node, target_properties: dict) -> None:
    """return the location, size and color attributes of the node as properties"""

    target_properties["node_location_x"] = float(source_node.location.x)
    target_properties["node_location_y"] = float(source_node.location.y)
    target_properties["node_height"] = int(source_node.height)
    target_properties["node_width"] = int(source_node.width)
    target_properties["node_color_r"] = float(source_node.color.r)
    target_properties["node_color_g"] = float(source_node.color.g)
    target_properties["node_color_b"] = float(source_node.color.b)


# --------------------------------------------------------------------------------------------------
@SectionHeader()
def get_node_tree_as_dict_1(context: Context, source_repr: str) -> None:
    """traverse the nodes and add the node data to a dictionary."""

    # ----------------------------------------------------------------------------------------------
    def walk_animation_node(socket: NodeSocket, model_driver: dict) -> None:
        """process an animation node. chained nodes are processed recursively."""

        animation_node = socket.links[0].from_node

        get_node_attributes(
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
                key: getattr(ax_props.diffuse_map, key)
                for key in ax_props.diffuse_map.keys()
            }

            mesh_driver["specular_map"] = {
                key: getattr(ax_props.specular_map, key)
                for key in ax_props.specular_map.keys()
            }

            mesh_driver["normal_map"] = {
                key: getattr(ax_props.normal_map, key)
                for key in ax_props.normal_map.keys()
            }

            if model_driver:
                print()
                print("model_driver")
                model_driver["mesh_list"].append(mesh_driver)
            else:
                import_driver["mesh_list"].append(mesh_driver)

            return mesh_driver

        # ------------------------------------------------------------------------------------------
        mesh_node = socket.links[0].from_node
        # ax_props = mesh_node.ax_props

        get_node_attributes(mesh_node, mesh_node.ax_props)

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
                key: getattr(ax_props.diffuse_map, key)
                for key in ax_props.diffuse_map.keys()
            }

            model_data["specular_map"] = {
                key: getattr(ax_props.specular_map, key)
                for key in ax_props.specular_map.keys()
            }

            model_data["normal_map"] = {
                key: getattr(ax_props.normal_map, key)
                for key in ax_props.normal_map.keys()
            }

            import_driver["model_list"].append(model_data)

            return model_data

        # ------------------------------------------------------------------------------------------
        model_node = model_socket.links[0].from_node
        # ax_props = model_node.ax_props

        get_node_attributes(model_node, model_node.ax_props)

        model_data = load_model_properties(model_node.ax_props)

        if config.debug_flags["echo_driver_items_on_dump"]:
            echo.items(model_data, header="Model Data")

        # process all mesh nodes and their child nodes on the model node
        model_data["mesh_list"] = []

        if (
            mesh_socket := model_node.inputs.get("mesh_socket")
        ) and mesh_socket.is_linked:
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

    # ----------------------------------------------------------------------------------------------
    def walk_tree(actorx_import_node):
        """process all linked model and mesh sockets on the import node."""

        # this is the root dict that will contain all of the properties needed to execute the import
        import_drivers = {}

        # process all models nodes and their child nodes on the import node
        import_drivers["model_list"] = []
        model_sockets = [
            x
            for x in actorx_import_node.inputs
            if x.is_linked and x.name == "model_socket"
        ]

        # for model_socket in model_sockets:
        #     echo.message()
        #     echo.message("model_socket")
        #     for attr in dir(model_socket):
        #         if not attr.startswith('_'):
        #                 echo.value(attr, getattr(model_socket, attr))

        for model_socket in model_sockets:
            walk_model_node(model_socket, import_drivers, parent=None)

        # process all mesh nodes and their child nodes on the import node
        import_drivers["mesh_list"] = []
        mesh_sockets = [
            x
            for x in actorx_import_node.inputs
            if x.is_linked and x.name == "mesh_socket"
        ]

        for mesh_socket in mesh_sockets:
            walk_mesh_node(mesh_socket, None, import_drivers)

        return import_drivers

    # ----------------------------------------------------------------------------------------------
    def load_import_node(actorx_import_node):
        ax_props = actorx_import_node.ax_props

        get_node_attributes(actorx_import_node, ax_props)

        import_data = {k: v for k, v in ax_props.items()}

        if config.debug_flags["echo_driver_items_on_dump"]:
            echo.items(import_data, header="Import Data")

        return import_data

    # ----------------------------------------------------------------------------------------------
    from magicattr import get

    actorx_import_node = get(bpy, source_repr)
    import_data = load_import_node(actorx_import_node)

    import_drivers = walk_tree(actorx_import_node)

    import_driver = {}
    import_driver["actorx_import"] = import_data
    import_driver["model_list"] = import_drivers["model_list"]
    import_driver["mesh_list"] = import_drivers["mesh_list"]

    # dump the dict to json and / or yaml
    if config.user_settings["options"]["dump_nodes_to_json"]:
        json_file_name = timestamp_log_file(config.user_drivers / "nodes.json")
        dump_json_file(json_file_name, import_driver)
    if config.user_settings["options"]["dump_nodes_to_yaml"]:
        yaml_file_name = timestamp_log_file(config.user_drivers / "nodes.yaml")
        dump_yaml_file(yaml_file_name, import_driver)
