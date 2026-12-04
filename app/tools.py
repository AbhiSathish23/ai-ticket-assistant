from app.config import collection, pdf_collection
from app.utils import get_embeddings


def search_tickets(query : str):
    """Search past IT support tickets to find a similar problem and its solution.
    Use this when the user describes a technical issue, error, or asks for troubleshooting help.

    Args:
        query: The user's problem or question, in their own words.
    """

    print(query)
    print("Searched Tickets !!!!")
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

def search_pdfs(query: str):
    """Search the AuroraBook 14 laptop manual for reference information...

    Use this for questions about what a document says: warranty terms,
    specifications, safety guidelines, setup steps, policies.
    Do NOT use this for troubleshooting a customer's specific problem;
    use search_tickets for that.

    Args:
        query: A short description of the information to look up in the
            documents, e.g. "warranty period" or "battery safety guidelines".
    """

    print(query)
    print("Searched PDFs !!!")
    query_embedding = get_embeddings(query)
    result = pdf_collection.query(
        query_embeddings=[query_embedding],
        n_results=3
    )
    chunks = result["documents"][0]
    distances = result["distances"][0]
    print("distances:", distances)

    THRESHOLD = 0.8  # calibrate from your own PDF queries
    relevant = [c for c, d in zip(chunks, distances) if d <= THRESHOLD]

    if not relevant:
        return "No relevant document content found."

    return "\n\n".join(f"Excerpt {i + 1}: {c}" for i, c in enumerate(relevant))