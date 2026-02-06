from rest_framework.decorators import api_view
from rest_framework.response import Response
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse


def is_valid_pinterest_board(url):
    try:
        parsed = urlparse(url)

        # Must have scheme and domain
        if not parsed.scheme or not parsed.netloc:
            return False

        # Must be pinterest (pin.it or pinterest.com)
        if "pinterest.com" not in parsed.netloc and "pin.it" not in parsed.netloc:
            return False

        # pin.it URLs are short links and don't need path validation
        if "pin.it" in parsed.netloc:
            return True

        # For pinterest.com URLs, must have at least two path parts: /username/boardname/
        path_parts = [p for p in parsed.path.split("/") if p]
        if len(path_parts) < 2:
            return False

        return True

    except Exception:
        return False



def extract_images_from_html(html):
    soup = BeautifulSoup(html, "html.parser")
    images = []

    for img in soup.find_all("img"):
        src = img.get("src")
        if src and "pinimg.com" in src:
            images.append(src)

    return list(set(images))

def normalize_pinimg_url(url):
    """
    Convert Pinterest thumbnail URLs to a higher resolution.
    """
    return url.replace("/236x/", "/736x/") \
              .replace("/474x/", "/736x/")



@api_view(['POST'])
def scrape_board(request):
    board_url = request.data.get("url")

    if not board_url:
        return Response({"error": "URL is required"}, status=400)

    if not is_valid_pinterest_board(board_url):
        return Response({"error": "Invalid Pinterest board URL"}, status=400)
    
    # Handle the limit
    limit = request.data.get("limit", 30)
    try:
        limit = int(limit)
    except (TypeError, ValueError):
        limit = 30
    limit = max(1, min(limit, 50))

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

    # Fetch the page safely
    try:
        response = requests.get(board_url, headers=headers, timeout=10)
        response.raise_for_status()
        html = response.text
    except requests.exceptions.RequestException as e:
        return Response({"error": f"Failed to fetch board: {str(e)}"}, status=502)

    # Extract and normalize images
    images = extract_images_from_html(html)
    images = [normalize_pinimg_url(img) for img in images]
    images = list(set(images))  # remove duplicates
    images = images[:limit]      # apply limit

    return Response({
        "image_count": len(images),
        "images": images
    })




    


