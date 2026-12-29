from datetime import datetime


plant_history = {}


def save_observation(
    plant_id,
    species,
    prediction,
    confidence,
    status
):

    observation = {

        "plant_id": plant_id,

        "species": species,

        "prediction": prediction,

        "confidence": confidence,

        "status": status,

        "timestamp": datetime.now().isoformat()
    }


    if plant_id not in plant_history:

        plant_history[plant_id] = []


    plant_history[plant_id].append(
        observation
    )


    return observation


def get_history(plant_id):

    return plant_history.get(
        plant_id,
        []
    )