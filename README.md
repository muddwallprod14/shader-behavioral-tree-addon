# Shader Behavioral Tree — Blender Add-on

One-click procedural shader presets for Blender. No textures needed.

## What's Included

### Procedural Toon / Cel Shader
Stepped diffuse shading with specular highlight — classic toon look, fully procedural. Adjust the color ramp bands for 2-tone, 3-tone, or smooth gradients.

### Shader Behavioral Tree
A conditional shader system that automatically blends between **three behaviors** based on your object's geometry:

| Condition | Shader |
|-----------|--------|
| Facing camera | Toon / Cel shading |
| Low on object (Y) | Metallic / Glossy |
| High on object (Y) | Emissive glow |

All thresholds are adjustable via Color Ramp nodes in the Shader Editor.

## Install

1. Download the `.zip` file (do **not** unzip it)
2. In Blender: **Edit → Preferences → Add-ons → Install...**
3. Select the `.zip` file
4. Enable **"Shader Behavioral Tree"** in the add-on list

## Usage

1. Select one or more mesh objects
2. Open the sidebar in the 3D Viewport (press **N**)
3. Click the **Shader BT** tab
4. Click **Create Toon Shader** or **Create Behavioral Tree**
5. Open the **Shading** workspace to tweak colors, thresholds, and ramps

## Compatibility

- Blender 3.6+ (tested through 4.x)
- Works in both **Eevee** and **Cycles**
- GPU-friendly (no OSL / CPU-only nodes)

## License

GPL-3.0-or-later

## Author

**Mark Gross** — Technical Artist
[cmptr.co](https://cmptr.co)
