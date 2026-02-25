# SPDX-License-Identifier: GPL-3.0-or-later

bl_info = {
    "name": "Shader Behavioral Tree",
    "author": "Mark Gross",
    "version": (2, 0, 0),
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar (N) > Shader BT",
    "description": "One-click procedural shader presets: Toon, Metallic, Emissive, and a conditional Behavioral Tree that blends them based on geometry.",
    "category": "Material",
    "doc_url": "https://cmptr.co",
    "tracker_url": "https://cmptr.co",
}

import bpy
from . import behavioral_tree
from . import toon_shader


classes = (
    behavioral_tree.SHADER_BT_OT_create,
    toon_shader.SHADER_TOON_OT_create,
    behavioral_tree.SHADER_BT_PT_panel,
)


def register():
    for c in classes:
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
