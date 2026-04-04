import enum


class VehicleType(str, enum.Enum):
    MOTORCYCLE = "motorcycle"
    CAR = "car"
    BUS = "bus"


class SpotType(str, enum.Enum):
    SMALL = "small"    # motorcycle only
    MEDIUM = "medium"  # motorcycle, car
    LARGE = "large"    # motorcycle, car, bus


class TicketStatus(str, enum.Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
