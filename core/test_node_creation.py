import json
import bpy

node_tree = bpy.data.node_groups["ActorX Import Node Tree"]
driver_file = "D:/_development/Blender. Addons. Projects/addons/Batch_ActorX_Import_Addon/user_drivers/2026-11-06_06-11-24_nodes.json"
driver_data = {}
with open(str(driver_file), "r") as input_file:
    driver_data = json.load(input_file)

model_list = [m for m in driver_data["model_list"]]
for model in model_list:
    print()
    print("model")
    print("-----------------------------------------------")
    for k, v in model.items():
        print(k, ":", v)

if ml := driver_data.get("model_list"):
    for model in ml:
        print()
        print()
        print("model")
        print("-----------------------------------------------")
        for k, v in model.items():
            print(k, ":", v)
        print()
        print()
        node_location_x = float(model["node_location_x"])
        node_location_y = float(model["node_location_y"])
        # x, y = loc.split(",")
        nn = node_tree.nodes.new("ActorXModelNode")
        nn.location = (node_location_x, node_location_y)
        model_items = {k:v for k, v in model.items() if k not in [
                "mesh_list",
                "animation_list",
                "model_list",
                "ueviewer_mat",
                "texture_path",
                "diffuse_map",
                "specular_map",
                "normal_map",
        ]}
        for k, v in model_items.items():
            print(k, ":", v)
            setattr(nn.ax_model_props, k, v)
        model_items = {k:v for k, v in model.items() if k in [
                "ueviewer_mat",
                "texture_path",
                "diffuse_map",
                "specular_map",
                "normal_map",
        ]}
        for k, v in model_items.items():
            print(k, ":", v)
            q = getattr(nn.ax_model_props, k)
            r = model.get(k).get("file_path")
            setattr(q, "file_path", r)
            print(q, ":", r)
            r = model.get(k).get("display_name")
            # r = Path(r).name
            setattr(q, "display_name", r)
