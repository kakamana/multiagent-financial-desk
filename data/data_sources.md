# Data Sources — #27 Multi-Agent Financial Research Desk

## Synthetic generators
| # | Generator | Rows | License |
|---|-----------|------|---------|
| 1 | `multiagent_finance.data.make_events` | ~15,000 | MIT |
| 2 | `multiagent_finance.data.make_reports` | ~10,000 | MIT |
| 3 | `multiagent_finance.data.make_questions` | 5,000 | MIT |

## Real-data analogues
| Source | URL |
|--------|-----|
| SEC EDGAR | https://www.sec.gov/edgar |
| Refinitiv news | https://www.refinitiv.com/ |
| Bloomberg event feed | https://www.bloomberg.com/professional/ |
| FactSet ESG | https://www.factset.com/ |

## How to download (synthetic)
```bash
python -m multiagent_finance.data
ls data/processed/
```

## Attribution
Synthetic only — no third-party citations required.
