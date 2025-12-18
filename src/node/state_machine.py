class StateMachine:
    def __init__(self):
        self.store = {}

    def apply(self, command):
        op = command["op"]

        if op == "SET":
            self.store[command["key"]] = command["value"]

        elif op == "DEL":
            if command["key"] in self.store:
                del self.store[command["key"]]

        elif op == "GET":
            return self.store.get(command["key"])
