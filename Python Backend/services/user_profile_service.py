from schemas.chat_schema import NeedsUserDataResponse
from typing import Union
from core.settings import llm, course_collection, quiz_collection
from bson import ObjectId


def check_needs_user_data(user_input: str) -> Union[NeedsUserDataResponse, dict]:
    prompt = f"""
    You are an intelligent AI that decides whether a student's question requires access to their learning profile.

    ## Use Case
    Set `needs_user_data = True` when the query:
    - Mentions performance, quizzes, scores, strengths, weaknesses, or progress.
    - Asks for personalized feedback, analysis, next steps, recommendations.
    - Involves learning trajectory, past mistakes, or advice on what to study.
    - Uses phrases like "how am I doing", "my progress", "what should I focus on", etc.

    Otherwise, return `needs_user_data = False`.

    Only return pure JSON:
    {{
        "needs_user_data": true | false
    }}

    User Query:
    "{user_input}"
    """
    try:
        structured_llm = llm.with_structured_output(NeedsUserDataResponse)
        response = structured_llm.invoke(prompt)
        # print("model response is ::",response)
        return response
    except Exception as e:
        print(f"Model is not working fine: {e}")
        return NeedsUserDataResponse(needs_user_data=False)


def analyze_performance(quiz_results, topics_learned, user_query):
    system_prompt = """
            You are a highly intelligent educational analyst trained in learning science and student performance evaluation.

            Your task is to analyze a student's past quiz performance, learning history, and current question. Based on this, identify the student's strengths, weaknesses, learning intent, and how their current question relates to their course trajectory.

            ⚠️ Always respond in pure JSON. Do not include explanation or extra text.

            Use this format exactly:
            {
            "strengths": [list of topics or skills the user has mastered],
            "weaknesses": [list of concepts the user needs improvement on],
            "query_topic_relation": "related" | "new_topic",
            "user_intent": "clarification" | "deepening_understanding" | "application" | "exploration",
            "summary": "short summary (max 3 sentences) of student's current learning situation"
            }
    """
    # conversation_summary="\n".join([msg.content for msg in conversation_summary])
    user_prompt = f"""
        Total Quizzes Taken: {len(quiz_results)} (each out of 10)
        Quiz Results: {quiz_results}
        Topics Learned: {topics_learned}
        Current User Question: "{user_query}"

        Respond using the exact JSON structure.
    """
    actual_prompt = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    response = llm.chat.completions.create(
        model="meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo", messages=actual_prompt
    )
    model2_response = response.choices[0].message.content
    return model2_response


def DB_Data(user_id, session_id, chat_collect):
    try:
        user_id_obj = ObjectId(user_id) if isinstance(user_id, str) else user_id
    except Exception as e:
        print(f"Invalid user_id format: {e}")
        return {"results": [], "total_documents": 0}
    ## Quiz Data..
    quiz_cursor = quiz_collection.find({"user_id": user_id_obj})

    quiz_results = []
    for quiz in quiz_cursor:
        score = quiz.get("score", 0)
        quiz_results.append(score)

    ## course_collection...
    progress_cursor = course_collection.find_one({"user_id": user_id_obj})
    last_topics = (
        [
            topic_obj["topic_name"]
            for topic_obj in progress_cursor.get("topic_history", [])
        ]
        if progress_cursor.get("topic_history")
        else []
    )

    ## Last 5 Conversation with this particular session_id if available

    return quiz_results, last_topics
