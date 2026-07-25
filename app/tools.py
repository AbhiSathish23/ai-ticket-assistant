from app.config import collection
from app.utils import get_embeddings


def search_tickets(query : str):
    """Search past IT support tickets to find a similar problem and its solution.
    Use this when the user describes a technical issue, error, or asks for troubleshooting help.

    Args:
        query: The user's problem or question, in their own words.
    """

    print(query)
    query_embedding = get_embeddings(query)
    result = collection.query(
        query_embeddings= [query_embedding],
        n_results=3
    )
    similar_problem = result["documents"][0]
    solutions = result["metadatas"][0]
    list_of_solution = [items["solution"] for  items in solutions]
    distances = result["distances"][0]

    print([distances[0]])
    context = f"Query : {query}"
    if distances[0] > 0.75 :
        return "No relevant past ticket found"
    for problem,solution in zip(similar_problem,list_of_solution):
        context += f"Problem : {problem}, Solution : {solution}"
    return context
