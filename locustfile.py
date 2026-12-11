import random
from locust import HttpUser, between, task


class FastAPIUser(HttpUser):
    """Simulates concurrent users hitting all FastAPI endpoints."""

    wait_time = between(0.5, 2.0)

    @task(3)
    def get_root(self):
        self.client.get("/")

    @task(2)
    def get_addition(self):
        a = random.randint(1, 100)
        b = random.randint(1, 100)
        self.client.get(f"/addition?a={a}&b={b}", name="/addition")

    @task(2)
    def post_multiply(self):
        self.client.post(
            "/multiply",
            json={"a": random.randint(1, 100), "b": random.randint(1, 100)},
        )

    @task(2)
    def post_divide(self):
        self.client.post(
            "/divide",
            json={"a": random.randint(1, 100), "b": random.randint(1, 100)},
        )

    @task(2)
    def get_greeting(self):
        name = random.choice(["Alice", "Bob", "Charlie", "DevOps"])
        self.client.get(f"/greeting?name={name}", name="/greeting")

    @task(1)
    def put_update_item(self):
        item_id = random.randint(1, 5)
        self.client.put(
            f"/update/{item_id}",
            json={"name": f"Item {item_id}"},
            name="/update/[id]",
        )

    @task(1)
    def delete_remove_item(self):
        item_id = random.randint(1, 5)
        self.client.delete(f"/remove/{item_id}", name="/remove/[id]")

    @task(2)
    def get_secure_authorized(self):
        self.client.get(
            "/secure",
            headers={"api-key": "mysecretkey"},
            name="/secure [authorized]",
        )

    @task(1)
    def get_secure_unauthorized(self):
        with self.client.get(
            "/secure",
            headers={"api-key": "invalid-key"},
            name="/secure [unauthorized]",
            catch_response=True,
        ) as response:
            if response.status_code == 401:
                response.success()
            else:
                response.failure(f"Expected 401, got {response.status_code}")
