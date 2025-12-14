# config/sector_field_mapping.py

"""
Field Configuration for Policy Impact Assessment
Maps sectors to relevant census fields + derived metrics
"""

SECTOR_FIELD_CONFIG = {
    "HEALTHCARE": {
        "description": "Access to healthcare services and health vulnerabilities",
        "census_fields": [
            "TOT_P",           # Total population (for density calculations)
            "P_06",            # Population below 6 years (child health needs)
            "P_SC",            # Scheduled Caste population (marginalized access)
            "P_ST",            # Scheduled Tribe population (marginalized access)
            "P_ILL",           # Illiterate population (health literacy proxy)
            "POVERTY_PROXY",   # Economic barrier to healthcare
            "POP_DENSITY"      # Infrastructure strain indicator
        ],
        "derived_metrics": [
            "child_population_ratio",      # P_06 / TOT_P
            "marginalized_population_pct", # (P_SC + P_ST) / TOT_P
            "health_literacy_gap",         # P_ILL / TOT_P
            "healthcare_demand_index"      # Composite: (child_ratio * 0.3 + elderly_proxy * 0.3 + poverty * 0.4)
        ],
        "external_data": [
            "hospitals_count",             # From healthcare facilities database
            "primary_health_centers",      # PHC count per ward
            "ambulance_response_time_min"  # Emergency services data
        ]
    },
    
    "HOUSING": {
        "description": "Housing affordability and living conditions",
        "census_fields": [
            "No_HH",           # Total households
            "TOT_P",           # Population (for overcrowding calc)
            "P_SC",            # Vulnerable groups in housing access
            "P_ST",
            "POVERTY_PROXY",   # Direct affordability indicator
            "MAINWORK_P",      # Stable income for rent/mortgage
            "MARGWORK_P",      # Precarious employment (housing insecurity)
            "POP_DENSITY"      # Housing pressure indicator
        ],
        "derived_metrics": [
            "persons_per_household",       # TOT_P / No_HH (overcrowding)
            "precarious_employment_pct",   # MARGWORK_P / TOT_WORK_P
            "housing_affordability_risk",  # (POVERTY_PROXY * 0.5 + MARGWORK_P ratio * 0.3 + density * 0.2)
            "vulnerable_households_pct"    # (P_SC + P_ST) / TOT_P
        ],
        "external_data": [
            "slum_households_pct",         # From city slum survey
            "avg_rent_per_sqft",           # Real estate data
            "informal_settlements_count"   # Municipal records
        ]
    },
    
    "TRANSPORTATION": {
        "description": "Mobility access and infrastructure quality",
        "census_fields": [
            "TOT_WORK_P",      # Working population (commuter demand)
            "MAINWORK_P",      # Regular commuters
            "MARGWORK_P",      # Irregular work = irregular mobility needs
            "P_SC",            # Transportation equity issues
            "P_ST",
            "POVERTY_PROXY",   # Ability to afford transit
            "POP_DENSITY"      # Transit demand/congestion
        ],
        "derived_metrics": [
            "commuter_density",            # TOT_WORK_P / area (km²)
            "transport_dependent_pct",     # Workers without private vehicle proxy
            "mobility_poverty_risk",       # (POVERTY_PROXY * 0.4 + MARGWORK ratio * 0.3 + density * 0.3)
            "equity_gap_score"             # (P_SC + P_ST) / TOT_P in context of transport access
        ],
        "external_data": [
            "bus_stops_count",             # BMTC/transport authority data
            "metro_stations_within_1km",   # Transit coverage
            "avg_commute_time_min",        # Survey/Google Maps data
            "road_quality_index"           # PWD infrastructure data
        ]
    },
    
    "EDUCATION": {
        "description": "Educational access and digital divide",
        "census_fields": [
            "P_06",            # School-age children (0-6, proxy for future enrollment)
            "P_LIT",           # Literate population
            "P_ILL",           # Educational gap
            "P_SC",            # Educational equity for marginalized
            "P_ST",
            "TOT_P",           # For ratio calculations
            "POVERTY_PROXY",   # Barrier to school continuation
            "MAINWORK_P"       # Family stability for education
        ],
        "derived_metrics": [
            "literacy_rate",               # P_LIT / (P_LIT + P_ILL)
            "child_population_pct",        # P_06 / TOT_P
            "educational_exclusion_risk",  # (P_ILL/TOT_P * 0.4 + POVERTY * 0.3 + marginalized * 0.3)
            "intergenerational_mobility"   # Literacy rate vs poverty proxy interaction
        ],
        "external_data": [
            "schools_count",               # Department of Education data
            "schools_per_1000_children",   # Derived
            "student_teacher_ratio",       # School statistics
            "digital_infrastructure_score" # From telecom/UDISE data
        ]
    },
    
    "EMPLOYMENT": {
        "description": "Labor market vulnerability and economic stability",
        "census_fields": [
            "TOT_WORK_P",      # Total workers
            "MAINWORK_P",      # Stable employment
            "MARGWORK_P",      # Gig/seasonal workers
            "NON_WORK_P",      # Unemployed/dependents
            "WORK_PARTICIPATION_RATE",
            "MAIN_CL_P",       # Cultivators (sector-specific risk)
            "MAIN_AL_P",       # Agricultural laborers (precarious)
            "MAIN_OT_P",       # Other workers
            "P_SC",            # Employment discrimination
            "P_ST",
            "POVERTY_PROXY"
        ],
        "derived_metrics": [
            "employment_precarity_index",  # MARGWORK_P / TOT_WORK_P
            "dependency_ratio",            # NON_WORK_P / TOT_WORK_P
            "sectoral_vulnerability",      # Agricultural workers in urban context
            "economic_marginalization"     # Interaction of poverty + caste + marginal work
        ],
        "external_data": [
            "avg_daily_wage_inr",          # Labor department data
            "informal_sector_pct",         # NSSO/labor surveys
            "unemployment_rate"            # Employment exchange data
        ]
    },
    
    "SOCIAL_WELFARE": {
        "description": "Social protection and systemic exclusion",
        "census_fields": [
            "P_SC",            # Primary beneficiaries of welfare schemes
            "P_ST",
            "P_06",            # Child welfare programs
            "P_ILL",           # Literacy programs
            "POVERTY_PROXY",   # Direct welfare eligibility
            "MARGWORK_P",      # MGNREGA beneficiaries
            "SEX_RATIO",       # Gender equity indicator
            "TOT_F"            # Women-specific schemes
        ],
        "derived_metrics": [
            "welfare_eligible_pct",        # (P_SC + P_ST + POVERTY high) / TOT_P
            "gender_vulnerability_index",  # (1000 - SEX_RATIO) / 1000 + other factors
            "social_exclusion_score",      # Multi-dimensional deprivation
            "policy_reach_priority"        # Ranking for targeted interventions
        ],
        "external_data": [
            "ration_card_holders",         # PDS data
            "aadhaar_penetration_pct",     # Service access proxy
            "bank_account_coverage_pct"    # Financial inclusion (DBT eligibility)
        ]
    }
}


# Cross-sector composite indices
COMPOSITE_INDICES = {
    "OVERALL_VULNERABILITY": {
        "components": {
            "economic_vulnerability": ["POVERTY_PROXY", "MARGWORK_P", "WORK_PARTICIPATION_RATE"],
            "social_vulnerability": ["P_SC", "P_ST", "P_ILL", "SEX_RATIO"],
            "infrastructure_stress": ["POP_DENSITY", "TOT_P"],
            "demographic_pressure": ["P_06", "dependency_ratio"]
        },
        "weights": {
            "economic": 0.35,
            "social": 0.30,
            "infrastructure": 0.20,
            "demographic": 0.15
        }
    }
}