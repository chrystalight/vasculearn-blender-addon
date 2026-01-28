import bpy
import bmesh

bl_info = {
    "name": "VascuLearn Junction Refiner",
    "author": "VascuLearn Team",
    "version": (1, 0, 0),
    "blender": (3, 0, 0),
    "category": "Mesh",
    "description": "Refine mesh junctions using voxel remeshing and shrinkwrap",
}

# --- LOGIC FUNCTIONS ---

def get_volume(obj):
    """Calculates volume of the evaluated mesh (including modifiers)."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    obj_eval = obj.evaluated_get(depsgraph)
    mesh = obj_eval.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    volume = bm.calc_volume()
    bm.free()
    obj_eval.to_mesh_clear()
    return volume

# --- OPERATOR ---

class MESH_OT_vasculearn_refine(bpy.types.Operator):
    bl_idname = "mesh.vasculearn_refine"
    bl_label = "Refine Junctions (New Copy)"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        scene = context.scene
        props = scene.vasculearn_props
        
        orig_obj = context.active_object
        if not orig_obj or orig_obj.type != 'MESH':
            self.report({'ERROR'}, "Please select the original STL mesh.")
            return {'CANCELLED'}

        # 1. Measure Baseline
        initial_volume = get_volume(orig_obj)
        
        # 2. Setup Collections for organization
        if "VascuLearn_References" not in bpy.data.collections:
            ref_col = bpy.data.collections.new("VascuLearn_References")
            context.scene.collection.children.link(ref_col)
        else:
            ref_col = bpy.data.collections["VascuLearn_References"]

        # 3. Create the temporary Smooth Guide
        guide_obj = orig_obj.copy()
        guide_obj.data = orig_obj.data.copy()
        guide_obj.name = f"Guide_{orig_obj.name}"
        ref_col.objects.link(guide_obj)
        guide_obj.hide_viewport = True # Keeps the 3D view clean
        
        # Apply Remesh & Smooth to the Guide
        remesh = guide_obj.modifiers.new(name="VL_Remesh", type='REMESH')
        remesh.mode = 'VOXEL'
        remesh.voxel_size = props.voxel_size
        
        lap_smooth = guide_obj.modifiers.new(name="VL_Laplace", type='LAPLACIANSMOOTH')
        lap_smooth.iterations = props.smooth_repeats
        
        # 4. Create the working copy
        refined_obj = orig_obj.copy()
        refined_obj.data = orig_obj.data.copy()
        refined_obj.name = f"{orig_obj.name}_Refined"
        context.collection.objects.link(refined_obj)
        
        # 5. Shrinkwrap the REFINED copy to the Guide
        sw = refined_obj.modifiers.new(name="VL_Shrinkwrap", type='SHRINKWRAP')
        sw.target = guide_obj
        sw.wrap_method = 'TARGET_PROJECT'
        
        # Optional: Apply Vertex Group if provided
        if props.vgroup_name in refined_obj.vertex_groups:
            sw.vertex_group = props.vgroup_name
        
        # Force update to ensure modifiers are calculated before volume check
        context.view_layer.update()
        
        # 6. Calculate Final Metrics
        final_volume = get_volume(refined_obj)
        vol_change = ((final_volume - initial_volume) / initial_volume) * 100
        
        # Select the new object for the user
        context.view_layer.objects.active = refined_obj
        orig_obj.select_set(False)
        refined_obj.select_set(True)

        self.report({'INFO'}, f"Success! Vol Change: {vol_change:.4f}%")
        return {'FINISHED'}

# --- UI & PROPERTIES ---

class VascuLearnProperties(bpy.types.PropertyGroup):
    voxel_size: bpy.props.FloatProperty(name="Voxel Size", default=0.1, min=0.01)
    smooth_repeats: bpy.props.IntProperty(name="Smooth Repeats", default=60, min=1)
    vgroup_name: bpy.props.StringProperty(name="Vertex Group", default="", description="Optional: Limit effect to this group")

class VIEW3D_PT_vasculearn(bpy.types.Panel):
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'VascuLearn'
    bl_label = "Junction Refinement"

    def draw(self, context):
        layout = self.layout
        props = context.scene.vasculearn_props
        
        col = layout.column(align=True)
        col.prop(props, "voxel_size")
        col.prop(props, "smooth_repeats")
        col.prop(props, "vgroup_name")
        
        layout.separator()
        layout.operator("mesh.vasculearn_refine", icon='MOD_SHRINKWRAP')

# --- REGISTRATION ---

classes = (VascuLearnProperties, MESH_OT_vasculearn_refine, VIEW3D_PT_vasculearn)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.vasculearn_props = bpy.props.PointerProperty(type=VascuLearnProperties)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    del bpy.types.Scene.vasculearn_props

if __name__ == "__main__":
    register()