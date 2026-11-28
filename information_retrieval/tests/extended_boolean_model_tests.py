from information_retrieval.models.extended_boolean.model import ExtendedBoolModel

from math import pow
from functools import reduce

def perform_AND(p: int = 2, *terms: int):
  return 1.0 - pow(reduce(lambda acc, curr: acc + pow((1 - curr), p), terms, 0) / len(terms), (1.0/p))


def perform_OR(p: int = 2, * terms: int):
  return pow(reduce(lambda acc, curr: acc + pow(curr, p), terms, 0) / len(terms), (1.0/p))

def perform_NOT(term):
  return 1 - term
def test_case_1(logging=False):
  try:
    if logging: print("[Normal AND operator between two operands]")

    model = ExtendedBoolModel({
        "1": 'Osama ahmad',
        "2": 'ahmad',
        "3": 'osama'
        })

    result = model.search_adjusted("Osama AND Ahmad", return_weights=True)

    if logging: print(result)

    correct = True
    correct &= (len(result) == 3)
    if not correct:
      return False
    correct &= (result[0] == ('1', perform_AND(2, 1, 1)))
    correct &= (result[1] == ('2', perform_AND(2, 1, 0)))
    correct &= (result[2] == ('3', perform_AND(2, 1, 0)))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_2(logging=False):
  try:
    if logging: print("[Normal AND operator between three operands]")

    model = ExtendedBoolModel({
        "1": 'Osama ahmad Reem',
        "2": 'ahmad',
        "3": 'osama Reem',
        "4": 'osama',
        })

    result = model.search_adjusted("Osama AND Ahmad AND Reem", return_weights=True)

    if logging: print(result)

    correct = True
    correct &= (len(result) == 4)
    if not correct:
      return False
    correct &= (result[0] == ('1', perform_AND(2, 1, 1, 1)))
    correct &= (result[1] == ('3', perform_AND(2, 1, 1, 0)))
    correct &= (result[2] == ('2', perform_AND(2, 1, 0, 0)))
    correct &= (result[3] == ('4', perform_AND(2, 1, 0, 0)))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_3(logging=False):
  try:
    if logging: print("[Normal AND operator between four operands]")

    model = ExtendedBoolModel({
        "1": 'Osama ahmad Reem Ali',
        "2": 'ahmad osama ali',
        "3": 'osama Reem',
        "4": 'osama',
        })

    result = model.search_adjusted("Osama AND Ahmad AND Reem AND ali", return_weights=True)

    if logging: print(result)

    correct = True
    correct &= (len(result) == 4)
    if not correct:
      return False
    correct &= (result[0] == ('1', perform_AND(2, 1, 1, 1, 1)))
    correct &= (result[1] == ('2', perform_AND(2, 1, 1, 1, 0)))
    correct &= (result[2] == ('3', perform_AND(2, 1, 1, 0, 0)))
    correct &= (result[3] == ('4', perform_AND(2, 1, 0, 0, 0)))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_4(logging=False):
  try:
    if logging: print("[Normal OR operator between two operands]")

    model = ExtendedBoolModel({
        "1": 'Osama ahmad',
        "2": 'ahmad',
        "3": 'osama'
        })

    result = model.search_adjusted("Osama OR Ahmad", return_weights=True)

    if logging: print(result)

    correct = True
    correct &= (len(result) == 3)
    if not correct:
      return False
    correct &= (result[0] == ('1', perform_OR(2, 1, 1)))
    correct &= (result[1] == ('2', perform_OR(2, 1, 0)))
    correct &= (result[2] == ('3', perform_OR(2, 1, 0)))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_5(logging=False):
  try:
    if logging: print("[Normal OR operator between three operands]")

    model = ExtendedBoolModel({
      "1": 'Osama ahmad Reem',
      "2": 'ahmad',
      "3": 'osama Reem',
      "4": 'osama',
      })

    result = model.search_adjusted("Osama OR Ahmad OR Reem", return_weights=True)

    if logging: print(result)

    correct = True
    correct &= (len(result) == 4)
    if not correct:
      return False
    correct &= (result[0] == ('1', perform_OR(2, 1, 1, 1)))
    correct &= (result[1] == ('3', perform_OR(2, 1, 1, 0)))
    correct &= (result[2] == ('2', perform_OR(2, 1, 0, 0)))
    correct &= (result[3] == ('4', perform_OR(2, 1, 0, 0)))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_6(logging=False):
  try:
    if logging: print("[Normal OR operator between four operands]")

    model = ExtendedBoolModel({
        "1": 'Osama ahmad Reem Ali',
        "2": 'ahmad osama ali',
        "3": 'osama Reem',
        "4": 'osama',
        })

    result = model.search_adjusted("Osama OR Ahmad OR Reem OR ali", return_weights=True)

    if logging: print(result)

    correct = True
    correct &= (len(result) == 4)
    if not correct:
      return False
    correct &= (result[0] == ('1', perform_OR(2, 1, 1, 1, 1)))
    correct &= (result[1] == ('2', perform_OR(2, 1, 1, 1, 0)))
    correct &= (result[2] == ('3', perform_OR(2, 1, 1, 0, 0)))
    correct &= (result[3] == ('4', perform_OR(2, 1, 0, 0, 0)))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_7(logging=False):
  try:
    if logging: print("[Only one word]")

    model = ExtendedBoolModel({
        "1": 'Osama ahmad Reem Ali',
        "2": 'ahmad osama ali',
        "3": 'osama Reem',
        "4": 'osama',
        })

    result = model.search_adjusted("Osama", return_weights=True)

    if logging: print("results: ", result)

    correct = True
    correct &= (len(result) == 4)
    if not correct:
      return False
    correct &= (result[0][1] == 1)
    correct &= (result[1][1] == 1)
    correct &= (result[2][1] == 1)
    correct &= (result[3][1] == 1)

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_8(logging=False):
  try:
    if logging: print("[Only negated one word]")

    model = ExtendedBoolModel({
        "1": 'Osama ahmad Reem Ali',
        "2": 'ahmad ali',
        "3": 'Reem',
        "4": 'osama',
        })

    result = model.search_adjusted("NOT Osama", return_weights=True)

    if logging: print(result)

    correct = True
    correct &= (len(result) == 2)
    if not correct:
      return False

    correct &= (result[0][1] ==  1)
    correct &= (result[1][1] ==  1)

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_9(logging=False):
  try:
    if logging: print("[Three operands. AND first then OR]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali',
        "2": 'osama ali',
        "3": 'Reem',
        "4": 'osama',
        "5": 'ali'
        })

    result = model.search_adjusted("Osama AND ali OR Reem", return_weights=True)

    if logging: print(result)

    correct = True
    correct &= (len(result) == 5)
    if not correct:
      return False
    correct &= (result[0] == ('1', perform_AND(2, 1, perform_OR(2, 1, 1))))
    correct &= (result[1] == ('2', perform_AND(2, 1, perform_OR(2, 1, 0))))
    correct &= (result[2] == ('4', perform_AND(2, 1, perform_OR(2, 0, 0))))
    correct &= (result[3] == ('3', perform_AND(2, 0, perform_OR(2, 0, 1))))
    correct &= (result[4] == ('5', perform_AND(2, 0, perform_OR(2, 1, 0))))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_10(logging=False):
  try:
    if logging: print("[Three operands. OR first then AND]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali',
        "2": 'osama ali',
        "3": 'Reem',
        "4": 'osama',
        "5": 'ali'
        })

    result = model.search_adjusted("Osama OR ali AND Reem", return_weights=True)

    if logging: print(result)

    correct = True
    correct &= (len(result) == 5)
    if not correct:
      return False
    correct &= (result[0] == ('1', perform_OR(2, 1, perform_AND(2, 1, 1))))
    correct &= (result[1] == ('2', perform_OR(2, 1, perform_AND(2, 1, 0))))
    correct &= (result[2] == ('4', perform_OR(2, 1, perform_AND(2, 0, 0))))
    correct &= (result[3] == ('3', perform_OR(2, 0, perform_AND(2, 0, 1))))
    correct &= (result[4] == ('5', perform_OR(2, 0, perform_AND(2, 1, 0))))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_11(logging=False):
  try:
    if logging: print("[Four operands. Two OR first then AND]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'ahmad',
        })

    result = model.search_adjusted("Osama OR ali OR Reem AND ahmad", return_weights=True)

    if logging: print(result)

    correct = True
    correct &= (len(result) == 7)
    if not correct:
      return False
    correct &= (result[0][1] == perform_OR(2, 1, 1, perform_AND(2, 1, 1)))
    correct &= (result[1][1] == perform_OR(2, 1, 1, perform_AND(2, 0, 1)))
    correct &= (result[2][1] == perform_OR(2, 1, 1, perform_AND(2, 0, 0)))
    correct &= (result[3][1] == perform_OR(2, 1, 0, perform_AND(2, 1, 0)))
    correct &= (result[4][1] == perform_OR(2, 0, 0, perform_AND(2, 1, 1)))
    correct &= (result[5][1] == perform_OR(2, 0, 1, perform_AND(2, 0, 0)))
    correct &= (result[6][1] == perform_OR(2, 0, 0, perform_AND(2, 1, 0)))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_12(logging=False):
  try:
    if logging: print("[Four operands. Two AND first then OR]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'ahmad',
        })

    result = model.search_adjusted("Osama AND ali AND Reem OR ahmad", return_weights=True)

    if logging: print(result)

    # print("expected: ", [
    #     perform_AND(2, 1, 1, perform_OR(2, 1, 1)),
    #     perform_AND(2, 1, 1, perform_OR(2, 0, 1)),
    #     perform_AND(2, 1, 1, perform_OR(2, 0, 0)),
    #     perform_AND(2, 1, 0, perform_OR(2, 1, 0)),
    #     perform_AND(2, 0, 0, perform_OR(2, 1, 1)),
    #     perform_AND(2, 0, 1, perform_OR(2, 0, 0)),
    #     perform_AND(2, 0, 0, perform_OR(2, 1, 0)),
    # ])

    correct = True
    correct &= (len(result) == 7)
    if not correct:
      return False
    correct &= (result[0][1] == perform_AND(2, 1, 1, perform_OR(2, 1, 1)))
    correct &= (result[1][1] == perform_AND(2, 1, 1, perform_OR(2, 0, 1)))
    correct &= (result[2][1] == perform_AND(2, 1, 1, perform_OR(2, 0, 0)))
    correct &= (result[3][1] == perform_AND(2, 1, 0, perform_OR(2, 1, 0)))
    correct &= (result[4][1] == perform_AND(2, 0, 0, perform_OR(2, 1, 1)))
    correct &= (result[5][1] == perform_AND(2, 0, 1, perform_OR(2, 0, 0)))
    correct &= (result[6][1] == perform_AND(2, 0, 0, perform_OR(2, 1, 0)))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_13(logging=False):
  try:
    if logging: print("[Four operands. AND first then OR then AND]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'ahmad',
        })

    result = model.search_adjusted("Osama AND ali OR Reem AND ahmad", return_weights=True)

    if logging: print(result)

    # print("expected: ", [
    #     perform_AND(2, 1, perform_OR(2, 1, perform_AND(2, 1, 1))),
    #     perform_AND(2, 1, perform_OR(2, 1, perform_AND(2, 0, 1))),
    #     perform_AND(2, 1, perform_OR(2, 1, perform_AND(2, 0, 0))),
    #     perform_AND(2, 1, perform_OR(2, 0, perform_AND(2, 1, 0))),
    #     perform_AND(2, 0, perform_OR(2, 0, perform_AND(2, 1, 1))),
    #     perform_AND(2, 0, perform_OR(2, 1, perform_AND(2, 0, 0))),
    #     perform_AND(2, 0, perform_OR(2, 0, perform_AND(2, 1, 0))),
    # ])

    correct = True
    correct &= (len(result) == 7)
    if not correct:
      return False
    correct &= (result[0][1] == perform_AND(2, 1, perform_OR(2, 1, perform_AND(2, 1, 1))))
    correct &= (result[1][1] == perform_AND(2, 1, perform_OR(2, 1, perform_AND(2, 0, 1))))
    correct &= (result[2][1] == perform_AND(2, 1, perform_OR(2, 1, perform_AND(2, 0, 0))))
    correct &= (result[3][1] == perform_AND(2, 1, perform_OR(2, 0, perform_AND(2, 1, 0))))
    correct &= (result[4][1] == perform_AND(2, 0, perform_OR(2, 0, perform_AND(2, 1, 1))))
    correct &= (result[5][1] == perform_AND(2, 0, perform_OR(2, 1, perform_AND(2, 0, 0))))
    correct &= (result[6][1] == perform_AND(2, 0, perform_OR(2, 0, perform_AND(2, 1, 0))))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_14(logging=False):
  try:
    if logging: print("[Four operands. OR first then AND then OR]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'ahmad',
        })

    result = model.search_adjusted("Osama OR ali AND Reem OR ahmad", return_weights=True)

    if logging: print(result)

    # print("expected: ", [
    #     perform_OR(2, 1, perform_AND(2, 1, perform_OR(2, 1, 1))),
    #     perform_OR(2, 1, perform_AND(2, 1, perform_OR(2, 0, 1))),
    #     perform_OR(2, 1, perform_AND(2, 1, perform_OR(2, 0, 0))),
    #     perform_OR(2, 1, perform_AND(2, 0, perform_OR(2, 1, 0))),
    #     perform_OR(2, 0, perform_AND(2, 0, perform_OR(2, 1, 1))),
    #     perform_OR(2, 0, perform_AND(2, 1, perform_OR(2, 0, 0))),
    #     perform_OR(2, 0, perform_AND(2, 0, perform_OR(2, 1, 0))),
    # ])

    correct = True
    correct &= (len(result) == 7)
    if not correct:
      return False
    correct &= (result[0][1] == perform_OR(2, 1, perform_AND(2, 1, perform_OR(2, 1, 1))))
    correct &= (result[1][1] == perform_OR(2, 1, perform_AND(2, 1, perform_OR(2, 0, 1))))
    correct &= (result[2][1] == perform_OR(2, 1, perform_AND(2, 1, perform_OR(2, 0, 0))))
    correct &= (result[3][1] == perform_OR(2, 1, perform_AND(2, 0, perform_OR(2, 1, 0))))
    correct &= (result[4][1] == perform_OR(2, 0, perform_AND(2, 0, perform_OR(2, 1, 1))))
    correct &= (result[5][1] == perform_OR(2, 0, perform_AND(2, 1, perform_OR(2, 0, 0))))
    correct &= (result[6][1] == perform_OR(2, 0, perform_AND(2, 0, perform_OR(2, 1, 0))))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_15(logging=False):
  try:
    if logging: print("[Four operands. OR first then AND then OR]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'ahmad',
        })

    result = model.search_adjusted("Osama OR ali AND Reem OR ahmad", return_weights=True)

    if logging: print(result)

    # print("expected: ", [
    #     perform_OR(2, 1, perform_AND(2, 1, perform_OR(2, 1, 1))),
    #     perform_OR(2, 1, perform_AND(2, 1, perform_OR(2, 0, 1))),
    #     perform_OR(2, 1, perform_AND(2, 1, perform_OR(2, 0, 0))),
    #     perform_OR(2, 1, perform_AND(2, 0, perform_OR(2, 1, 0))),
    #     perform_OR(2, 0, perform_AND(2, 0, perform_OR(2, 1, 1))),
    #     perform_OR(2, 0, perform_AND(2, 1, perform_OR(2, 0, 0))),
    #     perform_OR(2, 0, perform_AND(2, 0, perform_OR(2, 1, 0))),
    # ])

    correct = True
    correct &= (len(result) == 7)
    if not correct:
      return False
    correct &= (result[0][1] == perform_OR(2, 1, perform_AND(2, 1, perform_OR(2, 1, 1))))
    correct &= (result[1][1] == perform_OR(2, 1, perform_AND(2, 1, perform_OR(2, 0, 1))))
    correct &= (result[2][1] == perform_OR(2, 1, perform_AND(2, 1, perform_OR(2, 0, 0))))
    correct &= (result[3][1] == perform_OR(2, 1, perform_AND(2, 0, perform_OR(2, 1, 0))))
    correct &= (result[4][1] == perform_OR(2, 0, perform_AND(2, 0, perform_OR(2, 1, 1))))
    correct &= (result[5][1] == perform_OR(2, 0, perform_AND(2, 1, perform_OR(2, 0, 0))))
    correct &= (result[6][1] == perform_OR(2, 0, perform_AND(2, 0, perform_OR(2, 1, 0))))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_16(logging=False):
  try:
    if logging: print("[Four operands. OR first then two AND]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'ahmad',
        })

    result = model.search_adjusted("Osama OR ali AND Reem AND ahmad", return_weights=True)

    if logging: print(result)

    # print("expected: ", [
    #     perform_OR(2, 1, perform_AND(2, 1, 1, 1)),
    #     perform_OR(2, 1, perform_AND(2, 1, 0, 1)),
    #     perform_OR(2, 1, perform_AND(2, 1, 0, 0)),
    #     perform_OR(2, 1, perform_AND(2, 0, 1, 0)),
    #     perform_OR(2, 0, perform_AND(2, 0, 1, 1)),
    #     perform_OR(2, 0, perform_AND(2, 1, 0, 0)),
    #     perform_OR(2, 0, perform_AND(2, 0, 1, 0)),
    # ])

    correct = True
    correct &= (len(result) == 7)
    if not correct:
      return False
    correct &= (result[0][1] == perform_OR(2, 1, perform_AND(2, 1, 1, 1)))
    correct &= (result[1][1] == perform_OR(2, 1, perform_AND(2, 1, 0, 1)))
    correct &= (result[2][1] == perform_OR(2, 1, perform_AND(2, 1, 0, 0)))
    correct &= (result[3][1] == perform_OR(2, 1, perform_AND(2, 0, 1, 0)))
    correct &= (result[4][1] == perform_OR(2, 0, perform_AND(2, 0, 1, 1)))
    correct &= (result[5][1] == perform_OR(2, 0, perform_AND(2, 1, 0, 0)))
    correct &= (result[6][1] == perform_OR(2, 0, perform_AND(2, 0, 1, 0)))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_17(logging=False):
  try:
    if logging: print("[Four operands. AND first then two OR]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'ahmad',
        })

    result = model.search_adjusted("Osama AND ali OR Reem OR ahmad", return_weights=True)

    if logging: print(result)

    # print("expected: ", [
    #     perform_AND(2, 1, perform_OR(2, 1, 1, 1)),
    #     perform_AND(2, 1, perform_OR(2, 1, 0, 1)),
    #     perform_AND(2, 1, perform_OR(2, 1, 0, 0)),
    #     perform_AND(2, 1, perform_OR(2, 0, 1, 0)),
    #     perform_AND(2, 0, perform_OR(2, 0, 1, 1)),
    #     perform_AND(2, 0, perform_OR(2, 1, 0, 0)),
    #     perform_AND(2, 0, perform_OR(2, 0, 1, 0)),
    # ])

    correct = True
    correct &= (len(result) == 7)
    if not correct:
      return False
    correct &= (result[0][1] == perform_AND(2, 1, perform_OR(2, 1, 1, 1)))
    correct &= (result[1][1] == perform_AND(2, 1, perform_OR(2, 1, 0, 1)))
    correct &= (result[2][1] == perform_AND(2, 1, perform_OR(2, 1, 0, 0)))
    correct &= (result[3][1] == perform_AND(2, 1, perform_OR(2, 0, 1, 0)))
    correct &= (result[4][1] == perform_AND(2, 0, perform_OR(2, 0, 1, 1)))
    correct &= (result[5][1] == perform_AND(2, 0, perform_OR(2, 1, 0, 0)))
    correct &= (result[6][1] == perform_AND(2, 0, perform_OR(2, 0, 1, 0)))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_18(logging=False):
  try:
    if logging: print("[Two operands. AND operator. One of them is negated]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'osama',
        })

    result = model.search_adjusted("Osama AND NOT Ali", return_weights=True)

    if logging: print(result)

    correct = True
    correct &= (len(result) == 6)
    if not correct:
      return False
    correct &= (result[0][1] == perform_AND(2, 1, perform_NOT(0)))
    correct &= (result[1][1] == perform_AND(2, 1, perform_NOT(0)))
    correct &= (result[2][1] == perform_AND(2, 1, perform_NOT(1)))

    correct &= (result[3][1] == perform_AND(2, 1, perform_NOT(1)))
    correct &= (result[4][1] == perform_AND(2, 0, perform_NOT(0)))
    correct &= (result[5][1] == perform_AND(2, 1, perform_NOT(1)))

    # Osama is not existed but ali is. This won't exist in the result
    # correct &= (result[5][1] == perform_AND(2, 0, perform_NOT(1)))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_19(logging=False):
  try:
    if logging: print("[Two operands. OR operator. One of them is negated]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'osama',
        })

    result = model.search_adjusted("Osama OR NOT Ali", return_weights=True)

    if logging: print(result)

    correct = True
    correct &= (len(result) == 6)
    if not correct:
      return False
    correct &= (result[0][1] == perform_OR(2, 1, perform_NOT(0)))
    correct &= (result[1][1] == perform_OR(2, 1, perform_NOT(0)))
    correct &= (result[2][1] == perform_OR(2, 1, perform_NOT(1)))

    correct &= (result[3][1] == perform_OR(2, 1, perform_NOT(1)))
    correct &= (result[4][1] == perform_OR(2, 0, perform_NOT(0)))
    correct &= (result[5][1] == perform_OR(2, 1, perform_NOT(1)))

    # Osama is not existed but ali is. This won't exist in the result
    # correct &= (result[5][1] == perform_AND(2, 0, perform_NOT(1)))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_20(logging=False):
  try:
    if logging: print("[Two operands. AND operator. Both are negated]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'osama',
        })

    result = model.search_adjusted("NOT Osama AND NOT Ali", return_weights=True)

    if logging: print(result)

    # print("Expected: ", [
        # perform_AND(2, perform_NOT(0), perform_NOT(0)),
        # perform_AND(2, perform_NOT(1), perform_NOT(0)),
        # perform_AND(2, perform_NOT(0), perform_NOT(1)),
        # perform_AND(2, perform_NOT(1), perform_NOT(0)),
    # ])

    correct = True
    correct &= (len(result) == 4)
    if not correct:
      return False
    correct &= (result[0][1] == perform_AND(2, perform_NOT(0), perform_NOT(0)))
    correct &= (result[1][1] == perform_AND(2, perform_NOT(1), perform_NOT(0)))
    correct &= (result[2][1] == perform_AND(2, perform_NOT(0), perform_NOT(1)))
    correct &= (result[3][1] == perform_AND(2, perform_NOT(1), perform_NOT(0)))
    # correct &= (result[2][1] == perform_OR(2, 1, perform_NOT(1)))

    # correct &= (result[3][1] == perform_OR(2, 1, perform_NOT(1)))
    # correct &= (result[4][1] == perform_OR(2, 0, perform_NOT(0)))
    # correct &= (result[5][1] == perform_OR(2, 1, perform_NOT(1)))

    # Osama is not existed but ali is. This won't exist in the result

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_21(logging=False):
  try:
    if logging: print("[Two operands. OR operator. Both are negated]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'osama',
        })

    result = model.search_adjusted("NOT Osama OR NOT Ali", return_weights=True)

    if logging: print(result)

    # print("Expected: ", [
    #     perform_OR(2, perform_NOT(0), perform_NOT(0)),
    #     perform_OR(2, perform_NOT(1), perform_NOT(0)),
    #     perform_OR(2, perform_NOT(0), perform_NOT(1)),
    #     perform_OR(2, perform_NOT(1), perform_NOT(0)),
    # ])

    correct = True
    correct &= (len(result) == 4)
    if not correct:
      return False
    correct &= (result[0][1] == perform_OR(2, perform_NOT(0), perform_NOT(0)))
    correct &= (result[1][1] == perform_OR(2, perform_NOT(1), perform_NOT(0)))
    correct &= (result[2][1] == perform_OR(2, perform_NOT(0), perform_NOT(1)))
    correct &= (result[3][1] == perform_OR(2, perform_NOT(1), perform_NOT(0)))
    # correct &= (result[2][1] == perform_OR(2, 1, perform_NOT(1)))

    # correct &= (result[3][1] == perform_OR(2, 1, perform_NOT(1)))
    # correct &= (result[4][1] == perform_OR(2, 0, perform_NOT(0)))
    # correct &= (result[5][1] == perform_OR(2, 1, perform_NOT(1)))

    # Osama is not existed but ali is. This won't exist in the result

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_22(logging=False):
  try:
    if logging: print("[One operand but between parentheses]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'osama',
        })

    result = model.search_adjusted("(Osama)", return_weights=True)

    if logging: print(result)

    correct = True
    correct &= (len(result) == 5)
    if not correct:
      return False
    correct &= (result[0][1] == 1)
    correct &= (result[1][1] == 1)
    correct &= (result[2][1] == 1)
    correct &= (result[3][1] == 1)
    correct &= (result[4][1] == 1)

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_23(logging=False):
  try:
    if logging: print("[(Operand OR Operand) AND Operand]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'osama',
        })

    result = model.search_adjusted("(Ahmad OR Reem) AND Osama", return_weights=True)

    if logging: print(result)
    # print("Expected: ", [
    #     perform_AND(2, perform_OR(2, 1, 1), 1),
    #     perform_AND(2, perform_OR(2, 1, 0), 1),
    #     perform_AND(2, perform_OR(2, 0, 1), 1),
    #     perform_AND(2, perform_OR(2, 1, 1), 0),
    #     perform_AND(2, perform_OR(2, 0, 0), 1),
    #     perform_AND(2, perform_OR(2, 0, 0), 1),
    # ])

    correct = True
    correct &= (len(result) == 6)
    if not correct:
      return False
    correct &= (result[0][1] == perform_AND(2, perform_OR(2, 1, 1), 1))
    correct &= (result[1][1] == perform_AND(2, perform_OR(2, 1, 0), 1))
    correct &= (result[2][1] == perform_AND(2, perform_OR(2, 0, 1), 1))
    correct &= (result[3][1] == perform_AND(2, perform_OR(2, 1, 1), 0))
    correct &= (result[4][1] == perform_AND(2, perform_OR(2, 0, 0), 1))
    correct &= (result[5][1] == perform_AND(2, perform_OR(2, 0, 0), 1))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_24(logging=False):
  try:
    if logging: print("[(Operand OR Operand) OR Operand]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'osama',
        })

    result = model.search_adjusted("(Ahmad OR Reem) OR Osama", return_weights=True)

    if logging: print(result)
    # print("Expected: ", [
    #     perform_OR(2, perform_OR(2, 1, 1), 1),
    #     perform_OR(2, perform_OR(2, 1, 0), 1),
    #     perform_OR(2, perform_OR(2, 0, 0), 1),
    #     perform_OR(2, perform_OR(2, 0, 0), 1),
    #     perform_OR(2, perform_OR(2, 0, 1), 1),
    #     perform_OR(2, perform_OR(2, 1, 1), 0),
    # ])

    correct = True
    correct &= (len(result) == 6)
    if not correct:
      return False

    # The parentheses is a concrete block it must be calcualted individually
    correct &= (result[0][1] == perform_OR(2, perform_OR(2, 1, 1), 1))
    correct &= (result[1][1] == perform_OR(2, perform_OR(2, 1, 0), 1))
    correct &= (result[2][1] == perform_OR(2, perform_OR(2, 0, 1), 1))
    correct &= (result[3][1] == perform_OR(2, perform_OR(2, 1, 1), 0))
    correct &= (result[4][1] == perform_OR(2, perform_OR(2, 0, 0), 1))
    correct &= (result[5][1] == perform_OR(2, perform_OR(2, 0, 0), 1))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_25(logging=False):
  try:
    if logging: print("[Operand AND NOT (Operand OR Operand)]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'osama',
        })

    result = model.search_adjusted("Osama AND NOT (Ahmad OR Reem)", return_weights=True)

    if logging: print(result)
    # print("Expected: ", [
    #     perform_AND(2, perform_NOT(perform_OR(2, 0, 0)), 1),
    #     perform_AND(2, perform_NOT(perform_OR(2, 0, 0)), 1),

    #     perform_AND(2, perform_NOT(perform_OR(2, 1, 0)), 1),
    #     perform_AND(2, perform_NOT(perform_OR(2, 0, 1)), 1),

    #     perform_AND(2, perform_NOT(perform_OR(2, 1, 1)), 1),
    #     perform_AND(2, perform_NOT(perform_OR(2, 0, 0)), 0),
    # ])

    correct = True
    correct &= (len(result) == 6)
    if not correct:
      return False

    # The parentheses is a concrete block it must be calcualted individually
    correct &= (result[0][1] == perform_AND(2, perform_NOT(perform_OR(2, 0, 0)), 1))
    correct &= (result[1][1] == perform_AND(2, perform_NOT(perform_OR(2, 0, 0)), 1))
    correct &= (result[2][1] == perform_AND(2, perform_NOT(perform_OR(2, 1, 0)), 1))
    correct &= (result[3][1] == perform_AND(2, perform_NOT(perform_OR(2, 0, 1)), 1))
    correct &= (result[4][1] == perform_AND(2, perform_NOT(perform_OR(2, 1, 1)), 1))
    correct &= (result[5][1] == perform_AND(2, perform_NOT(perform_OR(2, 0, 0)), 0))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_26(logging=False):
  try:
    if logging: print("[(Operand OR Operand)]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'osama',
        })

    result = model.search_adjusted("(Ahmad OR Reem)", return_weights=True)

    if logging: print(result)
    # print("Expected: ", [
    #     perform_OR(2, 1, 1),
    #     perform_OR(2, 1, 1),
    #     perform_OR(2, 1, 0),
    #     perform_OR(2, 0, 1),
    # ])

    correct = True
    correct &= (len(result) == 4)
    if not correct:
      return False

    # The parentheses is a concrete block it must be calcualted individually
    correct &= (result[0][1] == perform_OR(2, 1, 1))
    correct &= (result[1][1] == perform_OR(2, 1, 1))
    correct &= (result[2][1] == perform_OR(2, 1, 0))
    correct &= (result[3][1] == perform_OR(2, 0, 1))
    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_27(logging=False):
  try:
    if logging: print("[(Operand AND Operand Or Operand)]")


    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'ahmad',
        })

    result = model.search_adjusted("(Osama AND ali OR Reem OR ahmad)", return_weights=True)

    if logging: print(result)

    # print("expected: ", [
    #     perform_AND(2, 1, perform_OR(2, 1, 1, 1)),
    #     perform_AND(2, 1, perform_OR(2, 1, 0, 1)),
    #     perform_AND(2, 1, perform_OR(2, 1, 0, 0)),
    #     perform_AND(2, 1, perform_OR(2, 0, 1, 0)),
    #     perform_AND(2, 0, perform_OR(2, 0, 1, 1)),
    #     perform_AND(2, 0, perform_OR(2, 1, 0, 0)),
    #     perform_AND(2, 0, perform_OR(2, 0, 1, 0)),
    # ])

    correct = True
    correct &= (len(result) == 7)
    if not correct:
      return False
    correct &= (result[0][1] == perform_AND(2, 1, perform_OR(2, 1, 1, 1)))
    correct &= (result[1][1] == perform_AND(2, 1, perform_OR(2, 1, 0, 1)))
    correct &= (result[2][1] == perform_AND(2, 1, perform_OR(2, 1, 0, 0)))
    correct &= (result[3][1] == perform_AND(2, 1, perform_OR(2, 0, 1, 0)))
    correct &= (result[4][1] == perform_AND(2, 0, perform_OR(2, 0, 1, 1)))
    correct &= (result[5][1] == perform_AND(2, 0, perform_OR(2, 1, 0, 0)))
    correct &= (result[6][1] == perform_AND(2, 0, perform_OR(2, 0, 1, 0)))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_28(logging=False):
  try:
    if logging: print("[((Operand OR Operand) OR Operand)]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'osama',
        })

    result = model.search_adjusted("((Ahmad OR Reem) OR Osama)", return_weights=True)

    if logging: print(result)
    # print("Expected: ", [
    #     perform_OR(2, perform_OR(2, 1, 1), 1),
    #     perform_OR(2, perform_OR(2, 1, 0), 1),
    #     perform_OR(2, perform_OR(2, 0, 0), 1),
    #     perform_OR(2, perform_OR(2, 0, 0), 1),
    #     perform_OR(2, perform_OR(2, 0, 1), 1),
    #     perform_OR(2, perform_OR(2, 1, 1), 0),
    # ])

    correct = True
    correct &= (len(result) == 6)
    if not correct:
      return False

    # The parentheses is a concrete block it must be calcualted individually
    correct &= (result[0][1] == perform_OR(2, perform_OR(2, 1, 1), 1))
    correct &= (result[1][1] == perform_OR(2, perform_OR(2, 1, 0), 1))
    correct &= (result[2][1] == perform_OR(2, perform_OR(2, 0, 1), 1))
    correct &= (result[3][1] == perform_OR(2, perform_OR(2, 1, 1), 0))
    correct &= (result[4][1] == perform_OR(2, perform_OR(2, 0, 0), 1))
    correct &= (result[5][1] == perform_OR(2, perform_OR(2, 0, 0), 1))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_29(logging=False):
  try:
    if logging: print("[((Operand OR Operand))]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'osama',
        })

    result = model.search_adjusted("((Ahmad OR Reem))", return_weights=True)

    if logging: print(result)
    # print("Expected: ", [
    #     perform_OR(2, 1, 1),
    #     perform_OR(2, 1, 1),
    #     perform_OR(2, 1, 0),
    #     perform_OR(2, 0, 1),
    # ])

    correct = True
    correct &= (len(result) == 4)
    if not correct:
      return False

    # The parentheses is a concrete block it must be calcualted individually
    correct &= (result[0][1] == perform_OR(2, 1, 1))
    correct &= (result[1][1] == perform_OR(2, 1, 1))
    correct &= (result[2][1] == perform_OR(2, 1, 0))
    correct &= (result[3][1] == perform_OR(2, 0, 1))
    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_30(logging=False):
  try:
    if logging: print("[NOT (Operand OR Operand)]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'osama',
        })

    result = model.search_adjusted("NOT (Ahmad OR Reem)", return_weights=True)

    if logging: print(result)
    # print("Expected: ", [
    #     perform_NOT(perform_OR(2, 0, 0)),
    #     perform_NOT(perform_OR(2, 0, 0)),
    #     perform_NOT(perform_OR(2, 0, 0)),
    #     perform_NOT(perform_OR(2, 1, 0)),
    #     perform_NOT(perform_OR(2, 0, 1)),
    # ])

    correct = True
    correct &= (len(result) == 5)
    if not correct:
      return False

    # The parentheses is a concrete block it must be calcualted individually
    correct &= (result[0][1] == perform_NOT(perform_OR(2, 0, 0)))
    correct &= (result[1][1] == perform_NOT(perform_OR(2, 0, 0)))
    correct &= (result[2][1] == perform_NOT(perform_OR(2, 0, 0)))
    correct &= (result[3][1] == perform_NOT(perform_OR(2, 1, 0)))
    correct &= (result[3][1] == perform_NOT(perform_OR(2, 0, 1)))
    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_31(logging=False):
  try:
    if logging: print("[Operand AND Operand AND Operand AND Operand]")

    model = ExtendedBoolModel({
        "1": 'Osama Reem Ali ahmad',
        "2": 'osama ali ahmad',
        "3": 'Reem osama',
        "4": 'reem ahmad',
        "5": 'ali osama',
        "6": 'ali',
        "7": 'osama',
        "8": "Don't Match okay ?"
        })


    result = model.search_adjusted("Osama AND Ali AND Reem AND Ahmad", return_weights=True)

    if logging: print(result)
    # print("Expected: ", [
    #     perform_AND(2, 1, 1, 1, 1),
    #     perform_AND(2, 1, 1, 0, 1),
    #     perform_AND(2, 1, 0, 1, 0),
    #     perform_AND(2, 0, 0, 1, 1),
    #     perform_AND(2, 1, 1, 0, 0),
    #     perform_AND(2, 0, 1, 0, 0),
    #     perform_AND(2, 1, 0, 0, 0),
    # ])

    correct = True
    correct &= (len(result) == 7)
    if not correct:
      return False

    # The parentheses is a concrete block it must be calcualted individually
    correct &= (result[0][1] == perform_AND(2, 1, 1, 1, 1))
    correct &= (result[1][1] == perform_AND(2, 1, 1, 0, 1))
    correct &= (result[2][1] == perform_AND(2, 1, 0, 1, 0))
    correct &= (result[3][1] == perform_AND(2, 0, 0, 1, 1))
    correct &= (result[4][1] == perform_AND(2, 1, 1, 0, 0))
    correct &= (result[5][1] == perform_AND(2, 0, 1, 0, 0))
    correct &= (result[6][1] == perform_AND(2, 1, 0, 0, 0))
    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_32(logging=False):
  try:
    # Take a deep breath here :)
    if logging: print("[(Operand AND Operand) AND Operand AND Operand AND Operand AND Operand]")

    model = ExtendedBoolModel({
        "1": 'moumin emad Osama Reem Ali ahmad',
        "2": 'Emad osama ali ahmad',
        "3": 'Moumin Reem osama',
        "4": 'reem ahmad',
        "5": 'Emad ali osama',
        "6": 'ali',
        "7": 'osama',
        "8": 'Emad',
        "9": "Don't Match okay ?"
        })


    result = model.search_adjusted("(Moumin AND Emad) AND Osama AND Ali AND Reem AND Ahmad", return_weights=True)

    if logging: print(result, "\n", "Length is: ", len(result))
    # print("Expected: ", [
    #     f'1: {perform_AND(2, perform_AND(2, 1, 1), 1, 1, 1, 1)}',
    #     f'2: {perform_AND(2, perform_AND(2, 0, 1), 1, 1, 0, 1)}',
    #     f'3: {perform_AND(2, perform_AND(2, 1, 0), 1, 0, 1, 0)}',
    #     f'4: {perform_AND(2, perform_AND(2, 0, 0), 0, 0, 1, 1)}',
    #     f'5: {perform_AND(2, perform_AND(2, 0, 1), 1, 1, 0, 0)}',
    #     f'6: {perform_AND(2, perform_AND(2, 0, 0), 0, 1, 0, 0)}',
    #     f'7: {perform_AND(2, perform_AND(2, 0, 0), 1, 0, 0, 0)}',
    #     f'8: {perform_AND(2, perform_AND(2, 0, 1), 0, 0, 0, 0)}',
    # ])

    correct = True
    correct &= (len(result) == 8)
    if not correct:
      return False

    # The parentheses is a concrete block it must be calcualted individually
    correct &= (result[0][1] == perform_AND(2, perform_AND(2, 1, 1), 1, 1, 1, 1))
    correct &= (result[1][1] == perform_AND(2, perform_AND(2, 0, 1), 1, 1, 0, 1))
    correct &= (result[2][1] == perform_AND(2, perform_AND(2, 1, 0), 1, 0, 1, 0))
    correct &= (result[3][1] == perform_AND(2, perform_AND(2, 0, 1), 1, 1, 0, 0))
    correct &= (result[4][1] == perform_AND(2, perform_AND(2, 0, 0), 0, 0, 1, 1))
    correct &= (result[5][1] == perform_AND(2, perform_AND(2, 0, 0), 0, 1, 0, 0))
    correct &= (result[6][1] == perform_AND(2, perform_AND(2, 0, 0), 1, 0, 0, 0))
    correct &= (result[7][1] == perform_AND(2, perform_AND(2, 0, 1), 0, 0, 0, 0))
    return correct
  except Exception as e:
    if logging: print(e)
    return False


def test_case_33(logging=False):
  try:
    # And here too take a deep breath :)
    if logging: print("[((Operand AND Operand) AND (Operand AND Operand AND Operand AND Operand))]")

    model = ExtendedBoolModel({
        "1": 'moumin emad Osama Reem Ali ahmad',
        "2": 'Emad osama ali ahmad',
        "3": 'Moumin Reem osama',
        "4": 'reem ahmad',
        "5": 'emad ali osama',
        "6": 'ali',
        "7": 'osama',
        "8": 'emad',
        "9": "Don't Match okay ?"
    })

    result = model.search_adjusted("((Moumin AND Emad) AND (Osama AND Ali AND Reem AND Ahmad))", return_weights=True)

    if logging: print(result)

    # print("Expected: ", [
    #     f'1: {perform_AND(2, perform_AND(2, 1, 1), perform_AND(2, 1, 1, 1, 1))}',
    #     f'2: {perform_AND(2, perform_AND(2, 0, 1), perform_AND(2, 1, 1, 0, 1))}',
    #     f'3: {perform_AND(2, perform_AND(2, 1, 0), perform_AND(2, 1, 0, 1, 0))}',
    #     f'5: {perform_AND(2, perform_AND(2, 0, 1), perform_AND(2, 1, 1, 0, 0))}',
    #     f'4: {perform_AND(2, perform_AND(2, 0, 0), perform_AND(2, 0, 0, 1, 1))}',
    #     f'8: {perform_AND(2, perform_AND(2, 0, 1), perform_AND(2, 0, 0, 0, 0))}',
    #     f'6: {perform_AND(2, perform_AND(2, 0, 0), perform_AND(2, 0, 1, 0, 0))}',
    #     f'7: {perform_AND(2, perform_AND(2, 0, 0), perform_AND(2, 1, 0, 0, 0))}',
    # ])

    correct = True
    correct &= (len(result) == 8)

    if not correct:
        return False

    # The parentheses are concrete blocks and must be calculated individually.
    correct &= (result[0][1] == perform_AND(2, perform_AND(2, 1, 1), perform_AND(2, 1, 1, 1, 1)))
    correct &= (result[1][1] == perform_AND(2, perform_AND(2, 0, 1), perform_AND(2, 1, 1, 0, 1)))
    correct &= (result[2][1] == perform_AND(2, perform_AND(2, 1, 0), perform_AND(2, 1, 0, 1, 0)))
    correct &= (result[3][1] == perform_AND(2, perform_AND(2, 0, 1), perform_AND(2, 1, 1, 0, 0)))
    correct &= (result[4][1] == perform_AND(2, perform_AND(2, 0, 0), perform_AND(2, 0, 0, 1, 1)))
    correct &= (result[5][1] == perform_AND(2, perform_AND(2, 0, 1), perform_AND(2, 0, 0, 0, 0)))
    correct &= (result[6][1] == perform_AND(2, perform_AND(2, 0, 0), perform_AND(2, 0, 1, 0, 0)))
    correct &= (result[7][1] == perform_AND(2, perform_AND(2, 0, 0), perform_AND(2, 1, 0, 0, 0)))

    return correct
  except Exception as e:
    if logging: print(e)
    return False


if __name__ == '__main__':
  test_cases = [
    test_case_1(),
    test_case_2(),
    test_case_3(),
    test_case_4(),
    test_case_5(),
    test_case_6(),
    test_case_7(),
    test_case_8(),
    test_case_9(),
    test_case_10(),
    test_case_11(),
    test_case_12(),
    test_case_13(),
    test_case_14(),
    test_case_15(),
    test_case_16(),
    test_case_17(),
    test_case_18(),
    test_case_19(),
    test_case_20(),
    test_case_21(),
    test_case_22(),
    test_case_23(),
    test_case_24(),
    test_case_25(),
    test_case_26(),
    test_case_27(),
    test_case_28(),
    test_case_29(),
    test_case_30(),
    test_case_31(),
    test_case_32(),
    test_case_33(),
  ]

  correct_counts = 0
  wrong_counts = 0

  wrong_cases = []

  for i in range(len(test_cases)):
    if test_cases[i]:
      correct_counts += 1
    else:
      wrong_cases.append(i+1)
      wrong_counts += 1

  print(f"Successfull test cases count: {correct_counts}")
  print(f"Wrong test cases count: {wrong_counts}")
  print(f"Wrong test cases are {wrong_cases}")
