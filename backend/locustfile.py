from locust import HttpUser, task, between


class AirlineUser(HttpUser):
    #Users should wait 1 to 3 minutes between actions
    wait_time = between(1, 3)
    token = None

    def on_start(self):
        """
        Design Doc  -> POST /auth/token
        """
        # Here, 'admin' and 'password' must be the current usernames on system
        response = self.client.post("/auth/token", json={"username": "admin", "password": "password"})

        if response.status_code == 200:
            # Receive the token and save it for use in future requests
            self.token = response.json().get("access_token")
            print("Login Successful!")
        else:
            print("Login Unsuccessful! Status:", response.status_code)

    @task(3)
    def search_flights(self):
        """
        The most frequent action users will perform: Flight Search
        Design Doc  -> GET /flights
        """
        headers = {}
        if self.token:
            headers = {"Authorization": f"Bearer {self.token}"}

        self.client.get("/flights", headers=headers)

    @task(1)
    def view_pilots(self):
        """
        A less frequent action: Listing pilots.
        Design Doc-> GET /pilots
        """
        headers = {}
        if self.token:
            headers = {"Authorization": f"Bearer {self.token}"}

        self.client.get("/pilots", headers=headers)