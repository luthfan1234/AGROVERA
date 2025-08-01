import tensorflow as tf
import numpy as np

class TFLiteModel:
    def __init__(self, model_path: str, label_path: str):
        # Load model
        self.interpreter = tf.lite.Interpreter(model_path=model_path)
        self.interpreter.allocate_tensors()

        # Ambil info input/output
        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()

        # Load labels
        with open(label_path, "r") as f:
            self.labels = [line.strip() for line in f.readlines()]

    def predict(self, image: np.ndarray):
        # Expand dimension sesuai model input
        input_data = np.expand_dims(image, axis=0).astype(np.float32)

        # Set tensor input
        self.interpreter.set_tensor(self.input_details[0]['index'], input_data)

        # Run inference
        self.interpreter.invoke()

        # Ambil hasil output
        output_data = self.interpreter.get_tensor(self.output_details[0]['index'])[0]
        predicted_idx = np.argmax(output_data)
        confidence = float(output_data[predicted_idx])

        return self.labels[predicted_idx], confidence
