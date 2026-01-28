# VascuLearn Junction Refiner

A Blender addon for refining mesh junctions using voxel remeshing and shrinkwrap techniques.

## Requirements

- Blender 3.0.0 or newer

## Installation

### Method 1: Download and Install (Recommended)

1. Download this repository as a ZIP file (Code → Download ZIP)
2. Open Blender
3. Go to **Edit → Preferences → Add-ons**
4. Click **Install...**
5. Select the downloaded `junction_refiner.py` file (extract from ZIP first)
6. Enable the addon by checking the box next to "Mesh: VascuLearn Junction Refiner"

### Method 2: Manual Installation

1. Clone or download this repository
2. Copy `junction_refiner.py` to your Blender addons folder:
   - **Windows:** `%APPDATA%\Blender Foundation\Blender\<version>\scripts\addons\`
   - **macOS:** `~/Library/Application Support/Blender/<version>/scripts/addons/`
   - **Linux:** `~/.config/blender/<version>/scripts/addons/`
3. Open Blender, go to **Edit → Preferences → Add-ons**
4. Search for "VascuLearn" and enable it

## Usage

1. Select a mesh object (e.g., an imported STL)
2. Open the sidebar in the 3D Viewport (press `N`)
3. Find the **VascuLearn** tab
4. Adjust settings:
   - **Voxel Size:** Controls remesh resolution (smaller = more detail)
   - **Smooth Repeats:** Number of smoothing iterations
   - **Vertex Group:** (Optional) Limit effect to specific vertices
5. Click **Refine Junctions (New Copy)**

The addon creates a refined copy of your mesh while preserving the original.

## Output

- Creates a `_Refined` copy of your mesh with smoothed junctions
- Original mesh remains unchanged
- Reports volume change percentage in the info bar
