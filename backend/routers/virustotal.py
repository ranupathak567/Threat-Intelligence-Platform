import os
import requests

from fastapi import APIRouter, HTTPException, Depends
from dotenv import load_dotenv

from security import get_current_user

# Load .env file
load_dotenv()

router = APIRouter(
    prefix="/virustotal",
    tags=["VirusTotal"]
)

# Read API Key
VT_API_KEY = os.getenv("VT_API_KEY")
print("API KEY:" , VT_API_KEY)


@router.get("/ip/{ip}")
def check_ip(
    ip: str,
    current_user=Depends(get_current_user)
):
    """
    Check IP Address Reputation
    """

    url = f"https://www.virustotal.com/api/v3/ip_addresses/{ip}"

    headers = {
        "x-apikey": VT_API_KEY
    }

    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.json()
        )

    return response.json()


@router.get("/domain/{domain}")
def check_domain(
    domain: str,
    current_user=Depends(get_current_user)
):
    """
    Check Domain Reputation
    """

    url = f"https://www.virustotal.com/api/v3/domains/{domain}"

    headers = {
        "x-apikey": VT_API_KEY
    }

    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.json()
        )

    return response.json()


@router.get("/hash/{file_hash}")
def check_hash(
    file_hash: str,
    current_user=Depends(get_current_user)
):
    """
    Check File Hash (MD5 / SHA1 / SHA256)
    """

    url = f"https://www.virustotal.com/api/v3/files/{file_hash}"

    headers = {
        "x-apikey": VT_API_KEY
    }

    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.json()
        )

    return response.json()