from information_retrieval.text_parsing.text_parser import TextParser
from information_retrieval.text_parsing.helper import Operations, InvalidExpression, InvalidExpressionCodes

## Very basic cell for unit testing
# Start of the test cases:

parser = TextParser()

def test_case_1(printing=True):
  key = '[Must Throw] Word + Operator at end: '
  try:
    parsed_query = parser.parse_query("Ali AND")
    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.OPERATOR_AT_END:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_2(printing=True):
  key = '[Must Throw] Stop word + Operator at end: '
  try:
    parsed_query = parser.parse_query("the AND")
    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.OPERATOR_AT_END:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_3(printing=True):
  key = '[Must Throw] Query has NOT before an operator: '
  try:
    parsed_query = parser.parse_query('Ali NOT NOT NOT AND Ahmad')
    if printing:
      print(key, 'Not Passed')
    return False

  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.NOT_BEFORE_AN_OPERATOR:
        try:
          parsed_query = parser.parse_query('Ali NOT AND Ahmad')
        except InvalidExpression as e:
          if e.code() == InvalidExpressionCodes.NOT_BEFORE_AN_OPERATOR:
            if printing:
              print(key, 'Passed')
            return True
          else:
            if printing:
              print(key, 'Not Passed')
            return False
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_4(printing=True):
  key = '[Must Throw] StopWord + Word (no friendly query): '
  try:
    parsed_query = parser.parse_query('being Hero', friendly_query=False)
    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.MISSING_OPERATOR:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_5(printing=True):
  key = '[Must Throw] Word + Word (no friendly query): '
  try:
    parsed_query = parser.parse_query('Hero Rules', friendly_query=False)
    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.MISSING_OPERATOR:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_6(printing=True):
  key = '[Must Throw] Stop Word + Stop Word (no friendly query): '
  try:
    parsed_query = parser.parse_query('The Being', friendly_query=False)
    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.MISSING_OPERATOR:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_7(printing=True):
  key = '[Must Throw] Word + Stop Word (no friendly query): '
  try:
    parsed_query = parser.parse_query('Go Now', friendly_query=False)
    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.MISSING_OPERATOR:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_8(printing=True):
  key = '[Must Throw] Two operators in the middle: '
  try:
    parsed_query = parser.parse_query('Osama AND OR Ali')
    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.CONSECUTIVE_OPERATORS:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_9(printing=True):
  key = '[Must Throw] Query isn\'t a string: '
  try:
    parsed_query = parser.parse_query(10)
    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.INVALID_QUERY:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_10(printing=True):
  key = '[Must Throw] Query Has an operator followed by a word in the start: '
  try:
    parsed_query = parser.parse_query('AND Osama')
    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.OPERATOR_AT_START:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_11(printing=True):
  key = '[Must Throw] Query Has an operator followed by a stop word in the start: '
  try:
    parsed_query = parser.parse_query("AND him")
    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
      if e.code() == InvalidExpressionCodes.OPERATOR_AT_START:
        if printing:
          print(key, 'Passed')
        return True
      else:
        if printing:
          print(key, 'Not Passed')
        return False


def test_case_12(printing=True):
  key = '[Word] The tree holds one node: '
  try:
    parsed_query = parser.parse_query('Osama')

    correct = (parsed_query.root().operator is None)
    correct &= (parsed_query.root().token == 'osama')
    correct &= (parsed_query.root().left_node is None)
    correct &= (parsed_query.root().right_node is None)

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False

def test_case_13(printing=True):
  key = '[Stop Word] The value is None and wraning will be printed: '
  try:
    parsed_query = parser.parse_query('The')

    correct = (parsed_query is None)

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_14(printing=True):
  key = '[Empty Query] The value is None and wraning will be printed: '
  try:
    parsed_query = parser.parse_query('')

    correct = (parsed_query is None)

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_15(printing=True):
  key = '[Word + Operator + Word] Operator is the root. Operands are leaves: '
  try:
    parsed_query = parser.parse_query('Osama AND Ali')
    correct = parsed_query.root().operator == Operations.AND
    correct &= parsed_query.root().left_node.token == 'osama'
    correct &= parsed_query.root().right_node.token == 'ali'

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_16(printing=True):
  key = '[NOT Word + Operator + NOT NOT Word] Operator is the root. Operands are leaves. Left is negated. Right is not negated: '
  try:
    parsed_query = parser.parse_query('NOT Osama AND NOT NOT Ali')
    correct = parsed_query.root().operator == Operations.AND
    correct &= parsed_query.root().left_node.token == 'osama'
    correct &= parsed_query.root().right_node.token == 'ali'
    correct &= parsed_query.root().left_node.is_negated == True
    correct &= parsed_query.root().right_node.is_negated == False

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_17(printing=True):
  key = '[Word + Operator + Stop Word] Root is the word empty handed: '
  try:
    parsed_query = parser.parse_query('Osama AND him')
    correct = parsed_query.root().token == 'osama'
    correct &= (parsed_query.root().left_node is None)
    correct &= (parsed_query.root().right_node is None)

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_18(printing=True):
  key = '[Not Word + Operator + Not Stop Word] Root is the negated word empty handed: '
  try:
    parsed_query = parser.parse_query('Osama AND him')
    correct = parsed_query.root().token == 'osama'
    correct = parsed_query.root().is_negated = True
    correct &= (parsed_query.root().left_node is None)
    correct &= (parsed_query.root().right_node is None)

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_19(printing=True):
  key = '[Stop Word + Operator + Word] Root is the word empty handed: '
  try:
    parsed_query = parser.parse_query('him AND Osama')
    correct = parsed_query.root().token == 'osama'
    correct &= (parsed_query.root().left_node is None)
    correct &= (parsed_query.root().right_node is None)

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_20(printing=True):
  key = '[Not Stop Word + Operator + Not Word] Root is the word empty handed: '
  try:
    parsed_query = parser.parse_query('him AND Osama')
    correct = parsed_query.root().token == 'osama'
    correct = parsed_query.root().is_negated = True
    correct &= (parsed_query.root().left_node is None)
    correct &= (parsed_query.root().right_node is None)

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_21(printing=True):
  key = '[Word + Operator + Word + Operator + Word] Operators are inner nodes. And operands are leaves: '
  try:
    parsed_query = parser.parse_query('Osama AND Ali OR Ahmad')

    # Take the root
    root = parsed_query.root()

    # Root is AND
    correct = (root.operator == Operations.AND)

    # Take the branches
    left_node = root.left_node
    right_node = root.right_node

    # Check they are not None and not operations
    correct &= (left_node is not None) & (right_node is not None)

    if not correct:
        raise ValueError("Invalid AST")

    # Check their tokens
    correct &= (left_node.operator is None) & (left_node.token == 'osama')
    correct &= (right_node.operator is not None) & (right_node.operator == Operations.OR)

    # Left node must be empty handed
    correct &= (left_node.left_node is None) & (left_node.left_node is None)

    # Take the left and right nodes for the right node (OR hands)
    left_node = right_node.left_node
    right_node = right_node.right_node

    # Check they are not None and not operations
    correct &= (left_node is not None) & (right_node is not None)

    if not correct:
      raise ValueError("Invalid AST")

    # The left must be ali. Right must be ahmad
    correct &= (left_node.operator is None) & (left_node.token == 'ali')
    correct &= (right_node.operator is None) & (right_node.token == 'ahmad')

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_22(printing=True):
  key = '[Not Word + Operator + Word + Operator + Not Not Word] Operators are inner nodes. And operands are leaves: '
  try:
    parsed_query = parser.parse_query('NOT Osama AND Ali OR NOT NOT Ahmad')

    # Take the root
    root = parsed_query.root()

    # Root is AND
    correct = (root.operator == Operations.AND)

    # Take the branches
    left_node = root.left_node
    right_node = root.right_node

    # Check they are not None and not operations
    correct &= (left_node is not None) & (right_node is not None)

    if not correct:
      raise ValueError("Invalid AST")

    # Check their tokens
    correct &= (left_node.operator is None) & (left_node.token == 'osama') & (left_node.is_negated == True)
    correct &= (right_node.operator is not None) & (right_node.operator == Operations.OR)

    # Left node must be empty handed
    correct &= (left_node.left_node is None) & (left_node.left_node is None)

    # Take the left and right nodes for the right node (OR hands)
    left_node = right_node.left_node
    right_node = right_node.right_node

    # Check they are not None and not operations
    correct &= (left_node is not None) & (right_node is not None)

    if not correct:
        raise ValueError("Invalid AST")

    # The left must be ali. Right must be ahmad
    correct &= (left_node.operator is None) & (left_node.token == 'ali') & (left_node.is_negated == False)
    correct &= (right_node.operator is None) & (right_node.token == 'ahmad') & (right_node.is_negated == False)

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_23(printing=True):
  key = '[Stop Word + Operator + Word + Operator + Word] Operators are inner nodes. And operands are leaves: '
  try:
    parsed_query = parser.parse_query('The AND Ali OR Ahmad')

    # Root is OR
    root = parsed_query.root()
    correct = (root.operator == Operations.OR)

    # Take the branches
    left_node = root.left_node
    right_node = root.right_node

    # The left node is ali
    correct &= (left_node is not None) & (left_node.token == 'ali') & (left_node.operator is None)
    # The right node is ahmad
    correct &= (right_node is not None) & (right_node.token == 'ahmad') & (right_node.operator is None)

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_24(printing=True):
  key = '[Not Stop Word + Operator + Word + Operator + Not Word] Operators are inner nodes. And operands are leaves: '
  try:
    parsed_query = parser.parse_query('NOT The AND Ali OR NOT Ahmad')

    # Root is OR
    root = parsed_query.root()
    correct = (root.operator == Operations.OR)

    # Take the branches
    left_node = root.left_node
    right_node = root.right_node

    # The left node is ali
    correct &= (left_node is not None) & (left_node.token == 'ali') & (left_node.operator is None) & (left_node.is_negated == False)
    # The right node is ahmad
    correct &= (right_node is not None) & (right_node.token == 'ahmad') & (right_node.operator is None) & (right_node.is_negated == True)

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_25(printing=True):
  key = '[Word + Operator + Stop Word + Operator + Word] Operators are inner nodes. And operands are leaves: '
  try:
    parsed_query = parser.parse_query('The OR Ali AND Ahmad')

    # Root is AND
    root = parsed_query.root()
    correct = (root.operator == Operations.AND)

    # Take the branches
    left_node = root.left_node
    right_node = root.right_node

    # The left node is ali
    correct &= (left_node is not None) & (left_node.token == 'ali') & (left_node.operator is None)
    # The right node is ahmad
    correct &= (right_node is not None) & (right_node.token == 'ahmad') & (right_node.operator is None)

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_26(printing=True):
  key = '[Not Word + Operator + Not Stop Word + Operator + Not Not Not Word] Operators are inner nodes. And operands are leaves: '
  try:
    parsed_query = parser.parse_query('NOT The OR NOT Ali AND NOT NOT NOT Ahmad')

    # Root is AND
    root = parsed_query.root()
    correct = (root.operator == Operations.AND)

    # Take the branches
    left_node = root.left_node
    right_node = root.right_node

    # The left node is ali
    correct &= (left_node is not None) & (left_node.token == 'ali') & (left_node.operator is None) & (left_node.is_negated == True)
    # The right node is ahmad
    correct &= (right_node is not None) & (right_node.token == 'ahmad') & (right_node.operator is None) & (right_node.is_negated == True)

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_27(printing=True):
  key = '[Word + Operator + Word + Operator + Stop Word] Operators are inner nodes. And operands are leaves: '
  try:
    parsed_query = parser.parse_query('Osama OR Ali AND being')

    # Root is OR
    root = parsed_query.root()
    correct = (root.operator == Operations.OR)

    # Take the branches
    left_node = root.left_node
    right_node = root.right_node

    # The left node is osama
    correct &= (left_node is not None) & (left_node.token == 'osama') & (left_node.operator is None)
    # The right node is ali
    correct &= (right_node is not None) & (right_node.token == 'ali') & (right_node.operator is None)

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_28(printing=True):
  key = '[NOT NOT Word + Operator + NOT Word + Operator + NOT Stop Word] Operators are inner nodes. And operands are leaves: '
  try:
    parsed_query = parser.parse_query('NOT NOT Osama OR NOT Ali AND NOT being')

    # Root is OR
    root = parsed_query.root()
    correct = (root.operator == Operations.OR)

    # Take the branches
    left_node = root.left_node
    right_node = root.right_node

    # The left node is osama
    correct &= (left_node is not None) & (left_node.token == 'osama') & (left_node.operator is None) & (left_node.is_negated == False)
    # The right node is ali
    correct &= (right_node is not None) & (right_node.token == 'ali') & (right_node.operator is None) & (right_node.is_negated == True)

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_29(printing=True):
  key = '[Stop Word + Operator + Stop Word + Operator + Stop Word] None and warning will be printed: '
  try:
    parsed_query = parser.parse_query('the AND him OR her')

    correct = (parsed_query is None)

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


def test_case_30(printing=True):
  key = '[Word + Operator + NOT Stop Word + Operator + Not Not Word + Operator + Stop Word + Operator + Not Word] Operators are inner nodes. And operands are leaves: '
  try:
    parsed_query = parser.parse_query('Osama OR NOT him AND NOT NOT Ali AND her OR NOT Ahmad')

    root = parsed_query.root()

    # Root is AND
    correct = (root.operator == Operations.AND)

    # Take the branches
    left_node = root.left_node
    right_node = root.right_node

    # Check they are not None and not operations
    correct &= (left_node is not None) & (right_node is not None)

    if not correct:
      raise ValueError("Invalid AST")

    # Check their tokens
    correct &= (left_node.operator is None) & (left_node.token == 'osama') & (left_node.is_negated == False)
    correct &= (right_node.operator is not None) & (right_node.operator == Operations.OR)

    # Left node must be empty handed
    correct &= (left_node.left_node is None) & (left_node.left_node is None)

    # Take the left and right nodes for the right node (OR hands)
    left_node = right_node.left_node
    right_node = right_node.right_node

    # Check they are not None and not operations
    correct &= (left_node is not None) & (right_node is not None)

    if not correct:
      raise ValueError("Invalid AST")

    # The left must be ali. Right must be !Ahmad
    correct &= (left_node.operator is None) & (left_node.token == 'ali') & (left_node.is_negated == False)
    correct &= (right_node.operator is None) & (right_node.token == 'ahmad') & (right_node.is_negated == True)

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    if printing:
      print(e)
      print(key, 'Not Passed')
    return False


if __name__ == '__main__':
  # Run all test cases
  test_cases = [
    test_case_1(printing=False),
    test_case_2(printing=False),
    test_case_3(printing=False),
    test_case_4(printing=False),
    test_case_5(printing=False),
    test_case_6(printing=False),
    test_case_7(printing=False),
    test_case_8(printing=False),
    test_case_9(printing=False),
    test_case_10(printing=False),
    test_case_11(printing=False),
    test_case_12(printing=False),
    test_case_13(printing=False),
    test_case_14(printing=False),
    test_case_15(printing=False),
    test_case_16(printing=False),
    test_case_17(printing=False),
    test_case_18(printing=False),
    test_case_19(printing=False),
    test_case_20(printing=False),
    test_case_21(printing=False),
    test_case_22(printing=False),
    test_case_23(printing=False),
    test_case_24(printing=False),
    test_case_25(printing=False),
    test_case_26(printing=False),
    test_case_27(printing=False),
    test_case_28(printing=False),
    test_case_29(printing=False),
    test_case_30(printing=False),
  ]

  passed = 0
  failed = 0

  failed_list = []

  for i, test_case in enumerate(test_cases):
    passed += int(test_case)
    failed += int(not test_case)
    if not test_case:
      failed_list.append(i+1)

  print(f'Successful test cases: {passed} test case ✅')
  print(f'Failed test cases: {failed} test case ❎.\n They are {failed_list}')
