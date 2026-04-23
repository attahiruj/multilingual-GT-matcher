"""
generate_data.py
Generates synthetic tender documents, business profiles, and gold match labels.
Run once before matcher.py.
"""

import json
import random
from pathlib import Path

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SEED = 42
SECTORS = ["agritech", "healthtech", "fintech", "edtech", "cleantech", "logistics"]
COUNTRIES = ["Rwanda", "Kenya", "Senegal", "DRC", "Ethiopia"]
REGIONS = [
    "East Africa",
    "West Africa",
    "Central Africa",
    "Sub-Saharan Africa",
    "Horn of Africa",
    "Southern Africa",
]
BUDGET_TIERS = [5_000, 25_000, 50_000, 100_000, 250_000, 500_000, 1_000_000]
DEADLINES = [
    "2026-06-01",
    "2026-07-15",
    "2026-09-30",
    "2026-11-01",
    "2027-01-31",
    "2027-03-15",
    "2027-06-30",
    "2027-12-31",
]

ELIGIBILITY_EN = [
    "registered SMEs with at least 2 years of operations",
    "NGOs and cooperatives with proven community impact",
    "startups incorporated in an AU member state",
    "women-led enterprises in rural or peri-urban areas",
    "youth-owned businesses aged 18-35",
    "social enterprises with a measurable development mandate",
]

ELIGIBILITY_FR = [
    "PME enregistrees avec au moins 2 ans d'activite",
    "ONG et cooperatives ayant un impact communautaire prouve",
    "startups constituees dans un etat membre de l'UA",
    "entreprises dirigees par des femmes en zones rurales ou peri-urbaines",
    "entreprises appartenant a des jeunes ages de 18 a 35 ans",
    "entreprises sociales avec un mandat de developpement mesurable",
]

# ---------------------------------------------------------------------------
# Template builders
# ---------------------------------------------------------------------------


def build_en_templates():
    """Return dict mapping sector -> English tender template string."""
    return {
        "agritech": (
            "TITLE: {title}\n\n"
            "SECTOR: {sector}\n\n"
            "BUDGET: USD {budget}\n\n"
            "DEADLINE: {deadline}\n\n"
            "REGION: {region}\n\n"
            "ELIGIBILITY: {eligibility}\n\n"
            "OVERVIEW\n\n"
            "The African Union Commission, through its Agricultural Development Fund, "
            "invites eligible organisations to submit proposals for the promotion of "
            "agricultural technology solutions across smallholder farming communities. "
            "This call targets scalable digital tools, precision farming systems, and "
            "supply-chain innovations that improve food security and farmer incomes in "
            "the designated region. Applicants must demonstrate field-tested prototypes "
            "and partnerships with local farmer cooperatives or extension services.\n\n"
            "SCOPE OF WORK\n\n"
            "Funded activities include pilot deployments of agritech platforms, "
            "capacity-building workshops for smallholder farmers, data collection on "
            "crop yields and market prices, and integration with national agricultural "
            "information systems. Cross-border collaboration between AU member states "
            "is strongly encouraged. Environmental sustainability assessments must be "
            "included in all project designs.\n\n"
            "REPORTING AND COMPLIANCE\n\n"
            "Grantees are required to submit quarterly progress reports, financial "
            "statements audited by a certified public accountant, and a final impact "
            "evaluation report within 30 days of project closure. All data collected "
            "under this grant must comply with the AU Data Policy Framework."
        ),
        "healthtech": (
            "TITLE: {title}\n\n"
            "SECTOR: {sector}\n\n"
            "BUDGET: USD {budget}\n\n"
            "DEADLINE: {deadline}\n\n"
            "REGION: {region}\n\n"
            "ELIGIBILITY: {eligibility}\n\n"
            "OVERVIEW\n\n"
            "This tender is issued under the Africa Health Initiative to accelerate "
            "the deployment of digital health solutions in underserved communities. "
            "Priority is given to telemedicine platforms, electronic health record "
            "systems, disease surveillance tools, and mobile health interventions "
            "that strengthen primary healthcare delivery at the community level.\n\n"
            "SCOPE OF WORK\n\n"
            "Successful applicants will deploy health technology solutions at a "
            "minimum of five community health centres, train local health workers, "
            "integrate with national health information systems, and conduct outcome "
            "evaluations measuring patient reach, diagnostic accuracy, and cost per "
            "consultation. Data interoperability with WHO standards is mandatory.\n\n"
            "REPORTING AND COMPLIANCE\n\n"
            "All funded organisations must obtain ethical clearance from the relevant "
            "national health authority prior to implementation. Bi-annual reports, "
            "real-time dashboards shared with the contracting authority, and an "
            "independent mid-term review are required deliverables."
        ),
        "fintech": (
            "TITLE: {title}\n\n"
            "SECTOR: {sector}\n\n"
            "BUDGET: USD {budget}\n\n"
            "DEADLINE: {deadline}\n\n"
            "REGION: {region}\n\n"
            "ELIGIBILITY: {eligibility}\n\n"
            "OVERVIEW\n\n"
            "The Pan-African Financial Inclusion Programme invites proposals for "
            "innovative financial technology solutions targeting unbanked and "
            "underbanked populations. Areas of interest include mobile money "
            "ecosystems, digital credit scoring, remittance cost reduction, and "
            "blockchain-based identity verification for financial access.\n\n"
            "SCOPE OF WORK\n\n"
            "Applicants must demonstrate regulatory compliance in at least one AU "
            "member state and a roadmap for multi-country expansion. Proposed "
            "solutions should be accessible on feature phones, require minimal data "
            "connectivity, and incorporate robust fraud prevention mechanisms. "
            "Partnerships with licensed financial institutions are required.\n\n"
            "REPORTING AND COMPLIANCE\n\n"
            "Funded entities must provide transaction volume reports monthly, "
            "undergo annual third-party security audits, and participate in the "
            "programme's shared learning network. Intellectual property developed "
            "under this grant must be licensed under open-source terms for "
            "non-commercial use within AU member states."
        ),
        "edtech": (
            "TITLE: {title}\n\n"
            "SECTOR: {sector}\n\n"
            "BUDGET: USD {budget}\n\n"
            "DEADLINE: {deadline}\n\n"
            "REGION: {region}\n\n"
            "ELIGIBILITY: {eligibility}\n\n"
            "OVERVIEW\n\n"
            "The Continental Education Technology Fund supports organisations "
            "developing and deploying learning technology solutions that improve "
            "educational outcomes for out-of-school children, adult learners, and "
            "vocational training programmes across the continent. Multilingual "
            "content in indigenous and official AU languages is a requirement.\n\n"
            "SCOPE OF WORK\n\n"
            "Funded projects must cover curriculum design, technology platform "
            "development or adaptation, teacher training, and learning outcome "
            "assessment. Offline-first design is mandatory for low-connectivity "
            "environments. Projects must demonstrate gender parity in beneficiary "
            "reach and include learners with disabilities.\n\n"
            "REPORTING AND COMPLIANCE\n\n"
            "Grantees submit learning outcome data through the AU Education "
            "Management Information System, provide semi-annual narrative reports, "
            "and participate in a peer-review cohort with other funded organisations. "
            "An external evaluation at project close is mandatory."
        ),
        "cleantech": (
            "TITLE: {title}\n\n"
            "SECTOR: {sector}\n\n"
            "BUDGET: USD {budget}\n\n"
            "DEADLINE: {deadline}\n\n"
            "REGION: {region}\n\n"
            "ELIGIBILITY: {eligibility}\n\n"
            "OVERVIEW\n\n"
            "Issued under the Africa Climate Action Facility, this grant supports "
            "clean technology enterprises delivering renewable energy access, "
            "energy efficiency solutions, waste management innovations, and "
            "climate adaptation technologies to rural and peri-urban communities. "
            "Alignment with the Paris Agreement and AU Agenda 2063 is required.\n\n"
            "SCOPE OF WORK\n\n"
            "Projects must install or expand clean energy infrastructure serving "
            "a minimum of 500 households or equivalent productive-use customers, "
            "provide technical maintenance training to community operators, "
            "document avoided carbon emissions, and establish revenue models "
            "ensuring operational sustainability beyond the grant period.\n\n"
            "REPORTING AND COMPLIANCE\n\n"
            "Carbon accounting must follow the Gold Standard methodology. "
            "Quarterly energy output reports, annual third-party audits, and "
            "a final climate impact assessment are required. All assets procured "
            "must meet international safety and environmental standards."
        ),
        "logistics": (
            "TITLE: {title}\n\n"
            "SECTOR: {sector}\n\n"
            "BUDGET: USD {budget}\n\n"
            "DEADLINE: {deadline}\n\n"
            "REGION: {region}\n\n"
            "ELIGIBILITY: {eligibility}\n\n"
            "OVERVIEW\n\n"
            "The African Trade and Logistics Modernisation Fund issues this tender "
            "to support technology-driven improvements in cross-border trade, "
            "last-mile delivery, cold-chain management, and port or customs "
            "clearance automation. Priority is given to solutions that reduce "
            "trade costs for SMEs and informal traders in intra-African commerce.\n\n"
            "SCOPE OF WORK\n\n"
            "Funded organisations will deploy logistics platforms integrated with "
            "at least two national single-window trade systems, pilot last-mile "
            "delivery innovations in one or more underserved corridors, and "
            "provide capacity-building for SME exporters. Interoperability with "
            "the African Continental Free Trade Area digital infrastructure is "
            "expected.\n\n"
            "REPORTING AND COMPLIANCE\n\n"
            "Monthly shipment volume and cost-reduction metrics must be submitted "
            "to the contracting authority. Independent logistics audits are "
            "required bi-annually. All sub-contracted carriers must comply with "
            "AU road and air safety regulations."
        ),
    }


def build_fr_templates():
    """Return dict mapping sector -> French tender template string."""
    return {
        "agritech": (
            "TITRE: {title}\n\n"
            "SECTEUR: {sector}\n\n"
            "BUDGET: USD {budget}\n\n"
            "DATE LIMITE: {deadline}\n\n"
            "REGION: {region}\n\n"
            "ELIGIBILITE: {eligibility}\n\n"
            "APERCU\n\n"
            "La Commission de l'Union africaine, par l'intermediaire de son Fonds "
            "de developpement agricole, invite les organisations eligibles a "
            "soumettre des propositions pour la promotion de solutions technologiques "
            "agricoles au sein des communautes d'agriculteurs familiaux. Cet appel "
            "cible les outils numeriques evolutifs, les systemes d'agriculture de "
            "precision et les innovations de chaine d'approvisionnement qui "
            "ameliorent la securite alimentaire et les revenus des agriculteurs "
            "dans la region designe. Les candidats doivent presenter des prototypes "
            "testes sur le terrain.\n\n"
            "PORTEE DES TRAVAUX\n\n"
            "Les activites financees comprennent le deploiement pilote de plateformes "
            "agritech, des ateliers de renforcement des capacites pour les "
            "agriculteurs, la collecte de donnees sur les rendements et les prix du "
            "marche, et l'integration avec les systemes nationaux d'information "
            "agricole. La collaboration transfrontaliere entre les Etats membres "
            "de l'UA est fortement encouragee.\n\n"
            "RAPPORTS ET CONFORMITE\n\n"
            "Les beneficiaires sont tenus de soumettre des rapports d'avancement "
            "trimestriels, des etats financiers audites et un rapport final "
            "d'evaluation de l'impact dans les 30 jours suivant la cloture du "
            "projet. Toutes les donnees collectees doivent respecter le Cadre "
            "de politique des donnees de l'UA."
        ),
        "healthtech": (
            "TITRE: {title}\n\n"
            "SECTEUR: {sector}\n\n"
            "BUDGET: USD {budget}\n\n"
            "DATE LIMITE: {deadline}\n\n"
            "REGION: {region}\n\n"
            "ELIGIBILITE: {eligibility}\n\n"
            "APERCU\n\n"
            "Cet appel d'offres est emis dans le cadre de l'Initiative africaine "
            "pour la sante afin d'accelerer le deploiement de solutions de sante "
            "numerique dans les communautes mal desservies. La priorite est donnee "
            "aux plateformes de telemedecine, aux systemes de dossiers de sante "
            "electroniques, aux outils de surveillance des maladies et aux "
            "interventions de sante mobile renforçant les soins de sante primaires.\n\n"
            "PORTEE DES TRAVAUX\n\n"
            "Les candidats retenus deploieront des solutions dans au minimum cinq "
            "centres de sante communautaires, formeront les agents de sante locaux, "
            "assureront l'integration avec les systemes nationaux d'information "
            "sanitaire et conduiront des evaluations mesurant la portee des "
            "patients et le cout par consultation. L'interoperabilite avec les "
            "normes OMS est obligatoire.\n\n"
            "RAPPORTS ET CONFORMITE\n\n"
            "Toutes les organisations financees doivent obtenir une autorisation "
            "ethique de l'autorite sanitaire nationale avant la mise en oeuvre. "
            "Des rapports biannuels, des tableaux de bord en temps reel et une "
            "revue a mi-parcours independante sont des livrables obligatoires."
        ),
        "fintech": (
            "TITRE: {title}\n\n"
            "SECTEUR: {sector}\n\n"
            "BUDGET: USD {budget}\n\n"
            "DATE LIMITE: {deadline}\n\n"
            "REGION: {region}\n\n"
            "ELIGIBILITE: {eligibility}\n\n"
            "APERCU\n\n"
            "Le Programme panafricain d'inclusion financiere invite les candidats "
            "a proposer des solutions de technologie financiere innovantes ciblant "
            "les populations non bancarisees et sous-bancarisees. Les domaines "
            "d'interet comprennent les ecosystemes d'argent mobile, la notation de "
            "credit numerique, la reduction des couts de transfert de fonds et la "
            "verification d'identite pour l'acces financier.\n\n"
            "PORTEE DES TRAVAUX\n\n"
            "Les candidats doivent demontrer la conformite reglementaire dans au "
            "moins un Etat membre de l'UA et une feuille de route pour l'expansion "
            "multi-pays. Les solutions proposees doivent etre accessibles sur "
            "les telephones basiques, necessiter une connectivite minimale et "
            "incorporer des mecanismes robustes de prevention de la fraude.\n\n"
            "RAPPORTS ET CONFORMITE\n\n"
            "Les entites financees doivent fournir des rapports mensuels sur le "
            "volume des transactions, subir des audits de securite annuels par "
            "des tiers et participer au reseau d'apprentissage partage du "
            "programme. La propriete intellectuelle developpee doit etre "
            "concedee sous licence open source pour une utilisation non "
            "commerciale dans les Etats membres de l'UA."
        ),
        "edtech": (
            "TITRE: {title}\n\n"
            "SECTEUR: {sector}\n\n"
            "BUDGET: USD {budget}\n\n"
            "DATE LIMITE: {deadline}\n\n"
            "REGION: {region}\n\n"
            "ELIGIBILITE: {eligibility}\n\n"
            "APERCU\n\n"
            "Le Fonds continental pour la technologie educative soutient les "
            "organisations qui developpent et deploient des solutions "
            "d'apprentissage ameliorant les resultats educatifs pour les enfants "
            "non scolarises, les apprenants adultes et les programmes de formation "
            "professionnelle. Le contenu multilingue en langues autochtones et "
            "officielles de l'UA est une exigence.\n\n"
            "PORTEE DES TRAVAUX\n\n"
            "Les projets finances doivent couvrir la conception des programmes "
            "d'etudes, le developpement de plateformes technologiques, la "
            "formation des enseignants et l'evaluation des resultats "
            "d'apprentissage. La conception hors ligne est obligatoire pour "
            "les environnements a faible connectivite. Les projets doivent "
            "demontrer la parite entre les sexes dans la portee des beneficiaires.\n\n"
            "RAPPORTS ET CONFORMITE\n\n"
            "Les beneficiaires soumettent les donnees de resultats d'apprentissage "
            "via le Systeme de gestion de l'information educative de l'UA, "
            "fournissent des rapports narratifs semi-annuels et participent a "
            "un groupe de pairs. Une evaluation externe en fin de projet est "
            "obligatoire."
        ),
        "cleantech": (
            "TITRE: {title}\n\n"
            "SECTEUR: {sector}\n\n"
            "BUDGET: USD {budget}\n\n"
            "DATE LIMITE: {deadline}\n\n"
            "REGION: {region}\n\n"
            "ELIGIBILITE: {eligibility}\n\n"
            "APERCU\n\n"
            "Emis dans le cadre du Fonds africain d'action climatique, cette "
            "subvention soutient les entreprises de technologies propres qui "
            "fournissent un acces a l'energie renouvelable, des solutions "
            "d'efficacite energetique, des innovations dans la gestion des "
            "dechets et des technologies d'adaptation climatique aux communautes "
            "rurales et peri-urbaines. L'alignement sur l'Accord de Paris et "
            "l'Agenda 2063 de l'UA est requis.\n\n"
            "PORTEE DES TRAVAUX\n\n"
            "Les projets doivent installer ou etendre des infrastructures "
            "d'energie propre desservant au minimum 500 menages, fournir une "
            "formation technique aux operateurs communautaires, documenter "
            "les emissions de carbone evitees et etablir des modeles de "
            "revenus assurant la durabilite operationnelle.\n\n"
            "RAPPORTS ET CONFORMITE\n\n"
            "La comptabilite carbone doit suivre la methodologie Gold Standard. "
            "Des rapports trimestriels sur la production d'energie, des audits "
            "annuels par des tiers et une evaluation finale de l'impact "
            "climatique sont requis."
        ),
        "logistics": (
            "TITRE: {title}\n\n"
            "SECTEUR: {sector}\n\n"
            "BUDGET: USD {budget}\n\n"
            "DATE LIMITE: {deadline}\n\n"
            "REGION: {region}\n\n"
            "ELIGIBILITE: {eligibility}\n\n"
            "APERCU\n\n"
            "Le Fonds de modernisation du commerce et de la logistique africains "
            "lance cet appel d'offres pour soutenir les ameliorations "
            "technologiques du commerce transfrontalier, de la livraison du "
            "dernier kilometre, de la gestion de la chaine du froid et de "
            "l'automatisation des douanes. La priorite est donnee aux solutions "
            "reduisant les couts commerciaux pour les PME dans le commerce "
            "intra-africain.\n\n"
            "PORTEE DES TRAVAUX\n\n"
            "Les organisations financees deploieront des plateformes logistiques "
            "integrees avec au moins deux systemes nationaux de guichet unique "
            "commercial, piloteront des innovations de livraison du dernier "
            "kilometre et fourniront un renforcement des capacites pour les "
            "exportateurs PME. L'interoperabilite avec l'infrastructure "
            "numerique de la ZLECAf est attendue.\n\n"
            "RAPPORTS ET CONFORMITE\n\n"
            "Les indicateurs mensuels de volume d'expedition et de reduction "
            "des couts doivent etre soumis a l'autorite contractante. Des "
            "audits logistiques independants sont requis biannuellement. "
            "Tous les transporteurs sous-traites doivent respecter les "
            "reglementations routieres et aeriennes de l'UA."
        ),
    }


# ---------------------------------------------------------------------------
# Tender generation
# ---------------------------------------------------------------------------

TITLE_PREFIX_EN = {
    "agritech": "Call for Proposals: Digital Agriculture Innovation Grant",
    "healthtech": "Request for Applications: Community Digital Health Initiative",
    "fintech": "Open Call: Financial Inclusion Technology Programme",
    "edtech": "Grant Opportunity: Education Technology Deployment Fund",
    "cleantech": "Tender Notice: Clean Energy Access and Climate Resilience",
    "logistics": "Procurement Notice: Trade Logistics Technology Modernisation",
}

TITLE_PREFIX_FR = {
    "agritech": "Appel a propositions: Subvention Innovation Agriculture Numerique",
    "healthtech": "Appel a candidatures: Initiative Sante Numerique Communautaire",
    "fintech": "Appel ouvert: Programme Technologie d'Inclusion Financiere",
    "edtech": "Opportunite de subvention: Fonds Deploiement Technologie Educative",
    "cleantech": "Avis d'appel d'offres: Acces Energie Propre et Resilience Climatique",
    "logistics": "Avis de marche: Modernisation Technologie Logistique Commerciale",
}


def generate_tenders(rng, tenders_dir, en_templates, fr_templates):
    """Generate 40 tender .txt files and return their metadata list."""
    tenders_dir.mkdir(parents=True, exist_ok=True)
    metadata = []

    for i in range(40):
        lang = "en" if i < 24 else "fr"
        sector = rng.choice(SECTORS)
        budget = int(rng.choice(BUDGET_TIERS))
        deadline = rng.choice(DEADLINES)
        region = rng.choice(REGIONS)
        eligibility = rng.choice(ELIGIBILITY_EN if lang == "en" else ELIGIBILITY_FR)

        if lang == "en":
            title = TITLE_PREFIX_EN[sector] + " " + str(2026 + (i % 3))
            template = en_templates[sector]
        else:
            title = TITLE_PREFIX_FR[sector] + " " + str(2026 + (i % 3))
            template = fr_templates[sector]

        text = template.format(
            title=title,
            sector=sector,
            budget=f"{budget:,}",
            deadline=deadline,
            region=region,
            eligibility=eligibility,
        )

        tender_id = f"tender_{i:03d}"
        filepath = tenders_dir / f"{tender_id}.txt"
        filepath.write_text(text, encoding="utf-8")

        metadata.append(
            {
                "tender_id": tender_id,
                "language": lang,
                "sector": sector,
                "budget_usd": budget,
                "deadline": deadline,
                "region": region,
                "eligibility": eligibility,
                "title": title,
            }
        )

    return metadata


# ---------------------------------------------------------------------------
# Profile generation
# ---------------------------------------------------------------------------

NEEDS_TEXT = {
    "P01": "We develop smartphone apps to help smallholder farmers track crop yields and connect to markets.",
    "P02": "We operate mobile clinics and telemedicine services for remote communities in East Africa.",
    "P03": "We provide mobile money and digital credit solutions to unbanked micro-entrepreneurs.",
    "P04": "We create offline-first e-learning platforms for out-of-school children in francophone Africa.",
    "P05": "We install solar mini-grids and cookstove solutions for rural households.",
    "P06": "We run a last-mile logistics network connecting smallholder farmers to urban wholesale markets.",
    "P07": "We build drone-based crop monitoring and precision irrigation systems for cooperatives.",
    "P08": "We deploy community health worker apps and disease surveillance dashboards.",
    "P09": "We develop blockchain-based remittance rails reducing transfer costs for diaspora communities.",
    "P10": "We create bilingual digital tutoring platforms for primary school learners in Rwanda.",
}

PAST_FUNDING = {
    "P01": "USAID Feed the Future 2023",
    "P02": "Gates Foundation 2022",
    "P03": "Mastercard Foundation 2023",
    "P04": "UNESCO 2022",
    "P05": "GSMA Mobile for Development 2023",
    "P06": "AfDB SheTrades 2022",
    "P07": "AGRA 2023",
    "P08": "CDC Group 2022",
    "P09": "IFC Venture Lab 2023",
    "P10": "UNICEF Innovation Fund 2022",
}


def generate_profiles(data_dir):
    """Write profiles.json with the fixed 10-profile table and return list of dicts."""
    data_dir.mkdir(parents=True, exist_ok=True)

    profiles = [
        {
            "id": "P01",
            "sector": "agritech",
            "country": "Rwanda",
            "employees": 12,
            "languages": ["en"],
            "needs_text": NEEDS_TEXT["P01"],
            "past_funding": PAST_FUNDING["P01"],
        },
        {
            "id": "P02",
            "sector": "healthtech",
            "country": "Kenya",
            "employees": 30,
            "languages": ["en", "fr"],
            "needs_text": NEEDS_TEXT["P02"],
            "past_funding": PAST_FUNDING["P02"],
        },
        {
            "id": "P03",
            "sector": "fintech",
            "country": "Senegal",
            "employees": 8,
            "languages": ["fr"],
            "needs_text": NEEDS_TEXT["P03"],
            "past_funding": PAST_FUNDING["P03"],
        },
        {
            "id": "P04",
            "sector": "edtech",
            "country": "DRC",
            "employees": 15,
            "languages": ["fr"],
            "needs_text": NEEDS_TEXT["P04"],
            "past_funding": PAST_FUNDING["P04"],
        },
        {
            "id": "P05",
            "sector": "cleantech",
            "country": "Ethiopia",
            "employees": 20,
            "languages": ["en"],
            "needs_text": NEEDS_TEXT["P05"],
            "past_funding": PAST_FUNDING["P05"],
        },
        {
            "id": "P06",
            "sector": "logistics",
            "country": "Rwanda",
            "employees": 25,
            "languages": ["en"],
            "needs_text": NEEDS_TEXT["P06"],
            "past_funding": PAST_FUNDING["P06"],
        },
        {
            "id": "P07",
            "sector": "agritech",
            "country": "Kenya",
            "employees": 10,
            "languages": ["en"],
            "needs_text": NEEDS_TEXT["P07"],
            "past_funding": PAST_FUNDING["P07"],
        },
        {
            "id": "P08",
            "sector": "healthtech",
            "country": "Senegal",
            "employees": 18,
            "languages": ["fr"],
            "needs_text": NEEDS_TEXT["P08"],
            "past_funding": PAST_FUNDING["P08"],
        },
        {
            "id": "P09",
            "sector": "fintech",
            "country": "Ethiopia",
            "employees": 6,
            "languages": ["en"],
            "needs_text": NEEDS_TEXT["P09"],
            "past_funding": PAST_FUNDING["P09"],
        },
        {
            "id": "P10",
            "sector": "edtech",
            "country": "Rwanda",
            "employees": 22,
            "languages": ["en", "fr"],
            "needs_text": NEEDS_TEXT["P10"],
            "past_funding": PAST_FUNDING["P10"],
        },
    ]

    out_path = data_dir / "profiles.json"
    out_path.write_text(
        json.dumps(profiles, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return profiles


# ---------------------------------------------------------------------------
# Gold match generation
# ---------------------------------------------------------------------------

COUNTRY_TO_REGION = {
    "Rwanda": ["East Africa", "Sub-Saharan Africa"],
    "Kenya": ["East Africa", "Sub-Saharan Africa", "Horn of Africa"],
    "Senegal": ["West Africa", "Sub-Saharan Africa"],
    "DRC": ["Central Africa", "Sub-Saharan Africa"],
    "Ethiopia": ["Horn of Africa", "Sub-Saharan Africa", "East Africa"],
}


def _score_pair(profile, tender):
    """Return expert score for a (profile, tender) pair."""
    score = 0

    if profile["sector"] == tender["sector"]:
        score += 3

    profile_regions = COUNTRY_TO_REGION.get(profile["country"], [])
    if tender["region"] in profile_regions:
        score += 2

    profile_keywords = set(profile["needs_text"].lower().split())
    combined = (tender["eligibility"] + " " + tender["title"]).lower()
    if any(kw in combined for kw in profile_keywords):
        score += 1

    return score


def generate_gold_matches(profiles, tender_meta, data_dir):
    """
    Score every (profile x tender) pair, pick top 3 per profile,
    apply FR-only language swap, and write gold_matches.csv.
    Returns the DataFrame.
    """
    rows = []

    for profile in profiles:
        scored = []
        for tender in tender_meta:
            score = _score_pair(profile, tender)
            scored.append((score, tender["budget_usd"], tender["tender_id"], tender))

        # Deterministic sort: highest score, highest budget, then tender_id ascending
        scored.sort(key=lambda x: (-x[0], -x[1], x[2]))

        top10 = scored[:10]
        top3 = list(top10[:3])

        # Language-aware swap for FR-only profiles
        if profile["languages"] == ["fr"]:
            top3_langs = [t[3]["language"] for t in top3]
            if all(lang == "en" for lang in top3_langs):
                # find first FR tender in top10 beyond rank 2
                fr_replacement = None
                for entry in top10[3:]:
                    if entry[3]["language"] == "fr":
                        fr_replacement = entry
                        break
                if fr_replacement is not None:
                    top3[2] = fr_replacement

        for rank, entry in enumerate(top3, start=1):
            score_val, _, tid, tender = entry
            rows.append(
                {
                    "profile_id": profile["id"],
                    "tender_id": tid,
                    "rank": rank,
                    "expert_score": score_val,
                }
            )

    df = pd.DataFrame(rows)
    assert len(df) == 30, f"Expected 30 gold rows, got {len(df)}"

    out_path = data_dir / "gold_matches.csv"
    df.to_csv(out_path, index=False)
    return df


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    base = Path(__file__).parent
    tenders_dir = base / "tenders"
    data_dir = base / "data"

    rng_std = random.Random(SEED)
    rng_np = np.random.default_rng(SEED)

    # Use a reproducible choice wrapper over numpy rng for uniform list picks
    class SeededRNG:
        def __init__(self, np_rng):
            self._rng = np_rng

        def choice(self, seq):
            return seq[int(self._rng.integers(0, len(seq)))]

    rng = SeededRNG(rng_np)

    en_templates = build_en_templates()
    fr_templates = build_fr_templates()

    tender_meta = generate_tenders(rng, tenders_dir, en_templates, fr_templates)
    profiles = generate_profiles(data_dir)
    gold_df = generate_gold_matches(profiles, tender_meta, data_dir)

    en_count = sum(1 for t in tender_meta if t["language"] == "en")
    fr_count = sum(1 for t in tender_meta if t["language"] == "fr")
    sectors_present = set(t["sector"] for t in tender_meta)

    assert en_count == 24, f"Expected 24 EN tenders, got {en_count}"
    assert fr_count == 16, f"Expected 16 FR tenders, got {fr_count}"
    assert sectors_present == set(SECTORS), (
        f"Missing sectors: {set(SECTORS) - sectors_present}"
    )
    assert len(profiles) == 10, f"Expected 10 profiles, got {len(profiles)}"
    assert len(gold_df) == 30, f"Expected 30 gold rows, got {len(gold_df)}"

    print(
        f"EN={en_count}, FR={fr_count} | Sectors all present | 10 profiles | 30 gold rows"
    )


if __name__ == "__main__":
    main()
