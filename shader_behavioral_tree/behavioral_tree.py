# SPDX-License-Identifier: GPL-3.0-or-later
"""
Shader Behavioral Tree — conditional shader blending based on geometry.

Uses Facing angle and Height (Y position) to blend between three shader
behaviors: Toon, Metallic, and Emissive. Fully node-based (Eevee + Cycles).
"""

import bpy

MAT_NAME = "ShaderBehavioralTree"
DX = 320
DY = -300


def _clear(mat):
    if mat.node_tree:
        for n in list(mat.node_tree.nodes):
            mat.node_tree.nodes.remove(n)


def _frame(nodes, label, x, y, w=2, h=3):
    f = nodes.new("NodeFrame")
    f.location = (x, y)
    f.label = label
    f.use_custom_color = True
    f.color = (0.2, 0.25, 0.35)
    f.width = w * DX
    f.height = h * abs(DY)
    return f


def build():
    mat = bpy.data.materials.get(MAT_NAME) or bpy.data.materials.new(name=MAT_NAME)
    mat.use_nodes = True
    _clear(mat)

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (0, 0)

    geo = nodes.new("ShaderNodeNewGeometry")
    geo.location = (-DX * 4, 80)
    geo.label = "Geometry (shared)"

    # --- Conditions ---
    fc = _frame(nodes, "Conditions", -DX * 4.2, 420, w=2.2, h=2.2)

    lw = nodes.new("ShaderNodeLayerWeight")
    lw.location = (-DX * 4, 400)
    lw.inputs["Blend"].default_value = 0.5
    lw.label = "Condition: Facing"
    lw.parent = fc

    sep = nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-DX * 4, -40)
    sep.parent = fc
    links.new(geo.outputs["Position"], sep.inputs["Vector"])

    mh = nodes.new("ShaderNodeMapRange")
    mh.location = (-DX * 3.5, 0)
    mh.inputs["From Min"].default_value = -2.0
    mh.inputs["From Max"].default_value = 2.0
    mh.inputs["To Min"].default_value = 0.0
    mh.inputs["To Max"].default_value = 1.0
    mh.label = "Condition: Height (Y)"
    mh.parent = fc
    links.new(sep.outputs["Y"], mh.inputs["Value"])

    rf = nodes.new("ShaderNodeValToRGB")
    rf.location = (-DX * 3, 400)
    rf.color_ramp.elements[0].position = 0.4
    rf.color_ramp.elements[0].color = (0, 0, 0, 1)
    rf.color_ramp.elements[1].position = 0.6
    rf.color_ramp.elements[1].color = (1, 1, 1, 1)
    rf.label = "Facing Threshold"
    rf.parent = fc
    links.new(lw.outputs["Facing"], rf.inputs["Fac"])

    rh = nodes.new("ShaderNodeValToRGB")
    rh.location = (-DX * 3, 0)
    rh.color_ramp.elements[0].position = 0.3
    rh.color_ramp.elements[0].color = (0, 0, 0, 1)
    rh.color_ramp.elements[1].position = 0.7
    rh.color_ramp.elements[1].color = (1, 1, 1, 1)
    rh.label = "Height Threshold"
    rh.parent = fc
    links.new(mh.outputs["Result"], rh.inputs["Fac"])

    # --- Toon behavior ---
    ft = _frame(nodes, "Behavior: Toon", -DX * 4.2, 380, w=2.2, h=1.8)

    dot = nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.location = (-DX * 3.5, 200)
    dot.parent = ft

    ld = nodes.new("ShaderNodeCombineXYZ")
    ld.location = (-DX * 4, 360)
    ld.inputs["Z"].default_value = 1.0
    ld.parent = ft
    links.new(geo.outputs["Normal"], dot.inputs[0])
    links.new(ld.outputs["Vector"], dot.inputs[1])

    mt = nodes.new("ShaderNodeMapRange")
    mt.location = (-DX * 3, 200)
    mt.inputs["From Min"].default_value = -1.0
    mt.inputs["From Max"].default_value = 1.0
    mt.parent = ft
    links.new(dot.outputs["Value"], mt.inputs["Value"])

    rt = nodes.new("ShaderNodeValToRGB")
    rt.location = (-DX * 2.5, 200)
    rt.color_ramp.elements[0].position = 0.0
    rt.color_ramp.elements[0].color = (0.2, 0.22, 0.3, 1)
    rt.color_ramp.elements[1].position = 1.0
    rt.color_ramp.elements[1].color = (0.8, 0.85, 0.95, 1)
    rt.parent = ft
    links.new(mt.outputs["Result"], rt.inputs["Fac"])

    bt = nodes.new("ShaderNodeBsdfDiffuse")
    bt.location = (-DX * 2, 200)
    bt.label = "Toon BSDF"
    bt.parent = ft
    links.new(rt.outputs["Color"], bt.inputs["Color"])
    links.new(geo.outputs["Normal"], bt.inputs["Normal"])

    # --- Metallic behavior ---
    fm = _frame(nodes, "Behavior: Metallic", -DX * 4.2, -20, w=2.2, h=1.4)

    bm = nodes.new("ShaderNodeBsdfGlossy")
    bm.location = (-DX * 2, -100)
    bm.inputs["Roughness"].default_value = 0.2
    bm.label = "Metallic BSDF"
    bm.parent = fm

    mc = nodes.new("ShaderNodeRGB")
    mc.location = (-DX * 3, -100)
    mc.outputs[0].default_value = (0.72, 0.65, 0.55, 1)
    mc.parent = fm
    links.new(mc.outputs["Color"], bm.inputs["Color"])
    links.new(geo.outputs["Normal"], bm.inputs["Normal"])

    # --- Emissive behavior ---
    fe = _frame(nodes, "Behavior: Emissive", -DX * 4.2, -340, w=2.2, h=1.2)

    em = nodes.new("ShaderNodeEmission")
    em.location = (-DX * 2, -320)
    em.inputs["Strength"].default_value = 2.0
    em.label = "Emissive"
    em.parent = fe

    ec = nodes.new("ShaderNodeRGB")
    ec.location = (-DX * 3, -320)
    ec.outputs[0].default_value = (0.4, 0.6, 1.0, 1)
    ec.parent = fe
    links.new(ec.outputs["Color"], em.inputs["Color"])

    # --- Mix tree ---
    fmx = _frame(nodes, "Mix Tree", -DX * 1.8, -120, w=1.6, h=1.6)

    mxh = nodes.new("ShaderNodeMixShader")
    mxh.location = (-DX * 1.5, -200)
    mxh.label = "Select: Height"
    mxh.parent = fmx
    links.new(rh.outputs["Color"], mxh.inputs["Fac"])
    links.new(bm.outputs["BSDF"], mxh.inputs[1])
    links.new(em.outputs["Emission"], mxh.inputs[2])

    mxf = nodes.new("ShaderNodeMixShader")
    mxf.location = (-DX * 0.5, 0)
    mxf.label = "Select: Facing"
    mxf.parent = fmx
    links.new(rf.outputs["Color"], mxf.inputs["Fac"])
    links.new(bt.outputs["BSDF"], mxf.inputs[1])
    links.new(mxh.outputs["Shader"], mxf.inputs[2])

    links.new(mxf.outputs["Shader"], out.inputs["Surface"])
    return mat


class SHADER_BT_OT_create(bpy.types.Operator):
    bl_idname = "shader_bt.create"
    bl_label = "Create Behavioral Tree"
    bl_description = "Build a conditional shader tree (Facing / Height) and assign to selected mesh(es)"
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


class SHADER_BT_PT_panel(bpy.types.Panel):
    bl_label = "Shader Behavioral Tree"
    bl_idname = "SHADER_BT_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Shader BT"

    def draw(self, context):
        layout = self.layout

        layout.label(text="Presets", icon="PRESET")
        layout.operator("shader_toon.create", icon="SHADING_RENDERED")
        layout.separator()

        layout.label(text="Behavioral Tree", icon="NODETREE")
        layout.operator("shader_bt.create", icon="NODE_COMPOSITING")
        layout.separator()

        box = layout.box()
        box.label(text="Behavioral Tree blends:", icon="INFO")
        box.label(text="  Facing → Toon shading")
        box.label(text="  Height low → Metallic")
        box.label(text="  Height high → Emissive")
