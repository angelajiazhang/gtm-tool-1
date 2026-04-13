"""
F500 target companies filtered to industries with:
- High document volume and repetitive, judgment-intensive workflows
- Strong ROI case for domain-specific AI
- Post-training value (proprietary language, contracts, processes)

Industries: Financial Services, Insurance, Healthcare, Technology (Enterprise),
            Professional Services, Defense/Government, Energy/Utilities, Telecom
"""

F500_TARGETS = [
    # ── Financial Services ────────────────────────────────────────────────────
    {"name": "JPMorgan Chase", "industry": "Financial Services", "hq": "New York, NY", "website": "jpmorganchase.com"},
    {"name": "Bank of America", "industry": "Financial Services", "hq": "Charlotte, NC", "website": "bankofamerica.com"},
    {"name": "Citigroup", "industry": "Financial Services", "hq": "New York, NY", "website": "citigroup.com"},
    {"name": "Wells Fargo", "industry": "Financial Services", "hq": "San Francisco, CA", "website": "wellsfargo.com"},
    {"name": "Goldman Sachs", "industry": "Financial Services", "hq": "New York, NY", "website": "goldmansachs.com"},
    {"name": "Morgan Stanley", "industry": "Financial Services", "hq": "New York, NY", "website": "morganstanley.com"},
    {"name": "American Express", "industry": "Financial Services", "hq": "New York, NY", "website": "americanexpress.com"},
    {"name": "Capital One Financial", "industry": "Financial Services", "hq": "McLean, VA", "website": "capitalone.com"},
    {"name": "US Bancorp", "industry": "Financial Services", "hq": "Minneapolis, MN", "website": "usbank.com"},
    {"name": "Charles Schwab", "industry": "Financial Services", "hq": "Westlake, TX", "website": "schwab.com"},
    {"name": "Visa", "industry": "Financial Services", "hq": "San Francisco, CA", "website": "visa.com"},
    {"name": "Mastercard", "industry": "Financial Services", "hq": "Purchase, NY", "website": "mastercard.com"},
    {"name": "BlackRock", "industry": "Financial Services", "hq": "New York, NY", "website": "blackrock.com"},
    {"name": "State Street", "industry": "Financial Services", "hq": "Boston, MA", "website": "statestreet.com"},
    {"name": "Truist Financial", "industry": "Financial Services", "hq": "Charlotte, NC", "website": "truist.com"},
    {"name": "PNC Financial Services", "industry": "Financial Services", "hq": "Pittsburgh, PA", "website": "pnc.com"},
    {"name": "T. Rowe Price", "industry": "Financial Services", "hq": "Baltimore, MD", "website": "troweprice.com"},
    {"name": "Moody's Corporation", "industry": "Financial Services", "hq": "New York, NY", "website": "moodys.com"},
    {"name": "S&P Global", "industry": "Financial Services", "hq": "New York, NY", "website": "spglobal.com"},
    {"name": "Intercontinental Exchange", "industry": "Financial Services", "hq": "Atlanta, GA", "website": "theice.com"},

    # ── Insurance ─────────────────────────────────────────────────────────────
    {"name": "Berkshire Hathaway", "industry": "Insurance", "hq": "Omaha, NE", "website": "berkshirehathaway.com"},
    {"name": "MetLife", "industry": "Insurance", "hq": "New York, NY", "website": "metlife.com"},
    {"name": "Prudential Financial", "industry": "Insurance", "hq": "Newark, NJ", "website": "prudential.com"},
    {"name": "Allstate", "industry": "Insurance", "hq": "Northbrook, IL", "website": "allstate.com"},
    {"name": "Hartford Financial Services", "industry": "Insurance", "hq": "Hartford, CT", "website": "thehartford.com"},
    {"name": "Travelers Companies", "industry": "Insurance", "hq": "New York, NY", "website": "travelers.com"},
    {"name": "Progressive", "industry": "Insurance", "hq": "Mayfield Village, OH", "website": "progressive.com"},
    {"name": "Aflac", "industry": "Insurance", "hq": "Columbus, GA", "website": "aflac.com"},
    {"name": "Lincoln National", "industry": "Insurance", "hq": "Radnor, PA", "website": "lincolnfinancial.com"},
    {"name": "Principal Financial Group", "industry": "Insurance", "hq": "Des Moines, IA", "website": "principal.com"},
    {"name": "Unum Group", "industry": "Insurance", "hq": "Chattanooga, TN", "website": "unum.com"},
    {"name": "Markel Group", "industry": "Insurance", "hq": "Glen Allen, VA", "website": "markel.com"},
    {"name": "W.R. Berkley", "industry": "Insurance", "hq": "Greenwich, CT", "website": "wrberkley.com"},

    # ── Insurance / Healthcare (Managed Care) ─────────────────────────────────
    {"name": "UnitedHealth Group", "industry": "Insurance / Healthcare", "hq": "Minnetonka, MN", "website": "unitedhealthgroup.com"},
    {"name": "Cigna", "industry": "Insurance / Healthcare", "hq": "Bloomfield, CT", "website": "cigna.com"},
    {"name": "Elevance Health", "industry": "Insurance / Healthcare", "hq": "Indianapolis, IN", "website": "elevancehealth.com"},
    {"name": "Humana", "industry": "Insurance / Healthcare", "hq": "Louisville, KY", "website": "humana.com"},
    {"name": "Centene", "industry": "Insurance / Healthcare", "hq": "St. Louis, MO", "website": "centene.com"},
    {"name": "Molina Healthcare", "industry": "Insurance / Healthcare", "hq": "Long Beach, CA", "website": "molinahealthcare.com"},

    # ── Healthcare ────────────────────────────────────────────────────────────
    {"name": "CVS Health", "industry": "Healthcare", "hq": "Woonsocket, RI", "website": "cvshealth.com"},
    {"name": "McKesson", "industry": "Healthcare", "hq": "Irving, TX", "website": "mckesson.com"},
    {"name": "AmerisourceBergen", "industry": "Healthcare", "hq": "Conshohocken, PA", "website": "amerisourcebergen.com"},
    {"name": "Cardinal Health", "industry": "Healthcare", "hq": "Dublin, OH", "website": "cardinalhealth.com"},
    {"name": "Johnson & Johnson", "industry": "Healthcare", "hq": "New Brunswick, NJ", "website": "jnj.com"},
    {"name": "Pfizer", "industry": "Healthcare / Pharma", "hq": "New York, NY", "website": "pfizer.com"},
    {"name": "Merck", "industry": "Healthcare / Pharma", "hq": "Rahway, NJ", "website": "merck.com"},
    {"name": "AbbVie", "industry": "Healthcare / Pharma", "hq": "North Chicago, IL", "website": "abbvie.com"},
    {"name": "Eli Lilly", "industry": "Healthcare / Pharma", "hq": "Indianapolis, IN", "website": "lilly.com"},
    {"name": "Bristol-Myers Squibb", "industry": "Healthcare / Pharma", "hq": "Princeton, NJ", "website": "bms.com"},
    {"name": "Abbott Laboratories", "industry": "Healthcare", "hq": "North Chicago, IL", "website": "abbott.com"},
    {"name": "Medtronic", "industry": "Healthcare", "hq": "Dublin, Ireland", "website": "medtronic.com"},
    {"name": "HCA Healthcare", "industry": "Healthcare", "hq": "Nashville, TN", "website": "hcahealthcare.com"},
    {"name": "DaVita", "industry": "Healthcare", "hq": "Denver, CO", "website": "davita.com"},
    {"name": "Baxter International", "industry": "Healthcare", "hq": "Deerfield, IL", "website": "baxter.com"},
    {"name": "Becton Dickinson", "industry": "Healthcare", "hq": "Franklin Lakes, NJ", "website": "bd.com"},

    # ── Technology (Enterprise) ───────────────────────────────────────────────
    {"name": "Microsoft", "industry": "Technology", "hq": "Redmond, WA", "website": "microsoft.com"},
    {"name": "Alphabet (Google)", "industry": "Technology", "hq": "Mountain View, CA", "website": "abc.xyz"},
    {"name": "Amazon", "industry": "Technology", "hq": "Seattle, WA", "website": "amazon.com"},
    {"name": "Meta Platforms", "industry": "Technology", "hq": "Menlo Park, CA", "website": "meta.com"},
    {"name": "IBM", "industry": "Technology", "hq": "Armonk, NY", "website": "ibm.com"},
    {"name": "Dell Technologies", "industry": "Technology", "hq": "Round Rock, TX", "website": "dell.com"},
    {"name": "HP Inc", "industry": "Technology", "hq": "Palo Alto, CA", "website": "hp.com"},
    {"name": "Hewlett Packard Enterprise", "industry": "Technology", "hq": "Houston, TX", "website": "hpe.com"},
    {"name": "Oracle", "industry": "Technology", "hq": "Austin, TX", "website": "oracle.com"},
    {"name": "Salesforce", "industry": "Technology", "hq": "San Francisco, CA", "website": "salesforce.com"},
    {"name": "Cisco Systems", "industry": "Technology", "hq": "San Jose, CA", "website": "cisco.com"},
    {"name": "Intel", "industry": "Technology", "hq": "Santa Clara, CA", "website": "intel.com"},
    {"name": "Qualcomm", "industry": "Technology", "hq": "San Diego, CA", "website": "qualcomm.com"},

    # ── Professional Services / Consulting ────────────────────────────────────
    {"name": "Accenture", "industry": "Professional Services", "hq": "Dublin, Ireland", "website": "accenture.com"},
    {"name": "Cognizant Technology Solutions", "industry": "Professional Services", "hq": "Teaneck, NJ", "website": "cognizant.com"},
    {"name": "Leidos Holdings", "industry": "Professional Services", "hq": "Reston, VA", "website": "leidos.com"},
    {"name": "Booz Allen Hamilton", "industry": "Professional Services", "hq": "McLean, VA", "website": "boozallen.com"},
    {"name": "SAIC", "industry": "Professional Services", "hq": "Reston, VA", "website": "saic.com"},
    {"name": "Gartner", "industry": "Professional Services", "hq": "Stamford, CT", "website": "gartner.com"},
    {"name": "ManpowerGroup", "industry": "Professional Services", "hq": "Milwaukee, WI", "website": "manpowergroup.com"},

    # ── Defense / Aerospace ───────────────────────────────────────────────────
    {"name": "Lockheed Martin", "industry": "Defense / Aerospace", "hq": "Bethesda, MD", "website": "lockheedmartin.com"},
    {"name": "RTX (Raytheon)", "industry": "Defense / Aerospace", "hq": "Arlington, VA", "website": "rtx.com"},
    {"name": "Boeing", "industry": "Defense / Aerospace", "hq": "Arlington, VA", "website": "boeing.com"},
    {"name": "General Dynamics", "industry": "Defense / Aerospace", "hq": "Reston, VA", "website": "gd.com"},
    {"name": "Northrop Grumman", "industry": "Defense / Aerospace", "hq": "Falls Church, VA", "website": "northropgrumman.com"},
    {"name": "L3Harris Technologies", "industry": "Defense / Aerospace", "hq": "Melbourne, FL", "website": "l3harris.com"},

    # ── Energy / Utilities ────────────────────────────────────────────────────
    {"name": "ExxonMobil", "industry": "Energy", "hq": "Spring, TX", "website": "exxonmobil.com"},
    {"name": "Chevron", "industry": "Energy", "hq": "San Ramon, CA", "website": "chevron.com"},
    {"name": "ConocoPhillips", "industry": "Energy", "hq": "Houston, TX", "website": "conocophillips.com"},
    {"name": "Phillips 66", "industry": "Energy", "hq": "Houston, TX", "website": "phillips66.com"},
    {"name": "Valero Energy", "industry": "Energy", "hq": "San Antonio, TX", "website": "valero.com"},
    {"name": "Marathon Petroleum", "industry": "Energy", "hq": "Findlay, OH", "website": "marathonpetroleum.com"},
    {"name": "Duke Energy", "industry": "Utilities", "hq": "Charlotte, NC", "website": "duke-energy.com"},
    {"name": "NextEra Energy", "industry": "Utilities", "hq": "Juno Beach, FL", "website": "nexteraenergy.com"},
    {"name": "Southern Company", "industry": "Utilities", "hq": "Atlanta, GA", "website": "southerncompany.com"},
    {"name": "Dominion Energy", "industry": "Utilities", "hq": "Richmond, VA", "website": "dominionenergy.com"},
    {"name": "Exelon", "industry": "Utilities", "hq": "Chicago, IL", "website": "exeloncorp.com"},
    {"name": "American Electric Power", "industry": "Utilities", "hq": "Columbus, OH", "website": "aep.com"},
    {"name": "Sempra", "industry": "Utilities", "hq": "San Diego, CA", "website": "sempra.com"},
    {"name": "Eaton Corporation", "industry": "Utilities / Industrials", "hq": "Dublin, Ireland", "website": "eaton.com"},

    # ── Telecommunications ────────────────────────────────────────────────────
    {"name": "AT&T", "industry": "Telecommunications", "hq": "Dallas, TX", "website": "att.com"},
    {"name": "Verizon Communications", "industry": "Telecommunications", "hq": "New York, NY", "website": "verizon.com"},
    {"name": "Comcast", "industry": "Telecommunications", "hq": "Philadelphia, PA", "website": "comcast.com"},
    {"name": "Charter Communications", "industry": "Telecommunications", "hq": "Stamford, CT", "website": "charter.com"},
    {"name": "T-Mobile US", "industry": "Telecommunications", "hq": "Bellevue, WA", "website": "t-mobile.com"},

    # ── Industrials / Manufacturing (contract-heavy) ──────────────────────────
    {"name": "General Electric", "industry": "Industrials", "hq": "Cambridge, MA", "website": "ge.com"},
    {"name": "Honeywell International", "industry": "Industrials", "hq": "Charlotte, NC", "website": "honeywell.com"},
    {"name": "3M", "industry": "Industrials", "hq": "St. Paul, MN", "website": "3m.com"},
    {"name": "Caterpillar", "industry": "Industrials", "hq": "Irving, TX", "website": "caterpillar.com"},
    {"name": "Deere & Company", "industry": "Industrials", "hq": "Moline, IL", "website": "deere.com"},
    {"name": "Emerson Electric", "industry": "Industrials", "hq": "St. Louis, MO", "website": "emerson.com"},
    {"name": "Parker Hannifin", "industry": "Industrials", "hq": "Cleveland, OH", "website": "parker.com"},
    {"name": "Illinois Tool Works", "industry": "Industrials", "hq": "Glenview, IL", "website": "itw.com"},
    {"name": "Cummins", "industry": "Industrials", "hq": "Columbus, IN", "website": "cummins.com"},
    {"name": "Dover Corporation", "industry": "Industrials", "hq": "Downers Grove, IL", "website": "dovercorporation.com"},
]
