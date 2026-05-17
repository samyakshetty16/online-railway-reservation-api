class NotFoundException(Exception):
    pass


class BusinessRuleException(Exception):
    pass


class DuplicateEntryException(Exception):
    pass


class ValidationException(Exception):
    pass


class PaymentFailedException(Exception):
    pass


class ReservationConflictException(Exception):
    pass


class TrainScheduleConflictException(Exception):
    pass


class EmailSendFailedException(Exception):
    pass
