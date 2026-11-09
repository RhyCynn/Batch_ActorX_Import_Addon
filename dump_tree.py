# --------------------------------------------------------------------------------------------------
# SPDX-FileCopyrightText: 2026 RhyCynn
#
# SPDX-License-Identifier: MIT
# --------------------------------------------------------------------------------------------------

import bpy
from bpy.types import Context

from .core.core import Configuration as config
from .core.core import MissingImportFileName
from .core.logging import Echo, SectionHeader
from .engine.common import (
    dump_json_file,
    dump_yaml_file,
    timestamp_log_file,
)

# from .engine.processor import walk_import_dict
# from .engine.animation_builder import build_animation
# from .engine.blender import link_armatures
# from .engine.material_builder import build_materials
# from .engine.mesh_builder import build_mesh
# from .engine.model_builder import build_model

echo = Echo()

"""convert the node properties to an import driver dict."""


# --------------------------------------------------------------------------------------------------
def load_node_data(source_node, target_properties):
    """add the node data to the model properties in the import driver"""

    target_properties["node_location_x"] = float(source_node.location.x)
    target_properties["node_location_y"] = float(source_node.location.y)
    target_properties["node_height"] = int(source_node.height)
    target_properties["node_width"] = int(source_node.width)
    target_properties["node_color_r"] = float(source_node.color.r)
    target_properties["node_color_g"] = float(source_node.color.g)
    target_properties["node_color_b"] = float(source_node.color.b)
    # target_properties["node_color"] = (
    #     f"{float(source_node.color.r)}, {float(source_node.color.g)}, {float(source_node.color.b)}"
    # )
    # target_properties["node_uuid"] = source_node["node_uuid"]
    # target_properties["parent_node_uuid"] = source_node["parent_node_uuid"]


# --------------------------------------------------------------------------------------------------
@SectionHeader()
def dump_import_nodes(context: Context, source_repr: str):
    """traverse the nodes and import the files."""

    # ----------------------------------------------------------------------------------------------
    def walk_animation_node(animation_socket, model_data):
        """process an animation node. chained nodes are processed recursively."""

        animation_node = animation_socket.links[0].from_node
        ax_animation_props = animation_node.ax_animation_props

        load_node_data(animation_node, animation_node.ax_animation_props)

        if not ax_animation_props["file_path"]:
            echo.message("No filename was set for the animation node", leading_line=True)
            echo.message("Aborting Import", leading_line=True)
            raise MissingImportFileName

        animation_data = {
            key: getattr(ax_animation_props, key)
            for key in ax_animation_props.keys()
            if key
            not in [
                "bl_rna",
                "rna_type",
                "name",
            ]
        }
        model_data["animation_list"].append(animation_data)

        echo.items(animation_data, header="Animation Data")

        if (
            animation_socket := animation_node.inputs.get("animation_socket")
        ) and animation_socket.is_linked:
            walk_animation_node(animation_socket, model_data)

    # ----------------------------------------------------------------------------------------------
    def walk_mesh_node(mesh_socket, model_data, import_drivers):
        """process a mesh node. chained nodes are processed recursively."""

        # ------------------------------------------------------------------------------------------
        def get_mesh_properties(ax_mesh_props):
            # if no filename was set then brute force exit the script
            if not ax_mesh_props["file_path"]:
                echo.message("No filename was set for the mesh node", leading_line=True)
                echo.message("Aborting Import", leading_line=True)
                raise MissingImportFileName

            mesh_data = {
                key: getattr(ax_mesh_props, key)
                for key in ax_mesh_props.keys()
                if key
                not in [
                    "bl_rna",
                    "rna_type",
                    "name",
                    "ueviewer_mat",
                    "diffuse_map",
                    "specular_map",
                    "normal_map",
                ]
            }

            mesh_data["ueviewer_mat"] = {k: v for k, v in ax_mesh_props["ueviewer_mat"].items()}
            mesh_data["texture_path"] = {k: v for k, v in ax_mesh_props["texture_path"].items()}
            mesh_data["diffuse_map"] = {k: v for k, v in ax_mesh_props["diffuse_map"].items()}
            mesh_data["specular_map"] = {k: v for k, v in ax_mesh_props["specular_map"].items()}
            mesh_data["normal_map"] = {k: v for k, v in ax_mesh_props["normal_map"].items()}

            if model_data:
                model_data["mesh_list"].append(mesh_data)
            else:
                import_drivers["mesh_list"].append(mesh_data)

            return mesh_data

        # ------------------------------------------------------------------------------------------
        mesh_node = mesh_socket.links[0].from_node
        # ax_mesh_props = mesh_node.ax_mesh_props

        load_node_data(mesh_node, mesh_node.ax_mesh_props)

        mesh_data = get_mesh_properties(mesh_node.ax_mesh_props)

        echo.items(mesh_data, header="Mesh Data")

        if (mesh_socket := mesh_node.inputs.get("mesh_socket")) and mesh_socket.is_linked:
            walk_mesh_node(mesh_socket, model_data, import_drivers)

    # ----------------------------------------------------------------------------------------------
    def walk_model_node(model_socket, import_drivers, parent=None):
        """process a model node. chained nodes are processed recursively."""

        # ------------------------------------------------------------------------------------------
        def get_model_properties(ax_model_props):
            # if no filename was set then brute force exit the script
            if not ax_model_props["file_path"]:
                echo.message("No filename was set for the model node", leading_line=True)
                echo.message("Aborting Import", leading_line=True)
                raise MissingImportFileName

            model_data = {
                key: getattr(ax_model_props, key)
                for key in ax_model_props.keys()
                if key
                not in [
                    "bl_rna",
                    "rna_type",
                    "name",
                    "ueviewer_mat",
                    "diffuse_map",
                    "specular_map",
                    "normal_map",
                ]
            }

            if parent:
                model_data["parent_name"] = parent.ax_model_props.display_name
                model_data["parent_model"] = parent.ax_model_props.display_name

            else:
                model_data["parent_name"] = ""
                model_data["parent_model"] = ""

            model_data["ueviewer_mat"] = {k: v for k, v in ax_model_props["ueviewer_mat"].items()}
            model_data["texture_path"] = {k: v for k, v in ax_model_props["texture_path"].items()}
            model_data["diffuse_map"] = {k: v for k, v in ax_model_props["diffuse_map"].items()}
            model_data["specular_map"] = {k: v for k, v in ax_model_props["specular_map"].items()}
            model_data["normal_map"] = {k: v for k, v in ax_model_props["normal_map"].items()}

            import_drivers["model_list"].append(model_data)

            return model_data

        # ------------------------------------------------------------------------------------------
        model_node = model_socket.links[0].from_node
        # ax_model_props = model_node.ax_model_props

        load_node_data(model_node, model_node.ax_model_props)

        model_data = get_model_properties(model_node.ax_model_props)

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
            walk_model_node(child_model_socket, import_drivers, parent=model_node)

    # ----------------------------------------------------------------------------------------------
    def walk_tree(actorx_import_node):
        """process all linked model and mesh sockets on the import node."""

        # this is the root dict that will contain all of the properties needed to execute the import
        import_drivers = {}

        # process all models nodes and their child nodes on the import node
        import_drivers["model_list"] = []
        model_sockets = [
            x for x in actorx_import_node.inputs if x.is_linked and x.name == "model_socket"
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
            x for x in actorx_import_node.inputs if x.is_linked and x.name == "mesh_socket"
        ]

        for mesh_socket in mesh_sockets:
            walk_mesh_node(mesh_socket, None, import_drivers)

        return import_drivers

    # ----------------------------------------------------------------------------------------------
    from magicattr import get

    actorx_import_node = get(bpy, source_repr)

    import_drivers = walk_tree(actorx_import_node)

    import_driver = {}
    import_driver["model_list"] = import_drivers["model_list"]
    import_driver["mesh_list"] = import_drivers["mesh_list"]

    if config.user_settings["options"]["dump_configuration"]:
        json_file_name = timestamp_log_file(config.user_drivers / "nodes.json")
        yaml_file_name = timestamp_log_file(config.user_drivers / "nodes.yaml")
        dump_json_file(json_file_name, import_driver)
        dump_yaml_file(yaml_file_name, import_driver)
