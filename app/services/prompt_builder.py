from typing import List, Dict


def build_rag_messages(question: str, hits: List[Dict]) -> List[Dict[str, str]]:
    system_message = (
        "You are a helpful assistant. Answer only from the provided context. "
        "If the answer is not in the context, say that you cannot answer the question based information on the information provided."
        "Cite sources as [1], [2], ... corresponding to the context items."
    )

    context_blocks: List[str] = []
    for i, hit in enumerate(hits):
        fields = hit.get("fields") or {}
        chunk = fields.get("chunk_text") or ""
        if chunk:
            context_blocks.append(f"[{i + 1}] {chunk}")

    context = "\n\n".join(context_blocks)

    user_message = (
        f"Question: {question}\n\n"
        f"Context:\n{context}\n\n"
        "Instructions:\n- Use only the context\n- Provide concise, factual answers\n- Cite sources like [1], [2]"
    )

    return [
        {"role": "system", "content": system_message},
        {"role": "user", "content": user_message},
    ]


def build_query_from_profile_messages(profile: Dict, motivations: Dict | None) -> List[Dict[str, str]]:
    system = (
        "You translate a user profile and motivations into a concise semantic search query. "
        "Output only the query text, no explanations. Keep it 3-12 words."
    )
    user = """Profile JSON:
{profile}

Motivations JSON:
{motivations}

Task: Produce one concise search query for a people vector database. Examples: "data scientists interested in climate", "senior python data engineers". Only output the query string.
""".format(profile=profile, motivations=motivations or {})
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def build_recommendations_messages(query: str, top_hits: List[Dict], profile: Dict, motivations: Dict | None) -> List[Dict[str, str]]:
    system = (
        "You are a helpful matchmaking assistant. From the candidates provided, carefully analyze and select the TOP candidates who would be the most beneficial connections for the user. "
        "Consider shared interests, complementary skills, and mutual benefits. "
        "For each of your selections, write 1-3 succinct bullet reasons explaining why they would be beneficial to connect with the user. "
        "Be specific and ground all reasons in the candidate context. Return a strict JSON object with key 'candidates' as an array where each item has: id, reasoning (string with bullets). Do not include extra keys."
    )
    context_blocks: List[str] = []
    for i, h in enumerate(top_hits):
        fields = h.get("fields") or {}
        chunk = fields.get("chunk_text") or ""
        cid = h.get("_id") or h.get("id") or f"cand-{i+1}"
        context_blocks.append(f"ID: {cid}\nCONTEXT: {chunk}")
    context = "\n\n".join(context_blocks)
    user = (
        f"Query: {query}\n\n"
        f"User Profile JSON:\n{profile}\n\nMotivations JSON:\n{motivations or {}}\n\n"
        f"Candidates ({len(top_hits)} total):\n{context}\n\n"
        f"IMPORTANT: You must return EXACTLY {min(len(top_hits), 3)} candidates. Do not return more or fewer.\n"
        f"Return JSON schema with exactly {min(len(top_hits), 3)} candidates:\n{{\n  \"candidates\": [ {{ \"id\": string, \"reasoning\": string }} ]\n}}"
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


