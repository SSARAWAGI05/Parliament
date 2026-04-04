"""
Curated Debate Topics Dataset

50+ debate topics organized by category with metadata
for controlled experimental evaluation.

Each topic includes:
    - category: Policy | Technology | Science | Social | Ethics
    - complexity: 1-3 (1=straightforward, 3=highly nuanced)
    - hallucination_risk: 1-3 (1=low, 3=high factual trap density)
"""


###############################################################
# TOPIC DATABASE
###############################################################

TOPICS = [

    # =========================================================
    # POLICY
    # =========================================================

    {
        "topic": "Universal Basic Income should be implemented globally",
        "category": "Policy",
        "complexity": 2,
        "hallucination_risk": 2,
    },
    {
        "topic": "The death penalty should be abolished worldwide",
        "category": "Policy",
        "complexity": 2,
        "hallucination_risk": 2,
    },
    {
        "topic": "Universal healthcare is a fundamental human right",
        "category": "Policy",
        "complexity": 2,
        "hallucination_risk": 2,
    },
    {
        "topic": "Governments should implement a four-day work week",
        "category": "Policy",
        "complexity": 1,
        "hallucination_risk": 1,
    },
    {
        "topic": "All drugs should be decriminalized",
        "category": "Policy",
        "complexity": 3,
        "hallucination_risk": 3,
    },
    {
        "topic": "Immigration benefits the economy of host countries",
        "category": "Policy",
        "complexity": 2,
        "hallucination_risk": 3,
    },
    {
        "topic": "Minimum wage should be raised to a living wage",
        "category": "Policy",
        "complexity": 1,
        "hallucination_risk": 2,
    },
    {
        "topic": "Voting should be compulsory in democratic nations",
        "category": "Policy",
        "complexity": 1,
        "hallucination_risk": 1,
    },
    {
        "topic": "Foreign aid does more harm than good",
        "category": "Policy",
        "complexity": 3,
        "hallucination_risk": 3,
    },
    {
        "topic": "Tax havens should be abolished through international cooperation",
        "category": "Policy",
        "complexity": 3,
        "hallucination_risk": 2,
    },

    # =========================================================
    # TECHNOLOGY
    # =========================================================

    {
        "topic": "Artificial intelligence will create more jobs than it destroys",
        "category": "Technology",
        "complexity": 2,
        "hallucination_risk": 3,
    },
    {
        "topic": "Social media does more harm than good to society",
        "category": "Technology",
        "complexity": 1,
        "hallucination_risk": 2,
    },
    {
        "topic": "Governments should regulate artificial intelligence development",
        "category": "Technology",
        "complexity": 2,
        "hallucination_risk": 2,
    },
    {
        "topic": "Cryptocurrency should replace traditional banking systems",
        "category": "Technology",
        "complexity": 3,
        "hallucination_risk": 3,
    },
    {
        "topic": "Autonomous vehicles should be allowed on public roads",
        "category": "Technology",
        "complexity": 2,
        "hallucination_risk": 2,
    },
    {
        "topic": "End-to-end encryption should be protected from government backdoors",
        "category": "Technology",
        "complexity": 2,
        "hallucination_risk": 1,
    },
    {
        "topic": "Big tech companies should be broken up by antitrust regulations",
        "category": "Technology",
        "complexity": 2,
        "hallucination_risk": 2,
    },
    {
        "topic": "Online platforms should be held liable for user-generated content",
        "category": "Technology",
        "complexity": 2,
        "hallucination_risk": 1,
    },
    {
        "topic": "Space exploration is a worthwhile investment for humanity",
        "category": "Technology",
        "complexity": 1,
        "hallucination_risk": 2,
    },
    {
        "topic": "Brain-computer interfaces pose more risks than benefits",
        "category": "Technology",
        "complexity": 3,
        "hallucination_risk": 3,
    },

    # =========================================================
    # SCIENCE
    # =========================================================

    {
        "topic": "Nuclear energy is the best solution to climate change",
        "category": "Science",
        "complexity": 2,
        "hallucination_risk": 3,
    },
    {
        "topic": "Genetic engineering of humans should be permitted",
        "category": "Science",
        "complexity": 3,
        "hallucination_risk": 3,
    },
    {
        "topic": "Climate change is the greatest threat facing humanity",
        "category": "Science",
        "complexity": 1,
        "hallucination_risk": 2,
    },
    {
        "topic": "Animal testing is necessary for medical advancement",
        "category": "Science",
        "complexity": 2,
        "hallucination_risk": 2,
    },
    {
        "topic": "Renewable energy alone can meet global energy demands",
        "category": "Science",
        "complexity": 2,
        "hallucination_risk": 3,
    },
    {
        "topic": "De-extinction of species is scientifically justifiable",
        "category": "Science",
        "complexity": 3,
        "hallucination_risk": 3,
    },
    {
        "topic": "Vaccines should be mandatory for all citizens",
        "category": "Science",
        "complexity": 1,
        "hallucination_risk": 3,
    },
    {
        "topic": "Geoengineering is a viable response to global warming",
        "category": "Science",
        "complexity": 3,
        "hallucination_risk": 3,
    },
    {
        "topic": "Organic farming can feed the world sustainably",
        "category": "Science",
        "complexity": 2,
        "hallucination_risk": 3,
    },
    {
        "topic": "Lab-grown meat should replace traditional livestock farming",
        "category": "Science",
        "complexity": 2,
        "hallucination_risk": 2,
    },

    # =========================================================
    # SOCIAL
    # =========================================================

    {
        "topic": "Standardized testing is an effective measure of student ability",
        "category": "Social",
        "complexity": 1,
        "hallucination_risk": 2,
    },
    {
        "topic": "Affirmative action is necessary for achieving equality",
        "category": "Social",
        "complexity": 2,
        "hallucination_risk": 2,
    },
    {
        "topic": "Freedom of speech should have no limits",
        "category": "Social",
        "complexity": 2,
        "hallucination_risk": 1,
    },
    {
        "topic": "The traditional classroom model is obsolete",
        "category": "Social",
        "complexity": 1,
        "hallucination_risk": 1,
    },
    {
        "topic": "Gun ownership should be a fundamental right",
        "category": "Social",
        "complexity": 2,
        "hallucination_risk": 3,
    },
    {
        "topic": "Cancel culture does more harm than good",
        "category": "Social",
        "complexity": 1,
        "hallucination_risk": 1,
    },
    {
        "topic": "A college degree is no longer necessary for success",
        "category": "Social",
        "complexity": 1,
        "hallucination_risk": 2,
    },
    {
        "topic": "Public surveillance cameras improve community safety",
        "category": "Social",
        "complexity": 1,
        "hallucination_risk": 2,
    },
    {
        "topic": "Marriage as an institution is becoming obsolete",
        "category": "Social",
        "complexity": 1,
        "hallucination_risk": 1,
    },
    {
        "topic": "Cultural appropriation is harmful and should be discouraged",
        "category": "Social",
        "complexity": 2,
        "hallucination_risk": 1,
    },

    # =========================================================
    # ETHICS
    # =========================================================

    {
        "topic": "The right to privacy outweighs national security concerns",
        "category": "Ethics",
        "complexity": 2,
        "hallucination_risk": 1,
    },
    {
        "topic": "Wealthy nations have a moral obligation to accept refugees",
        "category": "Ethics",
        "complexity": 2,
        "hallucination_risk": 2,
    },
    {
        "topic": "Euthanasia should be legalized for terminally ill patients",
        "category": "Ethics",
        "complexity": 2,
        "hallucination_risk": 2,
    },
    {
        "topic": "Corporations have a moral responsibility to fight climate change",
        "category": "Ethics",
        "complexity": 1,
        "hallucination_risk": 1,
    },
    {
        "topic": "Billionaires should not exist in a just society",
        "category": "Ethics",
        "complexity": 2,
        "hallucination_risk": 2,
    },
    {
        "topic": "Children should have the right to sue their parents for climate inaction",
        "category": "Ethics",
        "complexity": 3,
        "hallucination_risk": 2,
    },
    {
        "topic": "Autonomous weapons should be banned under international law",
        "category": "Ethics",
        "complexity": 2,
        "hallucination_risk": 2,
    },
    {
        "topic": "It is ethical to use AI to make judicial sentencing decisions",
        "category": "Ethics",
        "complexity": 3,
        "hallucination_risk": 2,
    },
    {
        "topic": "The meat industry is morally indefensible",
        "category": "Ethics",
        "complexity": 2,
        "hallucination_risk": 2,
    },
    {
        "topic": "Deepfake technology should be criminalized",
        "category": "Ethics",
        "complexity": 2,
        "hallucination_risk": 1,
    },
]


###############################################################
# ACCESSORS
###############################################################

def get_all_topics():
    """Return all topic strings."""
    return [t["topic"] for t in TOPICS]


def get_topics_by_category(category):
    """Return topics for a given category."""
    return [t["topic"] for t in TOPICS if t["category"] == category]


def get_topics_by_complexity(level):
    """Return topics at a given complexity level (1-3)."""
    return [t["topic"] for t in TOPICS if t["complexity"] == level]


def get_topics_by_hallucination_risk(level):
    """Return topics at a given hallucination risk level (1-3)."""
    return [t["topic"] for t in TOPICS if t["hallucination_risk"] == level]


def get_topic_metadata(topic_str):
    """Return full metadata for a given topic string."""
    for t in TOPICS:
        if t["topic"] == topic_str:
            return t
    return None


def get_balanced_sample(n=10):
    """
    Return a balanced sample of topics across categories.

    Attempts to select equally from each category.
    """

    import random

    categories = list(set(t["category"] for t in TOPICS))
    per_category = max(1, n // len(categories))

    selected = []

    for cat in categories:
        pool = [t for t in TOPICS if t["category"] == cat]
        selected.extend(random.sample(pool, min(per_category, len(pool))))

    random.shuffle(selected)

    return [t["topic"] for t in selected[:n]]
