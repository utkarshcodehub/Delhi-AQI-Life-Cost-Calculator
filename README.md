# Delhi Air Quality Cost Calculator

**Day 05 of the 21-Day Build Challenge**

🔗 **Live:** [delhi-aqi-life-cost-calculator.streamlit.app](https://delhi-aqi-life-cost-calculator.streamlit.app)

---

## What It Does

Delhi's air quality kills people slowly. This tool makes that concrete. Enter your neighbourhood and get your daily cigarette-equivalent exposure, your estimated lifetime health cost from pollution, the best and worst hours to go outside, and a comparison of India's AQI standards vs WHO thresholds.

Not another "AQI is bad" dashboard. A personal cost calculator.

---

## Features

- **Cigarette equivalent** — daily AQI converted to cigarettes smoked (based on published epidemiological research)
- **Lifetime health cost** — estimated monetary and life-year cost of long-term exposure, personalised by age and neighbourhood
- **Live station data** — real-time AQI readings across Delhi monitoring stations
- **Best outdoor hours** — hourly AQI forecast to find your safest window
- **India vs WHO standards gap** — visual comparison of what's "safe" officially vs globally

---

## Stack

| Tool | Use |
|------|-----|
| Python | Core logic |
| Streamlit | UI and deployment |
| Plotly | Charts |
| requests | Live AQI API calls |
| Pandas | Data wrangling |

---

## How to Run Locally

```bash
git clone https://github.com/utkarshcodehub/Delhi-AQI-Life-Cost-Calculator
cd Delhi-AQI-Life-Cost-Calculator
pip install -r requirements.txt
mkdir -p .streamlit
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# Set WAQI_TOKEN in .streamlit/secrets.toml using a newly issued token.
streamlit run app.py
```

Never commit `.streamlit/secrets.toml` or `secrets.toml`. If a token was
previously committed, revoke it with WAQI and replace it in deployment secrets;
removing a file does not erase it from Git history.

---

## Data Sources

- Live AQI: Central Pollution Control Board (CPCB) open data
- Cigarette equivalent methodology: Berkeley Earth / published PM2.5 health research
- Health cost estimates: WHO air quality guidelines and India-specific epidemiology

---

## What I Learned

- Pinning library versions in `requirements.txt` can cause Streamlit Cloud deployment to hang — unpinned dependencies resolve faster and more reliably
- Translating abstract pollution numbers into personal, tangible units (cigarettes, years of life, rupee cost) dramatically changes how people engage with the data
- CPCB station data has gaps and inconsistencies — building fallback logic for missing station readings is necessary for a stable live deployment
