import base64
import io
import cv2
import numpy as np
import tensorflow as tf
from PIL import Image

def get_gradcam_heatmap(img_array, model, last_conv_layer_name="out_relu", nested_model_name="mobilenetv2_1.00_224", pred_index=None):
    # Locate the nested MobileNetV2 model
    base_model = model.get_layer(nested_model_name)
    last_conv_layer = base_model.get_layer(last_conv_layer_name)

    # Sub-model mapping base_model's input to (last conv layer output, base_model output)
    conv_submodel = tf.keras.Model(
        inputs=base_model.inputs,
        outputs=[last_conv_layer.output, base_model.output]
    )

    # Sub-model for the classification head on top of MobileNetV2
    classifier_input = tf.keras.Input(shape=base_model.output.shape[1:])
    x = classifier_input
    head_layers = ["global_average_pooling2d", "dropout", "dense"]
    for layer_name in head_layers:
        try:
            x = model.get_layer(layer_name)(x)
        except ValueError:
            pass
    classifier_model = tf.keras.Model(inputs=classifier_input, outputs=x)

    # Preprocessing layers prior to MobileNetV2 (sequential_1, true_divide, subtract)
    preproc_input = model.input
    x_prep = preproc_input
    for layer in model.layers:
        if layer.name == nested_model_name:
            break
        if layer.name != model.layers[0].name:
            x_prep = layer(x_prep)
    prep_model = tf.keras.Model(inputs=preproc_input, outputs=x_prep)

    # Compute gradients with GradientTape
    with tf.GradientTape() as tape:
        preprocessed = prep_model(img_array)
        conv_outputs, base_outputs = conv_submodel(preprocessed)
        tape.watch(conv_outputs)
        preds = classifier_model(base_outputs)
        if pred_index is None:
            pred_index = tf.argmax(preds[0])
        class_channel = preds[:, pred_index]

    grads = tape.gradient(class_channel, conv_outputs)
    pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))

    conv_outputs = conv_outputs[0]
    heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
    heatmap = tf.squeeze(heatmap)
    heatmap = tf.maximum(heatmap, 0) / (tf.math.reduce_max(heatmap) + 1e-10)
    return heatmap.numpy()

def generate_gradcam_base64(image_bytes: bytes, model, target_size=(224, 224), pred_index=None) -> str:
    # Decode raw input image
    orig_img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    orig_w, orig_h = orig_img.size

    # Resize and format for model input
    resized_img = orig_img.resize(target_size)
    img_array = tf.keras.preprocessing.image.img_to_array(resized_img)
    img_array = np.expand_dims(img_array, axis=0)

    # Compute heatmap
    heatmap = get_gradcam_heatmap(img_array, model, pred_index=pred_index)

    # Resize heatmap to match original image dimensions
    heatmap = cv2.resize(heatmap, (orig_w, orig_h))
    heatmap = np.uint8(255 * heatmap)
    heatmap_colored = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)

    # Blend original image and heatmap
    orig_cv = np.array(orig_img)
    orig_cv = cv2.cvtColor(orig_cv, cv2.COLOR_RGB2BGR)
    overlay = cv2.addWeighted(orig_cv, 0.6, heatmap_colored, 0.4, 0)

    # Encode result to base64 JPEG
    _, buffer = cv2.imencode(".jpg", overlay)
    base64_str = base64.b64encode(buffer).decode("utf-8")
    return f"data:image/jpeg;base64,{base64_str}"