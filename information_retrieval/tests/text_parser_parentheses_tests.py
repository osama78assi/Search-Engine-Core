from information_retrieval.text_parsing.text_parser import TextParser
from information_retrieval.text_parsing.helper import Operations, InvalidExpression, InvalidExpressionCodes

# Cell for unit testing to test the parser with parentheses
parser = TextParser()

def test_case_1(printing=True):
  key = '[Word] The tree holds one node and it saves the parentheses: '
  try:
    parsed_query = parser.parse_query('(Osama)')

    correct = (parsed_query.root().operator is None)
    correct &= (parsed_query.root().token == 'osama')
    correct &= (parsed_query.root().left_node is None)
    correct &= (parsed_query.root().right_node is None)
    correct &= (parsed_query.root().open_parenthes == '(')
    correct &= (parsed_query.root().closed_parenthes == ')')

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


def test_case_2(printing=True):
  key = '[Stop Word] The output must be None: '
  try:
    parsed_query = parser.parse_query('(now)')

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


def test_case_3(printing=True):
  key = '[Word Operator Word] The tree will hold fully handed operator and save the parentheses: '
  try:
    parsed_query = parser.parse_query('(Osama AND Ali)')

    correct = (parsed_query.root().operator is not None)
    correct &= (parsed_query.root().left_node is not None) & (parsed_query.root().left_node.token == 'osama')
    correct &= (parsed_query.root().right_node is not None) & (parsed_query.root().right_node.token == 'ali')
    correct &= (parsed_query.root().open_parenthes == '(')
    correct &= (parsed_query.root().right_node.closed_parenthes == ')')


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


def test_case_4(printing=True):
  key = '[Word Operator Stop Word] The tree will hold the word and save the parentheses: '
  try:
    parsed_query = parser.parse_query('(Osama AND now)')

    correct = (parsed_query.root().token == 'osama')
    correct &= (parsed_query.root().left_node is None)
    correct &= (parsed_query.root().right_node is None)
    correct &= (parsed_query.root().open_parenthes == '(')
    correct &= (parsed_query.root().closed_parenthes == ')')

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


def test_case_5(printing=True):
  key = '[Stop Word Operator Word] The tree will hold the word and save the parentheses: '
  try:
    parsed_query = parser.parse_query('(now AND Osama)')

    correct = (parsed_query.root().token == 'osama')
    correct &= (parsed_query.root().left_node is None)
    correct &= (parsed_query.root().right_node is None)
    correct &= (parsed_query.root().open_parenthes == '(')
    correct &= (parsed_query.root().closed_parenthes == ')')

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


def test_case_6(printing=True):
  key = '[Stop Word Operator Stop Word] The tree will hold the word and save the parentheses: '
  try:
    parsed_query = parser.parse_query('(now AND being)')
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


def test_case_7(printing=True):
  key = '[Word Operator Word Operator Word] The tree will have operators as inner nodes and operands as leaves nodes: '
  try:
    parsed_query = parser.parse_query('(Osama OR Ali AND Ahmad)')
    correct = (parsed_query.root() is not None)

    correct &= (parsed_query.root().operator == Operations.OR)
    correct &= (parsed_query.root().left_node is not None) & (parsed_query.root().right_node is not None)

    correct &= (parsed_query.root().left_node.token == 'osama')
    correct &= (parsed_query.root().right_node.operator == Operations.AND)

    correct &= (parsed_query.root().right_node.left_node is not None) & (parsed_query.root().right_node.left_node.token == 'ali')
    correct &= (parsed_query.root().right_node.right_node is not None) & (parsed_query.root().right_node.right_node.token == 'ahmad')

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


def test_case_8(printing=True):
  key = '[Stop Word Operator Word Operator Word] The tree will have operators as inner nodes and operands as leaves nodes: '
  try:
    parsed_query = parser.parse_query('(Now OR Ali AND Ahmad)')
    correct = (parsed_query.root() is not None)

    correct &= (parsed_query.root().operator == Operations.AND)
    correct &= (parsed_query.root().left_node is not None) & (parsed_query.root().right_node is not None)

    correct &= (parsed_query.root().left_node.token == 'ali')
    correct &= (parsed_query.root().right_node.token == 'ahmad')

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


def test_case_9(printing=True):
  key = '[Word Operator Stop Word Operator Word] The tree will hold the second operator points to the two words and save the parentheses: '
  try:
    parsed_query = parser.parse_query('(osama OR now AND Ahmad)')
    correct = (parsed_query.root() is not None)

    correct &= (parsed_query.root().operator == Operations.AND)
    correct &= (parsed_query.root().left_node is not None) & (parsed_query.root().right_node is not None)

    correct &= (parsed_query.root().left_node.token == 'osama')
    correct &= (parsed_query.root().right_node.token == 'ahmad')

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


def test_case_10(printing=True):
  key = '[Word Operator Word Operator Stop Word] The tree will hold the second operator points to the two words and save the parentheses: '
  try:
    parsed_query = parser.parse_query('(osama OR Ahmad AND now)')
    correct = (parsed_query.root() is not None)

    correct &= (parsed_query.root().operator == Operations.OR)
    correct &= (parsed_query.root().left_node is not None) & (parsed_query.root().right_node is not None)

    correct &= (parsed_query.root().left_node.token == 'osama')
    correct &= (parsed_query.root().right_node.token == 'ahmad')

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


def test_case_11(printing=True):
  key = '[Stop Word Operator Word Operator Stop Word] The tree will hold one node: '
  try:
    parsed_query = parser.parse_query('(now OR Ahmad AND now)')
    correct = (parsed_query.root() is not None)

    correct &= (parsed_query.root().token == 'ahmad')
    correct &= (parsed_query.root().left_node is None) & (parsed_query.root().right_node is None)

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


def test_case_12(printing=True):
  key = '[Word Word Operator Stop Word Operator Stop Word] The tree will hold one node: '
  try:
    parsed_query = parser.parse_query('(Osama OR him AND her)')
    correct = (parsed_query.root() is not None)

    correct &= (parsed_query.root().token == 'osama')
    correct &= (parsed_query.root().left_node is None) & (parsed_query.root().right_node is None)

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
  key = '[Stop Word Word Operator Stop Word Operator Word] The tree will hold one node: '
  try:
    parsed_query = parser.parse_query('(her OR him AND Osama)')
    correct = (parsed_query.root() is not None)

    correct &= (parsed_query.root().token == 'osama')
    correct &= (parsed_query.root().left_node is None) & (parsed_query.root().right_node is None)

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
  key = '[Stop Word Word Operator Stop Word Operator Stop Word] The tree will hold one node: '
  try:
    parsed_query = parser.parse_query('(her OR him AND Osama)')
    correct = (parsed_query.root() is not None)

    correct &= (parsed_query.root().token == 'osama')
    correct &= (parsed_query.root().left_node is None) & (parsed_query.root().right_node is None)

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
  key = '[(  Word   )] The tree must hold one node'
  try:
    parsed_query = parser.parse_query('(osama   )')
    correct = (parsed_query.root() is not None)

    correct &= (parsed_query.root().token == 'osama')
    correct &= (parsed_query.root().left_node is None) & (parsed_query.root().right_node is None)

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
  key = '[Must Throw] (Operator): Operator at end'
  try:
    parsed_query = parser.parse_query('(AND)')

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


def test_case_17(printing=True):
  key = '[Must Throw] (Word NOT Operator): not before an operator'
  try:
    parsed_query = parser.parse_query('(Osama NOT AND)')

    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.NOT_BEFORE_AN_OPERATOR:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_18(printing=True):
  key = '[Must Throw] (Word NOT): \'NOT\' at the end'
  try:
    parsed_query = parser.parse_query('(Osama AND NOT)')

    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.NOT_AT_THE_END:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_19(printing=True):
  key = '[Must Throw] (Word NOT   ): \'NOT\' at the end'
  try:
    parsed_query = parser.parse_query('(Osama AND NOT   )')

    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.NOT_AT_THE_END:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_20(printing=True):
  key = '[Must Throw] (Word NOT   ): \'NOT\' at the end'
  try:
    parsed_query = parser.parse_query('NOT')

    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.NOT_AT_THE_END:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_21(printing=True):
  key = '[Must Throw] (Word NOT   ): \'NOT\' at the end'
  try:
    parsed_query = parser.parse_query('NOT ')

    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.NOT_AT_THE_END:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_22(printing=True):
  key = '[Must Throw] \'Operator \' : Operator at the end'
  try:
    parsed_query = parser.parse_query('AND  ')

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


def test_case_23(printing=True):
  key = '[Must Throw] (Operator   ): Operator at the end'
  try:
    parsed_query = parser.parse_query('(AND  )')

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


def test_case_24(printing=True):
  key = '[Must Throw] (Word Operator   ): Operator at the end'
  try:
    parsed_query = parser.parse_query('(Osama AND  )')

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


def test_case_25(printing=True):
  key = '[Must Throw] (Operator Word   ): Operator at the start'
  try:
    parsed_query = parser.parse_query('(AND Osama )')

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


def test_case_26(printing=True):
  key = '[Must Throw] (Operator Stop Word): Operator at the end'
  try:
    parsed_query = parser.parse_query('(AND him)')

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


def test_case_27(printing=True):
  key = '[Must Throw] (Operator Stop Word): Operator at the end'
  try:
    parsed_query = parser.parse_query('(AND him  )')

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


def test_case_28(printing=True):
  key = '[Must Throw] \'Word (Word Operator Word)\' (No friendly query): Misisng operator'
  try:
    parsed_query = parser.parse_query('Osama ( Ali AND osama  )', friendly_query=False)
    # parsed_query.pretty_print()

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


def test_case_29(printing=True):
  key = '[Must Throw] \'Stop Word (Word Operator Word)\' (No friendly query): Misisng operator'
  try:
    parsed_query = parser.parse_query('him ( Ali AND osama  )', friendly_query=False)
    parsed_query.pretty_print()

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


def test_case_30(printing=True):
  key = '[Must Throw] \'(Word Operator Word) Word\' (No friendly query): Misisng operator'
  try:
    parsed_query = parser.parse_query('( Ali AND osama  ) Osama', friendly_query=False)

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


def test_case_31(printing=True):
  key = '[Must Throw] \'(Word Operator Word) (Word Operator Wor)\' (No friendly query): Misisng operator'
  try:
    parsed_query = parser.parse_query('( Ali AND osama  ) (Osama AND Ali  )', friendly_query=False)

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


def test_case_32(printing=True):
  key = '[Nested Parentheses] ((Word Operator Word) Operator Word ) the root must have the nested on its left and the rest on its right'
  try:
    parsed_query = parser.parse_query('((osama OR Ahmad) AND Ali)')
    # parsed_query.pretty_print()

    correct = (parsed_query.root() is not None)

    correct &= (parsed_query.root().operator == Operations.AND)
    correct &= (parsed_query.root().left_node is not None)
    correct &= (parsed_query.root().left_node.operator == Operations.OR)
    correct &= (parsed_query.root().left_node.left_node is not None) & (parsed_query.root().left_node.left_node.token == 'osama')
    correct &= (parsed_query.root().left_node.right_node is not None) & (parsed_query.root().left_node.right_node.token == 'ahmad')
    correct &= (parsed_query.root().right_node is not None) & (parsed_query.root().right_node.token == 'ali')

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


def test_case_33(printing=True):
  key = '[Nested Parentheses] ((Word Operator Word) Operator Word Operator (Word Operator Word) Operator Word) The expression should be correct :)'
  try:
    parsed_query = parser.parse_query('((osama OR Ahmad) AND Ali) OR ((Israa AND Sara) OR Tasnim)')

    correct = (parsed_query.root() is not None)

    # Testing the root
    correct &= (parsed_query.root().operator == Operations.OR)

    # Testing the left

    left = parsed_query.root().left_node
    right = parsed_query.root().right_node

    correct &= (left is not None)
    correct &= (right is not None)

    if not correct:
      raise ValueError("Invalid expression")

    # The left is '((Osama OR Ahmad) AND Ali)'
    correct &= (left.operator == Operations.AND)

    # The OR part
    correct &= (left.left_node is not None) & (left.left_node.operator == Operations.OR)
    correct &= (left.left_node is not None) & (left.left_node.left_node is not None) & (left.left_node.left_node.token == 'osama')
    correct &= (left.left_node is not None) & (left.left_node.right_node is not None) & (left.left_node.right_node.token == 'ahmad')

    # The word part
    correct &= (left.right_node is not None) & (left.right_node.token == 'ali')

    # The right is ((Israa AND Sara) OR Tasnim)
    correct &= (right.operator == Operations.OR)

    # The AND part
    correct &= (right.left_node is not None) & (right.left_node.operator == Operations.AND)
    correct &= (right.left_node is not None) & (right.left_node.left_node is not None) & (right.left_node.left_node.token == 'israa')
    correct &= (right.left_node is not None) & (right.left_node.right_node is not None) & (right.left_node.right_node.token == 'sara')

    # The word part
    correct &= (right.right_node is not None) & (right.right_node.token == 'tasnim')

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


def test_case_34(printing=True):
  key = '[Must Throw] \'()\': Misisng empty parentheses'
  try:
    parsed_query = parser.parse_query('()')

    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.EMPTY_PRAENTHESES:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_35(printing=True):
  key = '[Must Throw] \'( )\': Misisng empty parentheses'
  try:
    parsed_query = parser.parse_query('( )')

    if printing:
      print(key, 'Not Passed')
    return False
  except InvalidExpression as e:
    if e.code() == InvalidExpressionCodes.EMPTY_PRAENTHESES:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False


def test_case_36(printing=True):
  key = 'NOT \'( Expression )\': The negation state will be on the operator token'
  try:
    parsed_query = parser.parse_query('NOT ( Osama AND Ali )')

    correct = (parsed_query is not None) & (parsed_query.root().operator == Operations.AND) & (parsed_query.root().is_negated)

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


def test_case_37(printing=True):
  key = 'NOT \'( NOT Word )\': The word will not be negative'
  try:
    parsed_query = parser.parse_query('NOT ( NOT Osama )')

    correct = (parsed_query is not None) & (parsed_query.root().token == 'osama') & (not parsed_query.root().is_negated)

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


def test_case_38(printing=True):
  key = 'NOT \'( NOT Word Operator Word )\': The expression will be negated. Same for the first token'
  try:
    parsed_query = parser.parse_query('NOT ( NOT Osama OR Ali )')

    correct = (parsed_query is not None) & (parsed_query.root().operator == Operations.OR) & (parsed_query.root().is_negated)
    correct &= (parsed_query.root().left_node.token == 'osama') & (parsed_query.root().left_node.is_negated)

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


def test_case_39(printing=True):
  key = 'The stack of parentheses must be cleared before the other call'
  try:
    try:
      q = parser.parse_query('((Error)')
    except Exception as e:
      if isinstance(e, InvalidExpression) and e.code() != InvalidExpressionCodes.INVALID_PARENTHESES:
        raise ValueError("Test case Failed")

    qt = parser.parse_query('(NOT Error)')
    # qt.pretty_print()
    correct = (qt.root() is not None) & (qt.root().token != '')

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    print(e)
    if printing:
        print(key, 'Not Passed')
    return False


def test_case_40(printing=True):
  key = '[Parentheses + Operator + (NOT expression)] must be valid'
  try:
    qt = parser.parse_query('(Osama AND Ali AND Ahamd) OR (NOT Roaa)')
    # qt.pretty_print()
    correct = (qt.root() is not None) & (qt.root().token != '')

    if correct:
      if printing:
        print(key, 'Passed')
      return True
    else:
      if printing:
        print(key, 'Not Passed')
      return False
  except Exception as e:
    print(e)
    if printing:
        print(key, 'Not Passed')
    return False


if __name__ == '__main__':
  test_cases = [
    test_case_1(False),
    test_case_2(False),
    test_case_3(False),
    test_case_4(False),
    test_case_5(False),
    test_case_6(False),
    test_case_7(False),
    test_case_8(False),
    test_case_9(False),
    test_case_10(False),
    test_case_11(False),
    test_case_12(False),
    test_case_13(False),
    test_case_14(False),
    test_case_15(False),
    test_case_16(False),
    test_case_17(False),
    test_case_18(False),
    test_case_19(False),
    test_case_20(False),
    test_case_21(False),
    test_case_22(False),
    test_case_23(False),
    test_case_24(False),
    test_case_25(False),
    test_case_26(False),
    test_case_27(False),
    test_case_28(False),
    test_case_29(False),
    test_case_30(False),
    test_case_31(False),
    test_case_32(False),
    test_case_33(False),
    test_case_34(False),
    test_case_35(False),
    test_case_36(False),
    test_case_37(False),
    test_case_38(False),
    test_case_39(False),
    test_case_40(False),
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
  print(f'Failed test cases: {failed} test case ❎.\n\tThey are {failed_list}')
