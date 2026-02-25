# SPDX-License-Identifier: GPL-3.0-or-later
"""
Procedural Toon / Cel Shader preset.

Creates a material with stepped diffuse shading, optional specular highlight,
and procedural color — no textures required. Works in Eevee and Cycles.
"""

import bpy

MAT_NAME = "ProceduralToon"


def _clear(mat):
    if mat.node_tree:
        for n in list(mat.node_tree.nodes):
            mat.node_tree.nodes.remove(n)


def build():
    mat = bpy.data.materials.get(MAT_NAME) or bpy.data.materials.new(name=MAT_NAME)
    mat.use_nodes = True
    _clear(mat)

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    dx = 280

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (0, 0)

    mix = nodes.new("ShaderNodeMixShader")
    mix.location = (-dx, 0)
    links.new(mix.outputs["Shader"], out.inputs["Surface"])

    diffuse = nodes.new("ShaderNodeBsdfDiffuse")
    diffuse.location = (-dx * 2, 80)

    geo = nodes.new("ShaderNodeNewGeometry")
    geo.location = (-dx * 4, 200)

    light_dir = nodes.new("ShaderNodeCombineXYZ")
    light_dir.location = (-dx * 4, -80)
    light_dir.inputs["X"].default_value = 0.5
    light_dir.inputs["Y"].default_value = 0.5
    light_dir.inputs["Z"].default_value = 1.0

    dot = nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.location = (-dx * 3, 80)
    links.new(geo.outputs["Normal"], dot.inputs[0])
    links.new(light_dir.outputs["Vector"], dot.inputs[1])

    mr = nodes.new("ShaderNodeMapRange")
    mr.location = (-dx * 2.5, 80)
    mr.inputs["From Min"].default_value = -1.0
    mr.inputs["From Max"].default_value = 1.0
    links.new(dot.outputs["Value"], mr.inputs["Value"])

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.location = (-dx * 2, 80)
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.15, 0.18, 0.25, 1.0)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (0.85, 0.88, 0.95, 1.0)
    mid = ramp.color_ramp.elements.new(0.45)
    mid.color = (0.45, 0.5, 0.6, 1.0)
    links.new(mr.outputs["Result"], ramp.inputs["Fac"])

    tint = nodes.new("ShaderNodeRGB")
    tint.location = (-dx * 2, 280)
    tint.outputs[0].default_value = (0.4, 0.5, 0.7, 1.0)

    mult = nodes.new("ShaderNodeMixRGB")
    mult.blend_type = "MULTIPLY"
    mult.location = (-dx * 2, 160)
    links.new(ramp.outputs["Color"], mult.inputs["Color1"])
    links.new(tint.outputs["Color"], mult.inputs["Color2"])

    links.new(mult.outputs["Color"], diffuse.inputs["Color"])
    links.new(geo.outputs["Normal"], diffuse.inputs["Normal"])
    links.new(diffuse.outputs["BSDF"], mix.inputs[1])

    glossy = nodes.new("ShaderNodeBsdfGlossy")
    glossy.location = (-dx * 2, -200)
    glossy.inputs["Roughness"].default_value = 0.15

    spec_ramp = nodes.new("ShaderNodeValToRGB")
    spec_ramp.location = (-dx * 3, -200)
    spec_ramp.color_ramp.elements[0].position = 0.65
    spec_ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    spec_ramp.color_ramp.elements[1].position = 1.0
    spec_ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    links.new(mr.outputs["Result"], spec_ramp.inputs["Fac"])
    links.new(spec_ramp.outputs["Color"], mix.inputs["Fac"])
    links.new(glossy.outputs["BSDF"], mix.inputs[2])

    return mat


class SHADER_TOON_OT_create(bpy.types.Operator):
    bl_idname = "shader_toon.create"
    bl_label = "Create Toon Shader"
    bl_description = "Build a procedural toon/cel shader and assign to selected mesh(es)"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        mat = build()
        n = 0
        for obj in context.selected_objects:
            if obj.type == "MESH":
                if obj.data.materials:
                    obj.data.materials[0] = mat
                else:
                    obj.data.materials.append(mat)
                n += 1
        self.report({"WARNING"} if n == 0 else {"INFO"},
                    "No mesh selected" if n == 0 else f"Assigned to {n} object(s)")
        return {"FINISHED"}
