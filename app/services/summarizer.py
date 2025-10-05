import google.generativeai as genai
import os
from dotenv import load_dotenv
load_dotenv()
genai.configure(api_key=os.getenv("AIzaSyCrESNPcUDcI1REpw5DnrTTKd_4Glgbifo"))
async def summarize_publication(text: str) ->str:
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        prompt = f"""
        You are an expert in NASA bioscience. Provide a concise summary of the following publication.

        Publication Text:
        {text}

        Concise Summary:
        """
        response = await mode.generate_content_async(prompt)
        if response.text:
            return response.text
        else:
            return "Summary generation failed."
    except Exception as e:
        return f"An error occurred during summarization."