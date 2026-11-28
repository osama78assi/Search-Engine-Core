from enum import Enum
from collections import deque


# Enum to represent OR. AND. (and any other operation)
class Operations(Enum):
  AND=1
  OR=2

  # Supported operations list
  sup_ops = ['AND', 'OR']


# For easier error handling and code testing
class InvalidExpressionCodes(Enum):
  OPERATOR_AT_END = 0
  NOT_BEFORE_AN_OPERATOR = 1
  MISSING_OPERATOR = 2
  CONSECUTIVE_OPERATORS = 3
  INVALID_QUERY = 4
  OPERATOR_AT_START = 5
  INVALID_PARENTHESES = 6
  NOT_OPERATOR_WITHOUT_TOKEN = 7
  NOT_AT_THE_END = 8
  EMPTY_PRAENTHESES = 9


# Syntax error class
class InvalidExpression(Exception):
  __code = None # type: InvalidExpressionCodes
  message = None # type: str


  def __init__(self, message: str, code: InvalidExpressionCodes):
    self.__code = code
    self.message = message
    super().__init__(self.message)


  def code(self):
    return self.__code


  def __str__(self):
    return f'[{self.__code.name}]: {self.message}'


# Stack to verify parantheses and support only add
# The add operation is smart enough to know if that should be a smart pop
# Or normal add. With this you can make sure that if the parentheses expression isn't valid
# in the middle of parsing it will throw immediately
# This will eliminate the handling of invalid expression immediately without any effort while parsing
class ParenthesesStack:
  # The internal stack
  __stack = None # type: deque

  # The supported parentheses
  __sup_parentheses= set(['(', ')'])

  # The mapper to remove
  __remove_parentheses_map = {
      ')': '(',
  }

  def __init__(self):
    self.__stack = deque()


  # Smart add and remove
  def upsert(self, parenthese, index) -> None:
    # Supported parenthese
    if parenthese not in self.__sup_parentheses:
      raise ValueError(f'Unsupported parentheses. the supported are: {self.__sup_parentheses}')

    # If it's open then add
    if parenthese not in self.__remove_parentheses_map:
      self.__stack.append((parenthese, index))
      return

    # If it's empty then throw an error
    if len(self.__stack) == 0:
      raise InvalidExpression(f'Syntax error, invalid parentheses expression near index {index}', InvalidExpressionCodes.INVALID_PARENTHESES)

    # It's a closing. So if it matches the last one then it's fine
    last_one = self.__stack.pop()[0]

    if last_one == self.__remove_parentheses_map[parenthese]:
      return

    # Raise an error
    raise InvalidExpression(f'Syntax error, invalid parentheses expression near index {index}', InvalidExpressionCodes.INVALID_PARENTHESES)


  # Getter for the stack. Don't manipulate it okay :)
  def stack(self) -> deque:
    return self.__stack


  # Empty the stack
  def clear(self) -> None:
    self.__stack.clear()


  # Validate must be called when you want to check. If there is items in the stack then it's not valid
  # You will call this when you finish parsing for example
  def is_valid(self) -> bool:
    if len(self.__stack) > 0:
      return False

    return True


  # Get the last one. The only usecase for this one is when the stack
  # Contains an incorrect parentheses and you want to know where is the problem
  # This is useful when you have something like "(((The) expression)"
  def first_error_index(self) -> int:
    if len(self.__stack) > 0:
      return self.__stack.pop()[1]
    return -1
