import requests
import csv
import json
from io import StringIO
import time
import re
import os


CSV_RAW_URL = "https://raw.githubusercontent.com/jgalazka/SB_publications/main/SB_publication_PMC.csv"

LINK_COLUMN_NAME = "Link" 

NCBI_EMAIL = os.getenv("NCBI_EMAIL", "your.email@example.com")


def extract_pmc_id(url: str) -> str:
    """Extracts the PMC ID (e.g., PMC4136787) from the full NCBI article URL."""
    
    match = re.search(r'(PMC\d+)', url)
    if match:
        return match.group(1)
    return None


def fetch_and_parse_csv():
    
    print(f"--- Stage 1: Downloading and Indexing links from CSV ---")
    
    try:
        response = requests.get(CSV_RAW_URL, timeout=30)
        response.raise_for_status()
        
        csv_file = StringIO(response.text)
        reader = csv.DictReader(csv_file)
        
        pmc_ids = set()
        for row in reader:
            link = row.get(LINK_COLUMN_NAME)
            if link:
                pmc_id = extract_pmc_id(link)
                if pmc_id:
                    pmc_ids.add(pmc_id)
        
        print(f"Found {len(pmc_ids)} unique PMC IDs to process.")
        return list(pmc_ids)
        
    except requests.exceptions.RequestException as e:
        print(f"Failed to download CSV from {CSV_RAW_URL}: {e}. Aborting.")
        return []
    except Exception as e:
        print(f"Error parsing CSV file: {e}. Aborting.")
        return []


def scrape_api_details(pmc_id):
    
    
    
    esearch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    search_params = {
        'db': 'pmc',
        'term': pmc_id,
        'retmode': 'json',
        'tool': 'NASA_App',
        'email': NCBI_EMAIL
    }
    
    response = requests.get(esearch_url, params=search_params, timeout=15)
    search_data = response.json()
    
    try:
        pubmed_id = search_data['esearchresult']['idlist'][0]
    except (KeyError, IndexError):
        print(f"Could not find PubMed ID for {pmc_id}. Skipping.")
        return None

    
    esummary_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
    summary_params = {
        'db': 'pmc',
        'id': pubmed_id,
        'retmode': 'json',
        'tool': 'NASA_App',
        'email': NCBI_EMAIL
    }
    
    response = requests.get(esummary_url, params=summary_params, timeout=15)
    summary_data = response.json()
    
    details = summary_data['result'][pubmed_id]
    
    title = details.get('title', 'No Title Available')
    authors_list = [author['name'] for author in details.get('authors', [])]
    
    return {
        "pmc_id": pmc_id,
        "title": title,
        "authors": authors_list,
        "abstract": details.get('abstract', 'Abstract not available via ESummary. Requires EFetch.'),
        "full_text": f"Article available at: https://www.ncbi.nlm.nih.gov/pmc/articles/{pmc_id}/"
    }


def scrape_all_publications():
    """Main function to run the API scraping pipeline."""
    pmc_ids = fetch_and_parse_csv()
    if not pmc_ids:
        return

    print("\n--- Stage 2: Fetching Details from NCBI API ---")
    publications_data = []
    
    for i, pmc_id in enumerate(pmc_ids):
        print(f"Processing {i+1}/{len(pmc_ids)}: {pmc_id}")
        data = scrape_api_details(pmc_id)
        
        if data:
            publications_data.append(data)
        
        time.sleep(0.3) 

    with open('nasa_publications.json', 'w', encoding='utf-8') as f:
        json.dump(publications_data, f, ensure_ascii=False, indent=4)
    
    print(f"\n✅ Completed. Fetched {len(publications_data)} publications via API and saved to nasa_publications.json")

if __name__ == "__main__":
    scrape_all_publications()