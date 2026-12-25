import re
from core.settings import react_agent
from langchain_core.messages import HumanMessage
from services.chat_service import extract_final_ai_content
import json


def generate_quize(course_name: str, topic_name: str):
    prompt = f"""
            You are an intelligent and strict tutor teaching {course_name}.
            Your task is to generate a quiz for the topic: "{topic_name}".
    
            Instructions:
            - Create 10 multiple-choice questions (MCQs).
            - Each question must have 4 options: A, B, C, D.
            - Provide the correct answer for each.
            - Provide a brief explanation for why the correct answer is correct.
            - Format the output as a JSON object like:
            {{
                "quiz": [
                    {{
                        "question": "What is ...?",
                        "options": {{
                            "A": "...",
                            "B": "...",
                            "C": "...",
                            "D": "..."
                        }},
                        "answer": "B",
                        "explanation": "Option B is correct because ..."
                    }},
                    ...
                ]
            }}
    
            If the topic is recent or trending (like current LLM models or tools), feel free to do a quick search first before generating the quiz.
            Return ONLY the JSON.
    """
    try:

        result_dict = react_agent.invoke({"messages": HumanMessage(prompt)})
        result = extract_final_ai_content(result_dict["messages"])
        # response = groq.chat.completions.create(
        #     model=GROQ_MODEL,
        #     messages=messages_for(prompt)
        # )
        # print(result)
        # model_response = response.choices[0].message.content
        # model_response = model_response.strip("```json").strip("```").strip()
        # json_str_match = re.search(r"\{[\s\S]*\}", model_response)
        # if not json_str_match:
        #     raise ValueError("No JSON found in the response")

        # json_str = json_str_match.group(0)
        # print("Extracted JSON string:", json_str)
        # try:
        #     quiz_dict = json.loads(json_str)
        # except json.JSONDecodeError as e:
        #     return JSONResponse(status_code=500, content={"error": f"JSON decode failed: {e}"})
        # if isinstance(quiz_dict, dict) and "quiz" in quiz_dict:
        #     quiz_data = quiz_dict["quiz"]
        # elif isinstance(quiz_dict, list):
        #     quiz_data = quiz_dict
        # else:
        #     return JSONResponse(status_code=500, content={"error": "Unexpected format in model response"})

        # return JSONResponse(content=quiz_data, status_code=200)
        # except Exception as e:
        #     print("error we get ::",e)
        #     return JSONResponse(content={"error": str(e)}, status_code=500)
    except Exception as e:
        return {"error": f"Agent failed: {str(e)}"}

    try:
        result_clean = result.strip("```json").strip("```").strip()
        json_str_match = re.search(r"\{[\s\S]*\}", result_clean)
        if not json_str_match:
            raise ValueError("No valid JSON structure found.")
        quiz_dict = json.loads(json_str_match.group(0))

    except json.JSONDecodeError as e:
        return {"error": f"JSON decode failed: {e}"}

    # Extract quiz list
    quiz_data = quiz_dict.get("quiz", quiz_dict if isinstance(quiz_dict, list) else [])
    return quiz_data
