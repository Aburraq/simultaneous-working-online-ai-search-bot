from dotenv import load_dotenv
import os
import requests
from urllib.parse import quote_plus
from .snapshot_operations import download_snapshot, poll_snapshot_status

load_dotenv()

dataset_id = "gd_lvz8ah06191smkebj4"

def _make_api_request(url, **kwargs):
    api_key = os.getenv("BRIGHTDATA_API_KEY")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    try:
        response = requests.post(url, headers=headers, **kwargs)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"API request failed: {e}")
        return None
    except Exception as e:
        print(f"Unknown error: {e}")
        return None


def serp_search(query, engine="google"):
    if engine == "google":
        base_url = "https://www.google.com/search"
    elif engine == "bing":
        base_url = "https://www.bing.com/search"
    else:
        raise ValueError(f"Unknown engine {engine}")

    url = "https://api.brightdata.com/request"

    # Try different common zone names for SERP API
    zones_to_try = [
        os.getenv("BRIGHTDATA_ZONE"),  # Allow custom zone from env
        "datacenter_shared",
        "residential_shared", 
        "datacenter",
        "residential",
        "serp_api",
        "web_scraper_api"
    ]
    
    # Filter out None values
    zones_to_try = [zone for zone in zones_to_try if zone]
    
    if not zones_to_try:
        zones_to_try = ["datacenter_shared"]  # Default fallback

    for zone in zones_to_try:
        payload = {
            "zone": zone,
            "url": f"{base_url}?q={quote_plus(query)}&brd_json=1",
            "format": "raw"
        }

        full_response = _make_api_request(url, json=payload)
        if full_response and isinstance(full_response, dict):
            print(f"✅ {engine.title()} search successful with zone: {zone}")
            extracted_data = {
                "knowledge": full_response.get("knowledge", {}),
                "organic": full_response.get("organic", []),
            }
            return extracted_data
        else:
            print(f"⚠️ Zone '{zone}' failed for {engine} search")

    # All zones failed, return fallback
    print(f"❌ All zones failed for {engine.title()} search API, using fallback response")
    print("💡 Tip: Set BRIGHTDATA_ZONE environment variable with your correct zone name")
    return {
        "knowledge": {},
        "organic": [{"title": f"{engine.title()} search unavailable", "snippet": f"{engine.title()} search API temporarily unavailable - check zone configuration", "url": ""}]
    }


def _trigger_and_download_snapshot(trigger_url, params, data, operation_name="operation"):
    trigger_result = _make_api_request(trigger_url, params=params, json=data)
    if not trigger_result or not isinstance(trigger_result, dict):
        print(f"⚠️ Failed to trigger {operation_name} snapshot")
        return None

    snapshot_id = trigger_result.get("snapshot_id")
    if not snapshot_id:
        print(f"⚠️ No snapshot_id received for {operation_name}")
        return None

    if not poll_snapshot_status(snapshot_id):
        print(f"⚠️ Snapshot polling failed for {operation_name}")
        return None

    raw_data = download_snapshot(snapshot_id)
    return raw_data


def reddit_search_api(keyword, date="All time", sort_by="Hot", num_of_posts=75):
    trigger_url = "https://api.brightdata.com/datasets/v3/trigger"

    params = {
        "dataset_id": "gd_lvz8ah06191smkebj4",
        "include_errors": "true",
        "type": "discover_new",
        "discover_by": "keyword"
    }

    data = [
        {
            "keyword": keyword,
            "date": date,
            "sort_by": sort_by,
            "num_of_posts": num_of_posts,
        }
    ]

    raw_data = _trigger_and_download_snapshot(
        trigger_url, params, data, operation_name="reddit"
    )

    if not raw_data or not isinstance(raw_data, list):
        print("⚠️ Reddit search failed, returning empty results")
        return {"parsed_posts": [], "total_found": 0}

    parsed_data = []
    for post in raw_data:
        # Ensure post is a dictionary before calling .get()
        if isinstance(post, dict):
            parsed_post = {
                "title": post.get("title"),
                "url": post.get("url")
            }
            parsed_data.append(parsed_post)
        else:
            print(f"⚠️ Skipping invalid post data: {type(post)}")

    return {"parsed_posts": parsed_data, "total_found": len(parsed_data)}


def reddit_post_retrieval(urls, days_back=10, load_all_replies=False, comment_limit=""):
    if not urls:
        return {"comments": [], "total_retrieved": 0}

    trigger_url = "https://api.brightdata.com/datasets/v3/trigger"

    params = {
        "dataset_id": "gd_lvzdpsdlw09j6t702",
        "include_errors": "true"
    }

    data = [
        {
            "url": url,
            "days_back": days_back,
            "load_all_replies": load_all_replies,
            "comment_limit": comment_limit
        }
        for url in urls
    ]

    raw_data = _trigger_and_download_snapshot(
        trigger_url, params, data, operation_name="reddit comments"
    )
    if not raw_data or not isinstance(raw_data, list):
        print("⚠️ Reddit post retrieval failed, returning empty results")
        return {"comments": [], "total_retrieved": 0}

    parsed_comments = []
    for comment in raw_data:
        # Ensure comment is a dictionary before calling .get()
        if isinstance(comment, dict):
            parsed_comment = {
                "comment_id": comment.get("comment_id"),
                "content": comment.get("comment"),
                "date": comment.get("date_posted"),
            }
            parsed_comments.append(parsed_comment)
        else:
            print(f"⚠️ Skipping invalid comment data: {type(comment)}")

    return {"comments": parsed_comments, "total_retrieved": len(parsed_comments)}