from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

OPENTRIPMAP_API_KEY = os.getenv("OPENTRIPMAP_API_KEY", "").strip()

DEFAULT_RADIUS_METERS = 3500  # MVP default search radius
USER_AGENT = "travel-agent-mvp/0.1 (educational)"
REQUEST_TIMEOUT = 15  # seconds
