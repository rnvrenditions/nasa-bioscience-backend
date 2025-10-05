import spacy
import google.generativeai as genai
import os
import json
from dotenv import load_dotenv
import re

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    from spacy.cli import download
    download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

async def extract_entities_and_relations(text: str) -> dict:
    entities = []
    
    doc = nlp(text)
    for ent in doc.ents:
        entities.append({"name": ent.text, "type": ent.label_})

    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        prompt = f"""
        You are a knowledge graph expert. Identify key entities and their relationships from the text.
        Identify entities like 'microgravity', 'radiation', 'astronaut', 'cell culture', 'gene expression', 'immune system', etc.
        Extract these relationships as a JSON array of objects, where each object has 'subject', 'relation', and 'object' fields.
        
        Text:
        {text}

        JSON Output:
        """
        response = await model.generate_content_async(prompt)
        
        relations_from_gemini = []
        
        if response.text:
            json_text = response.text.strip()
            
            # Use regex to isolate the JSON block, which is often wrapped in markdown
            json_match = re.search(r'\[.*\]|\{.*\}', json_text, re.DOTALL)
            if json_match:
                json_text = json_match.group(0)
            
            if json_text.startswith('[') or json_text.startswith('{'):
                try:
                    relations_from_gemini = json.loads(json_text)
                except json.JSONDecodeError as e:
                    print(f"JSON Parsing Failed: {e}")
            else:
                print(f"API returned non-JSON text: {json_text[:50]}...")
        
        return {
            "entities": entities,
            "relations": relations_from_gemini
        }
        
    except Exception as e:
        print(f"An error occurred with the Gemini API during extraction: {e}")
        return {"entities": entities, "relations": []}