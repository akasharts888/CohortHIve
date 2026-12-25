from core.settings import user_collection, chat_collection
from bson import ObjectId
from services.user_profile_service import (
    check_needs_user_data,
    analyze_performance,
    DB_Data,
)
import pyttsx3
import base64
import tempfile
from langchain_core.messages import HumanMessage
from core.settings import mongodbUri, react_agent, llm
from langchain_mongodb import MongoDBChatMessageHistory
from services.retrieval_service import retrieve_from_pinecone
from services.chat_service import extract_final_ai_content, messages_for

needs_data = ""


def ask(query: str, user_id: str, session_id: str, file_id_present: bool):
    user_cursor = user_collection.find_one({"_id": ObjectId(user_id)})
    user_name = user_cursor.get("username", "")
    course_name = user_cursor.get("course", "")

    needs_data = check_needs_user_data(query)
    if needs_data.needs_user_data:
        quiz_results, last_topics = DB_Data(user_id, session_id, chat_collection)
        analysis = analyze_performance(quiz_results, last_topics, query)
        profile_summary = f"""
            Learning Analysis:
            {analysis}
        """
    else:
        profile_summary = "No deep learning analysis required for this query."

    chat_history = MongoDBChatMessageHistory(
        session_id=session_id,
        connection_string=mongodbUri,
        database_name="autotutor",
        collection_name="chat_histories",
    )
    if file_id_present:
        relevant_docs = retrieve_from_pinecone(session_id, query)
    else:
        relevant_docs = []

    previous_messages = chat_history.messages
    history_text = "\n".join([msg.content for msg in previous_messages[-3:]])
    print("retreived docs are ::", relevant_docs)
    file_context = ""
    if relevant_docs:
        file_context = f"""
            📄 Relevant File Information (from uploaded file):
            {"".join([doc.page_content for doc in relevant_docs])}
        """
    user_query = f"""
        You are a personal tutor helping a student named {user_name} in the course "{course_name}".
        Your job is to answer the student's question with empathy, accuracy, and clarity.
    
        Student Profile:
        {profile_summary}
    
        Conversation history:
        {history_text}
    
        📄 Uploaded File Content:
        {file_context}  
    
        ⚡ INSTRUCTION:
        - Always prioritize information from the Uploaded File Content FIRST when answering.
        - If the answer cannot be fully found in the Uploaded File, then and ONLY then, carefully use your general knowledge or web search.
        - Be natural, thoughtful, and explain the reasoning as a wise human tutor would.
    
        Now, answer the student’s question based on the instructions above:
        "{query}"
    
        ⚠️ Reminder: Do NOT mention analysis, tools, models, or any process. Speak directly like a human tutor.
    """

    result_dict = react_agent.invoke({"messages": HumanMessage(user_query)})
    response = extract_final_ai_content(result_dict["messages"])
    chat_history.add_user_message(query)
    chat_history.add_ai_message(response)
    return {"response": response}


def ask_voice(query: str, user_id: str, session_id: str):
    user_cursor = user_collection.find_one({"_id": ObjectId(user_id)})
    user_name = user_cursor.get("username", "")
    course_name = user_cursor.get("course", "")

    needs_data = check_needs_user_data(query)

    if needs_data.needs_user_data:
        quiz_results, last_topics = DB_Data(user_id, session_id, chat_collection)
        analysis = analyze_performance(quiz_results, last_topics, query)
        profile_summary = f"""
            Learning Analysis:
            {analysis}
        """
    else:
        profile_summary = "No deep learning analysis required for this query."

    chat_history = MongoDBChatMessageHistory(
        session_id=session_id,
        connection_string=mongodbUri,
        database_name="autotutor",
        collection_name="chat_histories",
    )

    previous_messages = chat_history.messages
    history_text = "\n".join([msg.content for msg in previous_messages[-3:]])

    user_query = f"""
        You are a personal tutor helping a student named {user_name} in the course "{course_name}".
        Your job is to answer the student's question with empathy, accuracy, and clarity.
        Here is a profile of the student based on your internal memory:
        {profile_summary}
    
        Conversation history:
        {history_text}
    
        Now, using this background, answer the student’s current question:
        "{query}"
    
        ⚠️ Do NOT mention any analysis, tools, or models. Answer as if you’re the student's real tutor.
    """

    result_dict = react_agent.invoke({"messages": HumanMessage(user_query)})
    response_text = extract_final_ai_content(result_dict["messages"])

    chat_history.add_user_message(query)
    chat_history.add_ai_message(response_text)
    # Convert response text to voice using pyttsx3
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_audio:
        engine = pyttsx3.init()
        engine.save_to_file(response_text, temp_audio.name)
        engine.runAndWait()

    # Encode MP3 to base64 to send to frontend
    with open(temp_audio.name, "rb") as f:
        audio_bytes = f.read()
        audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")

    return {"response": response_text, "audio": audio_base64}


def suggest_query(userMsg: str, botMsg: str):
    questions = []
    for i in range(1, 4):
        already_generated = "\n".join(
            [f"{idx+1}. {q}" for idx, q in enumerate(questions)]
        )
        sub_prompt = f"""Generate question #{i} that the user might ask next based on the following conversation:
                user: {userMsg}
                bot: {botMsg}
    
                Do NOT repeat these already generated questions:
                {already_generated if already_generated else 'None'}
                Important: return only the question and nothing else!!
        """
        response = llm.invoke(
            messages_for(sub_prompt),
        )
        print("question is ::", response.content)
        questions.append(response.content)

        return {"response": questions}


# @app.post("/ask")
# async def agentic_answer(chat_request: ChatRequest):
#     print("Get a call from /ask")
#     query = chat_request.user_input

#     async def response_generator():
#         try:
#             # Call the Groq API with streaming enabled
#             # response_stream = groq.chat.completions.create(
#             #     model=GROQ_MODEL,
#             #     messages=messages_for(query),
#             #     stream=True
#             # )
#             response_stream = react_agent.invoke({"messages": HumanMessage(query)})
#             # Use regular for loop for sync iterator inside async generator
#             print("response_stream",response_stream)
#             # for chunk in response_stream:
#             #     if chunk.choices and chunk.choices[0].delta:
#             #         token = chunk.choices[0].delta.content or ""
#             #         if token:
#             #             print(token)
#             #             yield token
#             #         await asyncio.sleep(0)  # Yield control to the event loop

#         except Exception as e:
#             print("error we get ::", e)
#             yield f"\n[ERROR]: {str(e)}"
