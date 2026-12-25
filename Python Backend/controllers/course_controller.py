from core.settings import react_agent
from services.chat_service import extract_final_ai_content
from langchain_core.messages import HumanMessage
from services.course_service import generate_combined_prompt
from utils.json_utils import sanitize_json_like_string
import json
from fastapi import HTTPException
from fastapi.responses import JSONResponse
from core.settings import llm, system_prompt
from schemas.course_schemas import LearningResponse
import re


def Topic_Intro(topic: str):
    prompt = f"""
            You are an expert educator designing a professional Markdown-formatted course introduction for: "{topic}".
    
            ## Instructions:
    
            - Start with a warm, exciting welcome message using a level-1 heading (`#`).
            - Clearly explain what the course is about in 2-3 short paragraphs.
            - Use bullet points to list key concepts covered in the course.
            - Add a section called **"Why Learn This?"** to explain the importance of the topic.
            - Keep the tone professional yet motivating. Speak with clarity, never over-promising.
            - Format the content cleanly using **Markdown syntax** (like headings, bold, lists, and tables).
            - Do not mention AI, tools, limitations, or system behavior.
    
            🔒 Your response must ONLY be the final Markdown-formatted course intro. No extra messages, no explanations.
    """
    # response = groq.chat.completions.create(model=GROQ_MODEL, messages=messages_for(prompt))
    result_dict = react_agent.invoke({"messages": HumanMessage(prompt)})
    response = extract_final_ai_content(result_dict["messages"])

    print(response)
    return response


def learn_topic(course_name: str, topic_history: list[str]):
    user_prompt = generate_combined_prompt(course_name, topic_history)
    try:
        agent_result = react_agent.invoke({"messages": HumanMessage(user_prompt)})
        draft_response = extract_final_ai_content(agent_result["messages"])

        if not draft_response:
            raise ValueError("No valid response from ReAct agent")

        draft_response = (
            draft_response.strip().removeprefix("```json").removesuffix("```").strip()
        )
        # print("raw result ::",result)

        try:
            safe_response = sanitize_json_like_string(draft_response)
            json_data = json.loads(draft_response)
            new_topic = json_data.get("new_topic", "")
            explanation = json_data.get("explanation", "")
            if new_topic and explanation:
                return {"Topic_name": new_topic, "content": explanation}

        except json.JSONDecodeError as e:
            print(f"Didn't get valid response from model {e}")
            pass
        print(f"Drafted result from the model is {draft_response}")
        structuring_prompt = f"""
            You are an AI tutor tasked with formatting a response into a specific JSON schema.
            Below is a draft response from an AI agent about a new topic for the course '{course_name}':
    
            {draft_response}
    
            Your task is to extract or infer the new topic name only and its explanation from the draft, ensuring it aligns with the course and is trending or relevant. If the draft is incomplete or unclear, use your knowledge to provide a suitable topic name and explanation based on the course '{course_name}' and the taught topics: {', '.join(topic_history) or 'none'}.
    
            Requirements:
            - The new topic name  must be relevant to '{course_name}' and logically follow the taught topics.
            - The explanation must be beginner-friendly, thorough, and include 1-2 practical examples.
            - Use clear formatting with paragraphs and bullet points.
            - Make the content easy to understand for a beginner-to-intermediate student.
            - Use clear formatting with paragraphs and bullet points
        
            Return the response in the following JSON format:
            {{
                "new_topic": "string (topic name only)",
                "explanation": "A beginner-friendly, thorough explanation of the topic in plain string format"
            }}
        """
        # Bind the schema to the model for structured output
        model_with_structure = llm.with_structured_output(LearningResponse)
        # Invoke the model to structure the response
        structured_output = model_with_structure.invoke(
            [system_prompt, HumanMessage(content=structuring_prompt)]
        )

        # Extract the fields from the Pydantic object
        new_topic = structured_output.new_topic
        explanation = structured_output.explanation
        print(f"Topic name ::", new_topic)
        print(f"explanation ::", explanation)

        return {"Topic_name": new_topic, "content": explanation}
    except Exception as e:
        print(f"Error: {str(e)}")

        # Attempt to extract valid JSON from failed_generation if available
        try:
            print("Get into last Try Catch Block!!")
            error_str = str(e)
            failed_gen_match = re.search(
                r"'failed_generation':\s*'({.*?})'\s*}", error_str, re.DOTALL
            )
            if failed_gen_match:
                raw_failed_json = (
                    failed_gen_match.group(1).encode("utf-8").decode("unicode_escape")
                )  # handle escaped newlines
                json_candidate = json.loads(raw_failed_json)

                # Optional: Clean unwanted tags from explanation
                explanation_raw = json_candidate.get("explanation", "")
                cleaned_explanation = re.sub(r"<[^>]+>", "", explanation_raw).strip()

                return {
                    "Topic_name": json_candidate.get("new_topic", ""),
                    "content": cleaned_explanation,
                }
        except Exception as inner_e:
            print(f"Couldn't parse from failed_generation either: {inner_e}")
