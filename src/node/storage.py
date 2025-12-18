class Storage:
    def __init__(self):
        self.log = []

    def append(self, entry):
        self.log.append(entry)

    def get(self, index):
        return self.log[index]

    def last_index(self):
        return len(self.log) - 1
