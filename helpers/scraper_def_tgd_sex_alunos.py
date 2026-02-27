import json
from copy import deepcopy
from curl_cffi import requests


URL = "https://wabi-brazil-south-api.analysis.windows.net/public/reports/querydata?synchronous=true"
RESOURCE_KEY = "0bb2cb50-9658-4f53-868e-203c3ba09b9b"

YEARS = [
    2010, 2011, 2012, 2013, 2014, 2015, 2016,
    2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024,
]

BASE_PAYLOAD = {
    "version": "1.0.0",
    "queries": [
        {
            "Query": {
                "Commands": [
                    {
                        "SemanticQueryDataShapeCommand": {
                            "Query": {
                                "Version": 2,
                                "From": [
                                    {"Name": "c", "Entity": "DIM_CALENDARIO", "Type": 0},
                                    {"Name": "s", "Entity": "DIM_SEXO", "Type": 0},
                                    {"Name": "m", "Entity": "MEDIDAS", "Type": 0},
                                    {"Name": "b", "Entity": "BI_ALUNO", "Type": 0},
                                    {"Name": "d", "Entity": "DIM_NOME_IES", "Type": 0},
                                    {"Name": "d1", "Entity": "DIM_CINE_BRASIL", "Type": 0},
                                ],
                                "Select": [
                                    {
                                        "Column": {
                                            "Expression": {"SourceRef": {"Source": "c"}},
                                            "Property": "Ano",
                                        },
                                        "Name": "Calendario.Ano",
                                    },
                                    {
                                        "Column": {
                                            "Expression": {"SourceRef": {"Source": "s"}},
                                            "Property": "Sexo",
                                        },
                                        "Name": "Sexo.DS_SEXO",
                                    },
                                    {
                                        "Measure": {
                                            "Expression": {"SourceRef": {"Source": "m"}},
                                            "Property": "Nº alunos",
                                        },
                                        "Name": "MEDIDAS.Nº alunos",
                                    },
                                ],
                                "Where": [
                                    # IN_CONCLUINTE = 1
                                    {
                                        "Condition": {
                                            "In": {
                                                "Expressions": [
                                                    {
                                                        "Column": {
                                                            "Expression": {"SourceRef": {"Source": "b"}},
                                                            "Property": "IN_CONCLUINTE",
                                                        }
                                                    }
                                                ],
                                                "Values": [[{"Literal": {"Value": "1L"}}]],
                                            }
                                        }
                                    },
                                    # CO_NO_IES (dynamic)
                                    {
                                        "Condition": {
                                            "In": {
                                                "Expressions": [
                                                    {
                                                        "Column": {
                                                            "Expression": {"SourceRef": {"Source": "d"}},
                                                            "Property": "CO_NO_IES",
                                                        }
                                                    }
                                                ],
                                                "Values": [[{"Literal": {"Value": ""}}]],
                                            }
                                        }
                                    },
                                    # CINE filter
                                    {
                                        "Condition": {
                                            "In": {
                                                "Expressions": [
                                                    {
                                                        "Column": {
                                                            "Expression": {"SourceRef": {"Source": "d1"}},
                                                            "Property": "NO_CINE_AREA_GERAL",
                                                        }
                                                    }
                                                ],
                                                "Values": [[
                                                    {"Literal": {
                                                        "Value": "'Computação e Tecnologias da Informação e Comunicação (TIC)'"
                                                    }}
                                                ]],
                                            }
                                        }
                                    },
                                    # Ano (dynamic)
                                    {
                                        "Condition": {
                                            "In": {
                                                "Expressions": [
                                                    {
                                                        "Column": {
                                                            "Expression": {"SourceRef": {"Source": "c"}},
                                                            "Property": "Ano",
                                                        }
                                                    }
                                                ],
                                                "Values": [],
                                            }
                                        }
                                    },
                                    # IN_DEFICIENCIA = 1
                                    {
                                        "Condition": {
                                            "In": {
                                                "Expressions": [
                                                    {
                                                        "Column": {
                                                            "Expression": {"SourceRef": {"Source": "b"}},
                                                            "Property": "IN_DEFICIENCIA",
                                                        }
                                                    }
                                                ],
                                                "Values": [[{"Literal": {"Value": "1L"}}]],
                                            }
                                        }
                                    },
                                ],
                            },
                            "Binding": {
                                "Primary": {
                                    "Groupings": [{"Projections": [0, 2]}]
                                },
                                "Secondary": {
                                    "Groupings": [{"Projections": [1]}]
                                },
                                "DataReduction": {
                                    "DataVolume": 3,
                                    "Primary": {"Top": {}},
                                    "Secondary": {"Top": {}},
                                },
                                "Version": 1,
                            },
                        }
                    }
                ],
                "QueryId": "",
            }
        }
    ],
    "cancelQueries": [],
    "modelId": 6380715,
}


def build_payload(university: str):
    payload = deepcopy(BASE_PAYLOAD)

    where = payload["queries"][0]["Query"]["Commands"][0][
        "SemanticQueryDataShapeCommand"
    ]["Query"]["Where"]

    # Inject university
    where[1]["Condition"]["In"]["Values"] = [
        [{"Literal": {"Value": f"'{university}'"}}]
    ]

    # Inject years
    year_literals = [
        [{"Literal": {"Value": f"{year}L"}}] for year in YEARS
    ]

    where[3]["Condition"]["In"]["Values"] = year_literals

    return payload


def fetch_def_tgd_sex_alunos(instit: str):
    payload = build_payload(instit)

    response = requests.post(
        URL,
        headers={
            "Content-Type": "application/json;charset=UTF-8",
            "Origin": "https://app.powerbi.com",
            "Referer": "https://app.powerbi.com/",
            "X-PowerBI-ResourceKey": RESOURCE_KEY,
        },
        json=payload,
        impersonate="chrome124",
    )

    response.raise_for_status()
    return response.json()