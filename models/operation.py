from .station import Station


class Operation:
    """One required visit to a station, with a duration in minutes."""

    def __init__(self, station: Station, duration: int):
        if not isinstance(station, Station):
            raise TypeError("station must be a Station object.")
        if type(duration) is not int or duration < 1:
            raise ValueError("Duration must be a positive integer in minutes.")

        self.station = station
        self.duration = duration
