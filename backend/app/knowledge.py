"""Curated, version-controlled knowledge base.

Nothing here is generated at runtime: the career dataset grounds the matcher,
the future-skills catalog grounds the emerging-skills report, and the skill
library is the vocabulary the NLP extractor looks for.
"""

from __future__ import annotations

from typing import TypedDict


class CareerProfile(TypedDict):
    name: str
    description: str
    core_skills: list[str]
    supporting_skills: list[str]
    soft_skills: list[str]
    education_paths: list[str]
    common_tools: list[str]
    beginner_skills: list[str]
    future_skills: list[str]


CAREER_DATASET: list[CareerProfile] = [
    {
        "name": "Product Manager",
        "description": "Defines what to build, prioritizes problems, and works with teams to ship products that users need.",
        "core_skills": ["Product strategy", "User research", "Product analytics", "Roadmapping", "Prioritization"],
        "supporting_skills": ["SQL", "A/B testing", "Prototyping", "Market analysis"],
        "soft_skills": ["Communication", "Stakeholder management", "Leadership", "Decision-making"],
        "education_paths": ["Engineering", "Business", "Design", "Any degree with product exposure"],
        "common_tools": ["Jira", "Figma", "Notion", "Analytics dashboards"],
        "beginner_skills": ["User stories", "PRD writing", "Basic metrics"],
        "future_skills": ["AI Product Management", "Product Analytics", "LLM Fundamentals"],
    },
    {
        "name": "Product Analyst",
        "description": "Turns product data into decisions: measures usage, defines metrics, and evaluates experiments.",
        "core_skills": ["Product analytics", "SQL", "Data visualization", "Experiment analysis"],
        "supporting_skills": ["Python", "Excel", "Dashboards", "Statistics"],
        "soft_skills": ["Communication", "Curiosity", "Storytelling with data"],
        "education_paths": ["Engineering", "Statistics", "Economics", "Business"],
        "common_tools": ["SQL", "Tableau", "Power BI", "Excel", "Amplitude"],
        "beginner_skills": ["Basic SQL", "Metric definitions", "Cohort analysis"],
        "future_skills": ["AI Evaluation", "Data Literacy", "Product Analytics"],
    },
    {
        "name": "Business Analyst",
        "description": "Bridges business problems and technical solutions through requirements and process analysis.",
        "core_skills": ["Requirements gathering", "Process mapping", "Stakeholder interviews", "Documentation"],
        "supporting_skills": ["SQL", "Excel", "Wireframing", "Data analysis"],
        "soft_skills": ["Communication", "Facilitation", "Attention to detail"],
        "education_paths": ["Business", "Commerce", "IT", "Engineering"],
        "common_tools": ["Excel", "SQL", "Lucidchart", "Jira"],
        "beginner_skills": ["Requirement documents", "Process flows", "Basic SQL"],
        "future_skills": ["AI Automation", "Data Literacy", "LLM Fundamentals"],
    },
    {
        "name": "Software Developer",
        "description": "Builds and maintains applications, writing clean and reliable code across the stack.",
        "core_skills": ["Programming", "Data structures", "Git", "Debugging"],
        "supporting_skills": ["Databases", "APIs", "Testing", "Deployment"],
        "soft_skills": ["Problem solving", "Collaboration", "Communication"],
        "education_paths": ["CS/IT degree", "Diploma", "Bootcamp + portfolio"],
        "common_tools": ["Git", "GitHub", "Postman", "Docker"],
        "beginner_skills": ["One language deeply", "Version control", "Small projects"],
        "future_skills": ["AI Automation", "LLM Fundamentals", "Cloud Fundamentals"],
    },
    {
        "name": "Data Analyst",
        "description": "Explores datasets to answer business questions and communicates findings clearly.",
        "core_skills": ["SQL", "Excel", "Data visualization", "Statistics"],
        "supporting_skills": ["Python", "Dashboards", "Data cleaning"],
        "soft_skills": ["Communication", "Analytical thinking", "Attention to detail"],
        "education_paths": ["Statistics", "Economics", "CS", "Any quantitative degree"],
        "common_tools": ["SQL", "Tableau", "Power BI", "Python", "Excel"],
        "beginner_skills": ["SQL joins", "Pivot tables", "Charts"],
        "future_skills": ["Data Literacy", "AI Automation", "AI Evaluation"],
    },
    {
        "name": "Data Scientist",
        "description": "Applies statistics and machine learning to build predictive models and insights.",
        "core_skills": ["Python", "Statistics", "Machine learning", "SQL"],
        "supporting_skills": ["Pandas", "Experiment design", "Deep learning"],
        "soft_skills": ["Curiosity", "Communication", "Rigor"],
        "education_paths": ["CS", "Statistics", "Mathematics", "Engineering"],
        "common_tools": ["Python", "Jupyter", "scikit-learn", "SQL"],
        "beginner_skills": ["Python basics", "Descriptive statistics", "Simple models"],
        "future_skills": ["AI Evaluation", "LLM Fundamentals", "AI Agents"],
    },
    {
        "name": "AI/ML Engineer",
        "description": "Builds, trains and deploys machine learning systems in production.",
        "core_skills": ["Python", "Machine learning", "Deep learning", "MLOps"],
        "supporting_skills": ["Data pipelines", "Cloud platforms", "Docker"],
        "soft_skills": ["Problem solving", "Continuous learning"],
        "education_paths": ["CS", "AI", "Engineering"],
        "common_tools": ["PyTorch", "TensorFlow", "Git", "Docker"],
        "beginner_skills": ["Python", "Linear algebra", "Classic ML models"],
        "future_skills": ["AI Agents", "AI Evaluation", "LLM Fundamentals"],
    },
    {
        "name": "UI/UX Designer",
        "description": "Designs intuitive interfaces and improves how people experience a product.",
        "core_skills": ["UI design", "User research", "Wireframing", "Prototyping"],
        "supporting_skills": ["Design systems", "Usability testing", "HTML", "CSS"],
        "soft_skills": ["Empathy", "Visual communication", "Collaboration"],
        "education_paths": ["Design", "Any degree + strong portfolio"],
        "common_tools": ["Figma", "Adobe XD", "Notion"],
        "beginner_skills": ["Figma basics", "Design principles", "Persona creation"],
        "future_skills": ["Human-AI Interaction", "AI Product Management", "Responsible AI"],
    },
    {
        "name": "Project Manager",
        "description": "Plans, coordinates and delivers projects on time by managing people, scope and risk.",
        "core_skills": ["Planning", "Scheduling", "Risk management", "Reporting"],
        "supporting_skills": ["Agile", "Scrum", "Budgeting", "Documentation"],
        "soft_skills": ["Leadership", "Communication", "Negotiation"],
        "education_paths": ["Any degree", "Business", "Engineering"],
        "common_tools": ["Jira", "Excel", "Notion"],
        "beginner_skills": ["Task breakdown", "Status reporting", "Meeting facilitation"],
        "future_skills": ["AI Automation", "Data Literacy", "AI Product Management"],
    },
    {
        "name": "Cloud Engineer",
        "description": "Designs and runs infrastructure on cloud platforms with reliability and cost in mind.",
        "core_skills": ["Linux", "Networking", "Cloud platforms", "Scripting"],
        "supporting_skills": ["Docker", "Kubernetes", "Terraform"],
        "soft_skills": ["Documentation", "Ownership", "Calm under incidents"],
        "education_paths": ["CS/IT degree", "Diploma", "Certifications"],
        "common_tools": ["AWS", "Azure", "GCP", "Terraform", "Git"],
        "beginner_skills": ["Linux basics", "One cloud provider", "Networking basics"],
        "future_skills": ["AI Automation", "Cloud Fundamentals", "AI Evaluation"],
    },
    {
        "name": "DevOps Engineer",
        "description": "Automates build, test and deployment pipelines so software ships reliably.",
        "core_skills": ["CI/CD", "Docker", "Scripting", "Monitoring"],
        "supporting_skills": ["Kubernetes", "Terraform", "Cloud platforms"],
        "soft_skills": ["Collaboration", "Automation mindset", "Incident response"],
        "education_paths": ["CS/IT degree", "Diploma", "Ops background"],
        "common_tools": ["Jenkins", "GitHub Actions", "Docker", "Kubernetes", "Grafana"],
        "beginner_skills": ["Git", "Linux", "One CI tool"],
        "future_skills": ["AI Automation", "AI Evaluation", "Cloud Fundamentals"],
    },
    {
        "name": "Cybersecurity Analyst",
        "description": "Protects systems and data by detecting threats and responding to incidents.",
        "core_skills": ["Networking", "Security fundamentals", "Threat analysis", "Incident response"],
        "supporting_skills": ["Linux", "Python", "Cloud security"],
        "soft_skills": ["Attention to detail", "Ethics", "Communication"],
        "education_paths": ["CS/IT degree", "Diploma", "Security certifications"],
        "common_tools": ["Wireshark", "SIEM", "Linux", "Nmap"],
        "beginner_skills": ["Networking basics", "Security+ concepts", "Log analysis"],
        "future_skills": ["AI Evaluation", "AI Automation", "Cloud Fundamentals"],
    },
    {
        "name": "Digital Marketing Specialist",
        "description": "Grows audiences and conversions through content, search, social and paid channels.",
        "core_skills": ["Content strategy", "SEO", "Campaign analytics", "Social media"],
        "supporting_skills": ["Copywriting", "Email marketing", "Paid ads"],
        "soft_skills": ["Creativity", "Communication", "Adaptability"],
        "education_paths": ["Any degree", "Marketing", "Commerce"],
        "common_tools": ["Google Analytics", "Meta Ads", "Canva", "HubSpot"],
        "beginner_skills": ["SEO basics", "Analytics basics", "Content calendar"],
        "future_skills": ["AI Automation", "Data Literacy", "Human-AI Interaction"],
    },
    {
        "name": "Financial Analyst",
        "description": "Builds models and analyses that support investment and business decisions.",
        "core_skills": ["Financial modeling", "Excel", "Accounting", "Valuation"],
        "supporting_skills": ["SQL", "PowerPoint", "Market research"],
        "soft_skills": ["Analytical thinking", "Communication", "Attention to detail"],
        "education_paths": ["Finance", "Commerce", "Economics", "Engineering"],
        "common_tools": ["Excel", "PowerPoint", "SQL"],
        "beginner_skills": ["Three-statement model", "Ratio analysis", "Charting"],
        "future_skills": ["Data Literacy", "AI Automation", "Product Analytics"],
    },
    {
        "name": "Business Development Associate",
        "description": "Finds and develops new business opportunities through outreach, partnerships and relationships.",
        "core_skills": ["Prospecting", "Communication", "CRM management", "Negotiation"],
        "supporting_skills": ["Market research", "Excel", "Presentation"],
        "soft_skills": ["Resilience", "Relationship building", "Persuasion"],
        "education_paths": ["Any degree", "Business", "Commerce"],
        "common_tools": ["CRM", "LinkedIn", "Excel"],
        "beginner_skills": ["Lead research", "Outreach emails", "Pitch basics"],
        "future_skills": ["AI Automation", "Data Literacy", "Human-AI Interaction"],
    },
]


FUTURE_SKILLS_CATALOG: list[dict[str, str]] = [
    {"name": "AI Product Management", "summary": "Building and managing products that include AI capabilities, from discovery to evaluation."},
    {"name": "LLM Fundamentals", "summary": "How large language models work, their limits, prompting and context design."},
    {"name": "AI Agents", "summary": "Designing multi-step AI systems that use tools and act autonomously."},
    {"name": "AI Evaluation", "summary": "Testing AI output quality, building eval sets and measuring reliability."},
    {"name": "Data Literacy", "summary": "Reading, questioning and communicating data confidently in any role."},
    {"name": "Product Analytics", "summary": "Defining metrics, measuring behavior and making evidence-based product decisions."},
    {"name": "Responsible AI", "summary": "Fairness, privacy, transparency and safe deployment of AI systems."},
    {"name": "Human-AI Interaction", "summary": "Designing interfaces where people and AI systems collaborate effectively."},
    {"name": "AI Automation", "summary": "Identifying and automating repetitive workflows with AI-assisted tooling."},
    {"name": "Cloud Fundamentals", "summary": "Core cloud concepts and services that modern products run on."},
]


SkillCategory = str  # "Technical" | "Tools" | "Product/Business" | "Soft" | "Domain"


class SkillEntry(TypedDict):
    name: str
    category: SkillCategory
    keywords: list[str]


# Vocabulary the extractor looks for. `keywords` are matched against the
# lemmatised resume text; `name` is the canonical label shown in the UI.
SKILL_LIBRARY: list[SkillEntry] = [
    {"name": "Python", "category": "Technical", "keywords": ["python"]},
    {"name": "SQL", "category": "Technical", "keywords": ["sql"]},
    {"name": "Excel", "category": "Tools", "keywords": ["excel", "spreadsheet", "pivot table"]},
    {"name": "Figma", "category": "Tools", "keywords": ["figma"]},
    {"name": "Git", "category": "Tools", "keywords": ["git", "github", "version control"]},
    {"name": "JavaScript", "category": "Technical", "keywords": ["javascript", "js"]},
    {"name": "TypeScript", "category": "Technical", "keywords": ["typescript"]},
    {"name": "React", "category": "Technical", "keywords": ["react"]},
    {"name": "HTML", "category": "Technical", "keywords": ["html"]},
    {"name": "CSS", "category": "Technical", "keywords": ["css", "styling"]},
    {"name": "Java", "category": "Technical", "keywords": ["java"]},
    {"name": "C++", "category": "Technical", "keywords": ["c++", "cpp"]},
    {"name": "Databases", "category": "Technical", "keywords": ["database", "dbms", "mysql", "postgresql", "postgres", "sqlite", "mongodb"]},
    {"name": "APIs", "category": "Technical", "keywords": ["api", "rest", "endpoint"]},
    {"name": "Data analysis", "category": "Product/Business", "keywords": ["data analysis", "analytics", "analyzed", "analysed", "analysis"]},
    {"name": "Data visualization", "category": "Product/Business", "keywords": ["visualization", "visualisation", "chart", "dashboard", "graph"]},
    {"name": "Statistics", "category": "Technical", "keywords": ["statistics", "statistical", "regression", "hypothesis"]},
    {"name": "Machine learning", "category": "Technical", "keywords": ["machine learning", "ml model", "predictive model"]},
    {"name": "Deep learning", "category": "Technical", "keywords": ["deep learning", "neural network", "pytorch", "tensorflow"]},
    {"name": "Pandas", "category": "Technical", "keywords": ["pandas", "numpy"]},
    {"name": "Tableau", "category": "Tools", "keywords": ["tableau"]},
    {"name": "Power BI", "category": "Tools", "keywords": ["power bi", "powerbi"]},
    {"name": "Data cleaning", "category": "Technical", "keywords": ["data cleaning", "data wrangling", "cleaned data", "preprocessing"]},
    {"name": "Communication", "category": "Soft", "keywords": ["communication", "communicated", "reported progress", "presented findings"]},
    {"name": "Teamwork", "category": "Soft", "keywords": ["teamwork", "team work", "collaborated", "cross-functional"]},
    {"name": "Leadership", "category": "Soft", "keywords": ["leadership", "led ", "coordinated", "mentored", "project lead"]},
    {"name": "Presentation", "category": "Soft", "keywords": ["presentation", "presented", "pitch"]},
    {"name": "Problem solving", "category": "Soft", "keywords": ["problem solving", "problem-solving", "troubleshooting"]},
    {"name": "Project management", "category": "Product/Business", "keywords": ["project management", "milestone", "task breakdown", "roadmap"]},
    {"name": "Agile", "category": "Product/Business", "keywords": ["agile", "scrum", "sprint", "kanban"]},
    {"name": "Jira", "category": "Tools", "keywords": ["jira", "trello", "asana"]},
    {"name": "UI design", "category": "Product/Business", "keywords": ["ui design", "ui/ux", "wireframe", "wireframes", "mockup"]},
    {"name": "Prototyping", "category": "Product/Business", "keywords": ["prototype", "prototyping", "clickable prototype"]},
    {"name": "User research", "category": "Product/Business", "keywords": ["user research", "usability", "user interview", "tested with"]},
    {"name": "Product analytics", "category": "Product/Business", "keywords": ["product analytics", "cohort", "funnel", "retention", "a/b test", "experiment"]},
    {"name": "Marketing", "category": "Domain", "keywords": ["marketing", "seo", "campaign", "social media", "content strategy"]},
    {"name": "Financial modeling", "category": "Domain", "keywords": ["financial model", "valuation", "accounting", "forecast", "budget", "three-statement"]},
    {"name": "Docker", "category": "Tools", "keywords": ["docker", "container"]},
    {"name": "Kubernetes", "category": "Tools", "keywords": ["kubernetes", "k8s"]},
    {"name": "Cloud fundamentals", "category": "Tools", "keywords": ["aws", "azure", "gcp", "cloud", "ec2", "s3"]},
    {"name": "Linux", "category": "Tools", "keywords": ["linux", "bash", "shell script", "unix"]},
    {"name": "Networking", "category": "Domain", "keywords": ["networking", "network", "tcp", "dns", "routing"]},
    {"name": "Security fundamentals", "category": "Domain", "keywords": ["security", "cybersecurity", "encryption", "vulnerability", "siem"]},
    {"name": "CI/CD", "category": "Technical", "keywords": ["ci/cd", "cicd", "jenkins", "github actions", "pipeline"]},
    {"name": "Testing", "category": "Technical", "keywords": ["unit test", "testing", "test case", "qa", "pytest", "jest"]},
    {"name": "Requirements gathering", "category": "Product/Business", "keywords": ["requirements", "user stories", "prd", "specification", "stakeholder interview"]},
    {"name": "Writing", "category": "Soft", "keywords": ["documentation", "wrote", "reported", "copywriting", "report"]},
]
