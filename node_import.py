# --------------------------------------------------------------------------------------------------
# SPDX-FileCopyrightText: 2026 RhyCynn
#
# SPDX-License-Identifier: MIT
# --------------------------------------------------------------------------------------------------

"""root import node and controls drawing."""

from uuid import uuid4

import bpy
from bpy.props import PointerProperty, StringProperty
from bpy.types import Context, Node, NodeLink, UILayout, NodeSocket

from .core.core import Configuration as config
from .core.core import hex_to_rgba, set_defaults
from .operators import (
    ACTORXNODE_OT_AddMeshInputSocket,
    ACTORXNODE_OT_AddModelInputSocket,
    ACTORXNODE_OT_RunImport,
    ACTORXNODE_OT_DumpImport,
)
from .properties import AxImport


# --------------------------------------------------------------------------------------------------
class ActorXTestSocketIn(NodeSocket):
    """output socket to connect an animation node to a model node or another animation node."""

    bl_idname = "ActorXImportSocketIn"
    bl_label = "ActorX Import Socket In"

    identifier = "animation_socket"
    link_limit = 1

    node_path: StringProperty(default="", options={"HIDDEN"})

    # ----------------------------------------------------------------------------------------------
    def draw(self, context: Context, layout: UILayout, node: Node, text: str):
        draw_test_props(
            context=context,
            layout=layout,
            import_node=node,
            source_node=repr(self).split(".", maxsplit=1)[1].rsplit(".", maxsplit=1)[0],
        )

    def draw_color(self, context: Context, node: Node) -> dict:
        return hex_to_rgba(config.user_settings["socket_colors"]["animation_socket"])


# --------------------------------------------------------------------------------------------------
class ActorXImportNode(Node):
    """root node containing a model socket in and a mesh socket in. addition sockets of each
    type can be added by clicking the appropriate button."""

    bl_idname = "ActorXImportNode"
    bl_label = "ActorX Import"

    # used to tell an operator which node to update
    source_repr: StringProperty(default="", options={"HIDDEN"})

    ax_import_props: PointerProperty(type=AxImport)

    # ----------------------------------------------------------------------------------------------
    def init(self, context: Context):
        self.source_repr = repr(self).split(".", maxsplit=1)[1]

        set_defaults(self.ax_import_props, "AxImport")

        self.ax_import_props["node_uuid"] = str(uuid4())
        # self["node_uuid"] = self.ax_import_props["node_uuid"]
        self.ax_import_props["parent_node_uuid"] = ""
        # self["parent_node_uuid"] = self.ax_import_props["parent_node_uuid"]

        model_socket_in = self.inputs.new(type="ActorXModelSocketIn", name="model_socket")
        model_socket_in.display_shape = "CIRCLE"

        mesh_socket_in = self.inputs.new(type="ActorXMeshSocketIn", name="mesh_socket")
        mesh_socket_in.display_shape = "CIRCLE"

        # test_socket = self.inputs.new(type="ActorXImportSocketIn", name="test_socket")
        # test_socket.display_shape = "CIRCLE"

        self.width = config.user_settings["import_node"]["default_width"]
        self.color = hex_to_rgba(config.user_settings["import_node"]["node_color"])

    # ----------------------------------------------------------------------------------------------
    def draw_buttons(self, context: Context, layout: UILayout):
        layout.use_property_split = False
        layout.use_property_decorate = False
        col = layout.column(align=False)

        node_ax_import = context.scene.node_ax_import

        row = layout.row(align=True)
        row.prop(node_ax_import, "blender_collection", text="Collection")
        row = layout.row(align=True)
        row.prop(node_ax_import, "import_status", text="Status")
        col = layout.column(align=False)
        add_model_socket = col.operator(
            ACTORXNODE_OT_AddModelInputSocket.bl_idname, text="Model", icon="ADD"
        )
        add_model_socket.source_repr = self.source_repr
        add_mesh_socket = col.operator(
            ACTORXNODE_OT_AddMeshInputSocket.bl_idname, text="Mesh", icon="ADD"
        )
        add_mesh_socket.source_repr = self.source_repr

        col = layout.column(align=False)
        action = col.operator(ACTORXNODE_OT_RunImport.bl_idname, text="Run Import")
        action.source_repr = self.source_repr

        col = layout.column(align=False)
        action = col.operator(ACTORXNODE_OT_DumpImport.bl_idname, text="Dump Import")
        action.source_repr = self.source_repr

        if config.debug_flags["node_uuids"]["node_import"]:
            col.use_property_split = False
            col.prop(self.ax_import_props, "node_uuid")
            # col.prop(node_ax_import, "parent_node_uuid")

    # ----------------------------------------------------------------------------------------------
    def copy(self, node):
        self.ax_import_props["node_uuid"] = str(uuid4())
        # self["node_uuid"] = self.ax_import_props["node_uuid"]
        self.ax_animation_props["parent_node_uuid"] = ""
        # self["parent_node_uuid"] = self.ax_animation_props["parent_node_uuid"]

    # ----------------------------------------------------------------------------------------------
    def insert_link(self, link: NodeLink):
        """update the node graph to remove an invalid link."""

        node_tree = self.id_data
        node_tree.inserted_links.append(link)


def draw_test_props(context: Context, layout: UILayout, import_node: AxImport, source_node: str):
    # layout.use_property_split = config.user_settings["animation_node"]["use_property_split"]
    layout.use_property_decorate = False
    col = layout.column(align=True)
    col.use_property_split = False
    col.prop(import_node.ax_import_props, "node_uuid")
    # col.prop(import_node.ax_import_props, "parent_node_uuid")


# --------------------------------------------------------------------------------------------------
classes = [ActorXImportNode, ActorXTestSocketIn]


# --------------------------------------------------------------------------------------------------
def register():
    for cls in classes:
        bpy.utils.register_class(cls)


# --------------------------------------------------------------------------------------------------
def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
