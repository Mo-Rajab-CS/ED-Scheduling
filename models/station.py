class Station:
    """A hospital station and the number of patients it can serve at once."""

    def __init__(self, name: str, num_servers: int = 1):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Station name must be a non-empty string.")
        if type(num_servers) is not int or num_servers < 1:
            raise ValueError("Number of servers must be a positive integer.")

        self.name = name.strip()
        self.num_servers = num_servers
