import tensorflow as tf


MODEL_PATH = "model/plant_health_mobilenetv2.keras"


print("\nLoading model...\n")

model = tf.keras.models.load_model(MODEL_PATH)

print("Model loaded successfully!\n")


print("=" * 70)
print("MODEL SUMMARY")
print("=" * 70)

model.summary()


print("\n" + "=" * 70)
print("TOP-LEVEL LAYERS")
print("=" * 70)

for index, layer in enumerate(model.layers):

    print(
        index,
        layer.name,
        type(layer).__name__,
        getattr(layer, "output_shape", "")
    )