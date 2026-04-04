"""
Global configuration for the Multi-Agent Debate System
"""
ENABLE_CLAIM_REPAIR = True
ENABLE_MODERATOR = True
###############################################################
# MODEL CONFIGURATION
###############################################################

# LLM generation endpoint
MODEL_URL = "https://contamination-applicant-authorities-architect.trycloudflare.com/generate"
MODEL_URLS = [
    "https://contamination-applicant-authorities-architect.trycloudflare.com/generate",
    "https://contamination-applicant-authorities-architect.trycloudflare.com/generate"
]
# Claim extraction endpoint used by moderator
CLAIM_EXTRACTION_URL = "https://seventh-vast-neighborhood-lamp.trycloudflare.com/extract_claims"
CLU_URL = "https://travelers-prompt-origin-arrested.trycloudflare.com/extract_claims"
# Default generation parameters
DEFAULT_TEMPERATURE = 0.22
PLANNING_TEMPERATURE = 0.38
SUMMARY_TEMPERATURE = 0.20


###############################################################
# DEBATE SETTINGS
###############################################################

# Number of agents (must be even)
DEFAULT_AGENT_COUNT = 4

# Number of debate rounds
DEFAULT_ROUNDS = 2

# Minimum speech length
MIN_SPEECH_WORDS = 260

# Sleep time between agent turns (prevents API overload)
TURN_DELAY_SECONDS = 0.6


###############################################################
# OUTPUT SETTINGS
###############################################################

# Directory where debates will be saved
OUTPUT_DIR = "outputs/debates"


###############################################################
# MODERATOR SETTINGS
###############################################################

# Maximum sources used for verification
MAX_VERIFICATION_SOURCES = 7

# Number of best quotes extracted from each source
TOP_QUOTES_PER_SOURCE = 3

# Minimum text size required after scraping
MIN_SCRAPED_TEXT_LENGTH = 50


###############################################################
# CLAIM VERIFICATION THRESHOLDS
###############################################################

# Entailment threshold to consider support
ENTAILMENT_THRESHOLD = 0.65

# Contradiction threshold
CONTRADICTION_THRESHOLD = 0.65

# Confidence multiplier for final verdict
VERDICT_CONFIDENCE_RATIO = 1.5

CLAIM_URL = "https://effable-telegrammatic-ivette.ngrok-free.dev/extract_claims"

###############################################################
# REPAIR SYSTEM SETTINGS
###############################################################

# Maximum attempts to repair a speech
MAX_REPAIR_ATTEMPTS = 3

# Maximum claims checked per speech
MAX_CLAIMS_PER_SPEECH = 10


###############################################################
# JUDGE SETTINGS
###############################################################

# Enable / disable the judge verdict at the end of debate
ENABLE_JUDGE = True

# Low temperature for analytical precision
JUDGE_TEMPERATURE = 0.15

# Scoring weights (must sum to 1.0)
JUDGE_WEIGHT_LOGICAL_COHERENCE = 0.25
JUDGE_WEIGHT_EVIDENCE_QUALITY = 0.25
JUDGE_WEIGHT_REBUTTAL_EFFECTIVENESS = 0.20
JUDGE_WEIGHT_ARGUMENT_DIVERSITY = 0.15
JUDGE_WEIGHT_PERSUASIVE_IMPACT = 0.15


###############################################################
# MEMORY SYSTEM SETTINGS
###############################################################

# Maximum stored hallucinated claims
MAX_HALLUCINATION_MEMORY = 100

# Maximum verified facts stored
MAX_VERIFIED_FACTS = 200


###############################################################
# CONTEXT MANAGEMENT
###############################################################

# Maximum transcript length before summarization
TRANSCRIPT_SUMMARY_TRIGGER = 9000

# Maximum words in summarized history
SUMMARY_MAX_WORDS = 450


###############################################################
# DOMAIN CREDIBILITY SETTINGS
###############################################################

# Domains considered unreliable
BLACKLISTED_DOMAINS = [
    "facebook",
    "reddit",
    "twitter",
    "x.com",
    "quora",
    "medium",
    "instagram",
    "tiktok"
]

# High credibility domains
TRUSTED_DOMAINS = [
    "nature",
    "science",
    "who.int",
    "nih.gov"
]


###############################################################
# USER AGENT FOR SCRAPING
###############################################################

SCRAPER_USER_AGENT = "Mozilla/5.0 (DebateFactCheckerBot)"


###############################################################
# SYSTEM SAFETY SETTINGS
###############################################################

# Banned meta text patterns
BANNED_META_KEYWORDS = [
    "final speech",
    "word count",
    "final note",
    "please provide feedback",
    "end of speech"
]
