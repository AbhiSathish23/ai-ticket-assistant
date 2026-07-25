from app.config import app, client, collection
from app.models import TicketRequest
from app.utils import get_embeddings
from app.tools import search_tickets


@app.get("/health")
def health():
    return {"status": "running", "tickets_in_db": collection.count()}

@app.post("/ask")
def ask(request : TicketRequest):
    query_embedding = get_embeddings(request.query)
    result = collection.query(
        query_embeddings=[query_embedding],
        n_results=3
    )

    similar_problem = result["documents"][0]
    past_solutions = result["metadatas"][0]
    list_of_past_solution = [item["solution"] for item in past_solutions]
    distance  = result["distances"][0]

    if distance[0] > 0.75 :
            return {
                "query": request.query,
                "similar_past_ticket": similar_problem,
                "past_solution": past_solutions,
                "ai_answer": "No relevant past ticket found"
            }

    context_text = ""
    for problem,solution in zip(similar_problem,list_of_past_solution):
        context_text += f"Problem : {problem} | solution : {solution}"

    prompt_gemini = f""" You are a helpful IT support assistant.
A similar past tickets were resolved with this information:
{context_text}
Now help with this new user query: {request.query}
Give a concise, helpful response based on the past solution above.
Give it point wise and Highlight the important words"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt_gemini
    )

    return {
        "query" : request.query,
        "similar_past_ticket" : similar_problem,
        "past_solution" : past_solutions,
        "ai_answer" : response.text
    }

@app.post("/add-ticket")
def addTicket(request :TicketRequest, solution : str ):
    new_id = str(collection.count())
    collection.add(
        ids=new_id,
        embeddings=[get_embeddings(request.query)],
        documents=[request.query],
        metadatas=[{"solution" : solution}]

    )
    return {"message" : "Ticket added!" , "id": new_id}


@app.post("/ask-agent")
def ask_agent(request : TicketRequest):

    instruction = """only answer using the tool's data, and clearly say when there's no answer"""
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=request.query,
        config=
        {"tools" : [search_tickets],
         "system_instruction" : instruction }
    )
    return {"AI answer" : response.text}
