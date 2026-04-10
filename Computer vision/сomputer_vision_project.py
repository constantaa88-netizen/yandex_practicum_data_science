import pandas as pd
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.optimizers import Adam
from sklearn.metrics import mean_absolute_error

def load_train(path):
    labels = pd.read_csv(path + 'labels.csv')
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        horizontal_flip=True,
        validation_split=0.25
    )
    train_gen_flow = train_datagen.flow_from_dataframe(
        dataframe=labels,
        directory=path + 'final_files/',
        x_col='file_name',
        y_col='real_age',
        target_size=(224, 224),
        batch_size=32,
        class_mode='raw',
        subset='training',
        seed=17
    )
    return train_gen_flow

def load_test(path):
    labels = pd.read_csv(path + 'labels.csv')
    test_datagen = ImageDataGenerator(
        rescale=1./255,
        validation_split=0.25
    )
    test_gen_flow = test_datagen.flow_from_dataframe(
        dataframe=labels,
        directory=path + 'final_files/',
        x_col='file_name',
        y_col='real_age',
        target_size=(224, 224),
        batch_size=32,
        class_mode='raw',
        subset='validation',
        seed=17
    )
    return test_gen_flow

def create_model(input_shape=(224, 224, 3)):
    model = Sequential()
    optimizer = Adam(learning_rate=0.01)

    model.add(Conv2D(32, (3, 3), activation='relu', input_shape=input_shape))
    model.add(MaxPooling2D((2, 2)))
    model.add(Conv2D(64, (3, 3), activation='relu'))
    model.add(MaxPooling2D((2, 2)))
    model.add(Flatten())
    model.add(Dense(128, activation='relu'))
    model.add(Dropout(0.5))
    model.add(Dense(1, activation='relu'))  # Выходной слой для регрессии

    model.compile(optimizer=optimizer, loss='mean_squared_error')
    model.summary()
    return model

def train_model(model, train_data, test_data, epochs=10, steps_per_epoch=None, validation_steps=None):
    model.fit(
        train_data,
        validation_data=test_data,
        epochs=epochs,
        steps_per_epoch=steps_per_epoch,
        validation_steps=validation_steps,
        verbose=2
    )
    return model


# Загружаем данные
train_data = load_train('/datasets/faces/')
test_data = load_test('/datasets/faces/')

# Создаем модель
model = create_model()

# Обучаем модель
trained_model = train_model(model, train_data, test_data)

# Прогнозируем на тестовой выборке
predictions = trained_model.predict(test_data)

# Получаем истинные значения
true_values = test_data.labels

# Рассчитываем MAE
mae = mean_absolute_error(true_values, predictions)
print(f"Mean Absolute Error (MAE) on test set: {mae}")





