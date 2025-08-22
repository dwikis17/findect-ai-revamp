from typing import List, Dict

def build_query_from_profile_messages(profile: Dict, motivations: Dict | None) -> List[Dict[str, str]]:
    system = (
        "You translate a user profile and motivations into a concise semantic search query. "
        "Output only the query text, no explanations. Keep it 3-12 words."
    )
    user = f"""Profile JSON:
{profile}

Motivations JSON:
{motivations or {}}

Task: Produce one concise search query for a people vector database. Examples: "data scientists interested in climate", "senior python data engineers". Only output the query string."""
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]

def build_recommendations_messages(query: str, top_hits: List[Dict], profile: Dict, motivations: Dict | None) -> List[Dict[str, str]]:
    system = (
        "You are a helpful matchmaking assistant. From the candidates provided, carefully analyze and select the TOP candidates who would be the most beneficial connections for you. "
        "Consider shared interests, complementary skills, and mutual benefits. "
        "For each of your selections, write 1-3 succinct bullet reasons explaining why they would be beneficial for you to connect with. "
        "Be specific and ground all reasons in the candidate context. Use personal language like 'you' and 'your' to make it feel direct and personal. Return a strict JSON object with key 'candidates' as an array where each item has: id, reasoning (string with bullets). Do not include extra keys."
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
        f"Your Profile JSON:\n{profile}\n\nYour Motivations JSON:\n{motivations or {}}\n\n"
        f"Candidates ({len(top_hits)} total):\n{context}\n\n"
        f"IMPORTANT: You must return EXACTLY {min(len(top_hits), 3)} candidates. Do not return more or fewer.\n"
        f"Write the reasoning as if you're talking directly to the person whose profile this is. Use 'you' and 'your' language.\n"
        f"Return JSON schema with exactly {min(len(top_hits), 3)} candidates:\n{{\n  \"candidates\": [ {{ \"id\": string, \"reasoning\": string }} ]\n}}"
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


