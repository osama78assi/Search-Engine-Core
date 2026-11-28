# Simple class to be able to compare the pair of document_id, weight
class Pair:
  # To store the pair elements
  first = None
  second = None

  # To know which one has priority when comparing
  __first_priority = None # type: bool

  def __init__(self, first, second, first_priority=False):
    self.first = first;
    self.second = second;
    self.__first_priority = first_priority


  # To serve the usecase
  def parse(self, keep_second=True) -> tuple:
    t = [self.first]
    if keep_second:
      t.append(self.second)
      return t

    return self.first


  def __lt__(self, other: 'Pair'):
    if type(other) != Pair:
      raise TypeError(f"Unsupported operator < between instances of 'Pair' and '{type(other)}'")

    if self.__first_priority:
      return self.first < other.first
    else:
      return self.second < other.second


  def __gt__(self, other: 'Pair'):
    if type(other) != Pair:
      raise TypeError(f"Unsupported operator > between instances of 'Pair' and '{type(other)}'")

    if self.__first_priority:
      return self.first > other.first
    else:
      return self.second > other.second


  def __repr__(self) -> str:
    return f'({self.first}, {self.second})'


  def __str__(self) -> str:
    return f'({self.first}, {self.second})'
