"""Train a baseline CNN on class-folder image data (PlantVillage-style)."""
import json
from pathlib import Path
import tensorflow as tf
from tensorflow.keras import layers, models

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "datasets" / "PlantVillage"
MODEL_DIR = ROOT / "models"
IMG_SIZE = (224, 224)
BATCH_SIZE = 8
SEED = 42

if not DATA_DIR.exists():
    raise SystemExit(f"Dataset folder not found: {DATA_DIR}\nCreate it and put one class folder per disease inside it.")

train_ds = tf.keras.utils.image_dataset_from_directory(
    DATA_DIR, validation_split=0.2, subset="training", seed=SEED,
    image_size=IMG_SIZE, batch_size=BATCH_SIZE
)
val_ds = tf.keras.utils.image_dataset_from_directory(
    DATA_DIR, validation_split=0.2, subset="validation", seed=SEED,
    image_size=IMG_SIZE, batch_size=BATCH_SIZE
)
class_names = train_ds.class_names
AUTOTUNE = tf.data.AUTOTUNE
train_ds = train_ds.shuffle(100).prefetch(AUTOTUNE)
val_ds = val_ds.prefetch(AUTOTUNE)

model = models.Sequential([
    layers.Input(shape=(224, 224, 3)),
    layers.Rescaling(1./255),
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.08),
    layers.Conv2D(32, 3, activation="relu"), layers.MaxPooling2D(),
    layers.Conv2D(64, 3, activation="relu"), layers.MaxPooling2D(),
    layers.Conv2D(128, 3, activation="relu"), layers.MaxPooling2D(),
    layers.GlobalAveragePooling2D(),
    layers.Dropout(0.3),
    layers.Dense(128, activation="relu"),
    layers.Dense(len(class_names), activation="softmax")
])
model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
MODEL_DIR.mkdir(exist_ok=True)

checkpoint_callback = tf.keras.callbacks.ModelCheckpoint(
    filepath=MODEL_DIR / "training_checkpoint.keras",
    save_best_only=False,
    save_freq="epoch"
)

model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=12,
    callbacks=[checkpoint_callback]
)

model.save(MODEL_DIR / "disease_model.keras")
(MODEL_DIR / "class_names.json").write_text(json.dumps(class_names, indent=2), encoding="utf-8")
print("Saved model and class labels. Evaluate on a separate test set before relying on predictions.")
