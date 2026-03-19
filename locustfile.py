"""Locust нагрузочное тестирование MLOps API."""

import random

from locust import HttpUser, between, task


PREDICT_DATA_IRIS = {
    "model_name": "test_model",
    "data": [
        {
            "sepal length (cm)": 5.1,
            "sepal width (cm)": 3.5,
            "petal length (cm)": 1.4,
            "petal width (cm)": 0.2,
        }
    ],
}

PREDICT_DATA_WINE = {
    "model_name": "test_model",
    "data": [
        {
            "alcohol": 14.23,
            "malic_acid": 1.71,
            "ash": 2.43,
            "alcalinity_of_ash": 15.6,
            "magnesium": 127.0,
            "total_phenols": 2.80,
            "flavanoids": 3.06,
            "nonflavanoid_phenols": 0.28,
            "proanthocyanins": 2.29,
            "color_intensity": 5.64,
            "hue": 1.04,
            "od280/od315_of_diluted_wines": 3.92,
            "proline": 1065.0,
        }
    ],
}


class ReadOnlyUser(HttpUser):
    """Пользователь, который только читает данные (GET-запросы)."""

    wait_time = between(0.5, 2)
    weight = 3

    @task(3)
    def health_check(self):
        self.client.get("/health")

    @task(2)
    def list_model_types(self):
        self.client.get("/api/models/types")

    @task(2)
    def list_models(self):
        self.client.get("/api/models/")

    @task(1)
    def list_datasets(self):
        self.client.get("/api/datasets/")


class InferenceUser(HttpUser):
    """Пользователь, который активно делает predict-запросы."""

    wait_time = between(0.1, 1)
    weight = 5

    @task(8)
    def predict(self):
        data = random.choice([PREDICT_DATA_IRIS, PREDICT_DATA_WINE])
        self.client.post("/api/models/predict", json=data, name="/api/models/predict")

    @task(2)
    def health_check(self):
        self.client.get("/health")

    @task(1)
    def list_models(self):
        self.client.get("/api/models/")


class MixedUser(HttpUser):
    """Смешанный пользователь."""

    wait_time = between(1, 3)
    weight = 2

    @task(4)
    def predict(self):
        self.client.post(
            "/api/models/predict",
            json=PREDICT_DATA_IRIS,
            name="/api/models/predict",
        )

    @task(2)
    def list_models(self):
        self.client.get("/api/models/")

    @task(2)
    def list_datasets(self):
        self.client.get("/api/datasets/")

    @task(1)
    def get_model_types(self):
        self.client.get("/api/models/types")

    @task(1)
    def health_check(self):
        self.client.get("/health")
