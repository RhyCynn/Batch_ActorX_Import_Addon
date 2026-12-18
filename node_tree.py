# --------------------------------------------------------------------------------------------------
# SPDX-FileCopyrightText: 2026 RhyCynn
#
# SPDX-License-Identifier: MIT
# --------------------------------------------------------------------------------------------------

"custom node tree."

import bpy
from bpy.types import NodeTree
from nodeitems_utils import (
    NodeCategory,
    NodeItem,
    register_node_categories,
    unregister_node_categories,
)

from .core.logging import Echo
from .operators import ACTORXNODE_OT_LoadNodes

echo = Echo()


# --------------------------------------------------------------------------------------------------
class ACTORXTREE_PT_Panel(bpy.types.Panel):
    bl_label = "ActorX"
    bl_idname = "ACTORXTREE_PT_Panel"
    bl_space_type = "NODE_EDITOR"
    bl_region_type = "UI"
    bl_category = "ActorX Import"

    @classmethod
    def poll(cls, context):
        if context.space_data is None:
            return False
        return context.space_data.tree_type == "ActorXImportNodeTree"

    def draw(self, context):
        layout = self.layout
        col = layout.column(align=True)
        col.label(text="ActorX Import")
        col.operator(ACTORXNODE_OT_LoadNodes.bl_idname)


# --------------------------------------------------------------------------------------------------
class ActorXImportNodeTree(NodeTree):
    bl_idname = "ActorXImportNodeTree"
    bl_label = "ActorX Import Node Tree"
    bl_icon = "NODETREE"

    inserted_links = []

    # ----------------------------------------------------------------------------------------------
    def update(self):
        """called when node graph changes."""
        if len(self.inserted_links) > 0:
            link = self.inserted_links[0]

            from_node = link.from_node
            to_node = link.to_node

            # echo.message()
            # echo.value("from_node.name", from_node.name)
            # echo.value("    from_node.node_uuid", from_node["node_uuid"])
            # echo.value("to_node.name", to_node.name)
            # echo.value("    to_node.node_uuid", to_node["node_uuid"])

            from_socket = link.from_socket.identifier.rsplit("_")
            to_socket = link.to_socket.identifier.rsplit("_")
            from_socket = f"{from_socket[0]}_{from_socket[1]}"
            to_socket = f"{to_socket[0]}_{to_socket[1]}"

            if from_socket != to_socket:
                self.links.remove(link)

            else:
                # from_node["parent_node_uuid"] = to_node["node_uuid"]

                match from_node.bl_idname:
                    case "ActorXModelNode":
                        from_node.ax_props.parent_node_uuid = to_node.ax_props.node_uuid
                        # from_node.ax_props.parent_node_uuid = to_node["node_uuid"]
                    case "ActorXMeshNode":
                        from_node.ax_props.parent_node_uuid = to_node.ax_props.node_uuid
                        # from_node.ax_props.parent_node_uuid = to_node["node_uuid"]
                    case "ActorXAnimationNode":
                        from_node.ax_props.parent_node_uuid = to_node.ax_props.node_uuid
                        # from_node.ax_props.parent_node_uuid = to_node["node_uuid"]

        self.inserted_links.clear()


# --------------------------------------------------------------------------------------------------
class ActorXNodes(NodeCategory):
    @classmethod
    def poll(cls, context):
        return context.space_data.tree_type == "ActorXImportNodeTree"


# --------------------------------------------------------------------------------------------------
# custom nodes can be set up here to add entries that override properties on the base node

# "ActorX Model: Link Head" and "ActorX Model: Link Hair" are examples of custom nodes that can be
# added from the add node menu like any other node. They set the parent link dropdown to the
# appropriate selection and turn off conjugate root.
node_categories = [
    ActorXNodes(
        "ACTORX_IMPORT",
        "Import",
        items=[
            NodeItem("ActorXImportNode"),
            NodeItem("ActorXModelNode"),
            NodeItem(
                "ActorXModelNode",
                label="ActorX Model: Link Head",
                settings={
                    "ax_props.parent_link": repr("head_to_body"),
                    "ax_props.conjugate_root": repr(False),
                },
            ),
            NodeItem(
                "ActorXModelNode",
                label="ActorX Model: Link Hair",
                settings={
                    "ax_props.parent_link": repr("hair_to_head"),
                    "ax_props.conjugate_root": repr(False),
                },
            ),
            NodeItem("ActorXMeshNode"),
            NodeItem("ActorXAnimationNode"),
        ],
    ),
]


# --------------------------------------------------------------------------------------------------
classes = [ActorXImportNodeTree, ACTORXTREE_PT_Panel]


# --------------------------------------------------------------------------------------------------
def register():
    """register the classes and add the scene properties."""

    for cls in classes:
        bpy.utils.register_class(cls)

    register_node_categories("ACTORX_NODES", node_categories)


# --------------------------------------------------------------------------------------------------
def unregister():
    """unregister the classes and remove the scene properties."""

    unregister_node_categories("ACTORX_NODES")

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
