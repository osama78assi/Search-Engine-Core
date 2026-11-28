# The model module must be loaded first (it defines WeightingMethods before it imports the tree)
from information_retrieval.models.extended_boolean import model  # noqa: F401
