class TodoNotFoundError(LookupError):
    """
    Raised when a TodoItem is not found
    """

class DuplicateTodoError(ValueError):
    """
    Raised when a TodoItem is duplicated
    """

class InvalidTodoTransitionError(ValueError):
    """
    Raised when a TodoItem status transition is not valid
    """
class InvalidDateRangeError(ValueError):
    """Raised when due_from is later than due_to."""