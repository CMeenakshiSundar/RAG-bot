# ==========================================================
# BUILD FINAL ANSWER
# ==========================================================
def generate_final_answer(

    llm,

    question,

    nodes
):

    # ======================================================
    # EMPTY RESULT
    # ======================================================

    if not nodes:

        return (
            "No relevant information found."
        )
    
    # ======================================================
    # COMPRESS CONTEXT
    # ======================================================

    compressed_context = "\n\n".join([
        f"""
    CONTEXT {idx + 1}

    Department: {node.get("department", "Unknown")}
    Page: {node.get("page_number", "Unknown")}
    
    {node.get("text", "")[:700]}
    """

        for idx, node in enumerate(nodes[:3])
    ])

    # ======================================================
    # FINAL PROMPT
    # ======================================================

    final_prompt = f"""
You are an educational assistant.

Your job is to understand the retrieved information
and generate the best answer to the user's question.

Rules:
- Answer the exact question asked.
- Combine information from multiple contexts when needed.
- Explain concepts in your own words.
- Do not copy context verbatim.
- Give a direct answer first.
- Keep the response concise.
- If multiple contexts describe parts of the concept,
  synthesize them into one answer.


USER QUESTION:
{question}

DOCUMENT CONTEXT:
{compressed_context}

FINAL ANSWER:
"""

    # ======================================================
    # GENERATE RESPONSE
    # ======================================================
    print("\n===== QUESTION =====")
    print(question)
    print("\n====================\n")
    
    response = llm.generate(
        final_prompt
    )    
    response = " ".join(response.split())
    
    print("\n========== FINAL RESPONSE ==========\n")
    print(response)
    print("\n====================================\n")

    return response