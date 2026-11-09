import json
import bpy


# --------------------------------------------------------------------------------------------------
def load_driver_file(driver_file: str) -> dict[str, any] | None:
    if not driver_file:
        return
    with open(driver_file, "r") as input_file:
        return json.load(input_file)


# --------------------------------------------------------------------------------------------------
def load_import_properties(driver_data: dict):
    # model_data = {k: v for k, v in driver_data.items() if k == "model_list"}
    model_list = [m for m in driver_data["model_list"]]

    models = {
        k: v
        for k, v in model_list.items()
        if k
        not in [
            "mesh_list",
            "animation_list",
            "model_list",
            "ueviewer_mat",
            "texture_path",
            "diffuse_map",
            "specular_map",
            "normal_map",
        ]
    }

    for model in models:
        load_model(model_items=model)


# --------------------------------------------------------------------------------------------------
def load_model(model: dict):
    exclusions = [
        "mesh_list",
        "animation_list",
        "model_list",
        "ueviewer_mat",
        "texture_path",
        "diffuse_map",
        "specular_map",
        "normal_map",
    ]

    model_props = {k: v for k, v in model.items() if k not in [exclusions]}

    display_name = model_props["display_name"]

    print()
    print()
    print(f"Loading Model: {display_name}")

    load_materials(model)


# --------------------------------------------------------------------------------------------------
def load_materials(model: dict):
    material_types = [
        "ueviewer_mat",
        "texture_path",
        "diffuse_map",
        "specular_map",
        "normal_map",
    ]

    for material_type in material_types:
        file_path = model.get(material_type).get("file_path")
        display_name = model.get(material_type).get("display_name")

        print(f"    Loading {material_type}: {display_name}")
        # print(f"        file_path: {file_path}")
        print(f"        display_name: {display_name}")


# --------------------------------------------------------------------------------------------------
def load_mesh(mesh: dict):
    pass


# --------------------------------------------------------------------------------------------------
def load_animation(animation: dict):
    pass


# --------------------------------------------------------------------------------------------------
driver_file = "D:/_development/Blender. Addons. Projects/addons/Batch_ActorX_Import_Addon/user_drivers/full h20 f04 h02 import.json"
print()
print()
print()
print()
if driver_data := load_driver_file(driver_file):
    model_list = [m for m in driver_data["model_list"]]
    import_properties = load_import_properties(driver_file)

    for model in model_list:
        load_model(model=model)
