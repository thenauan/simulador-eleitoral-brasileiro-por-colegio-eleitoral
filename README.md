# Brazil Electoral College Simulator 🗳️🇧🇷

An interactive web simulator designed to model hypothetical Brazilian presidential elections under a **594-delegate Electoral College system** governed by **Winner-Take-All** mechanics, inspired by the United States presidential electoral model.

The platform allows users to explore alternate political matchups between real, historical, or fully customized candidates, run deterministic affinity simulations or 1,000-round stochastic Monte Carlo forecasts, and inspect state-level demographics and swing dynamics on an interactive map.

> **Note:** This is a counterfactual simulation and does not represent Brazil's actual electoral system or constitute a prediction of real-world election results.

---

## 📌 Context & Motivation

Brazil officially elects its President through a direct national popular vote with a two-round system. This project explores the counterfactual question:

> *How would Brazilian presidential elections unfold if the country adopted a federalist Electoral College system with winner-take-all rules across its 26 states and the Federal District?*

### The 594-Delegate Model

The simulated Electoral College mirrors the institutional composition of the Brazilian National Congress:

- **Federal Representation:** 513 Federal Deputies allocated proportionally to population, ranging from 8 to 70 per state.
- **Federative Parity:** 81 Senators, with 3 representing each federative unit.
- **Total College Size:** **594 delegates** (513 + 81).
- **Winning Threshold:** **298 delegates**, representing a simple majority.

State delegate distribution ranges from **73 delegates** in São Paulo (70 deputies + 3 senators) down to **11 delegates** (8 deputies + 3 senators) in the least populous states.

---

## 🚀 Key Features

### 1. Dual Simulation Engines

#### Simple Simulation — Deterministic Affinity

The deterministic engine evaluates candidates against historical state-level baselines and applies a weighted affinity model.

The model incorporates:

- Historical presidential voting trends.
- Regional demographic affinities.
- Candidate priorities and rejected issues.
- Ideological positioning.
- Political capital.
- Home-state advantages.
- Home-region advantages.
- The Minas Gerais bellwether effect.
- Strategic voting and vote squeezing among third-party candidates.

Candidate affinity adjustments can include:

- **+4.0 points** per matching priority.
- **−5.0 points** per rejected issue.
- **−7.0 points** for ideological radicalism.
- **+10.0 points** for a home-state advantage.
- **+3.5 points** for a home-region advantage.
- **+1.5 to +5.0 points** of simulated Minas Gerais momentum across contested swing states.

---

### 2. Monte Carlo Simulation

The complex simulation performs **1,000 independent election rounds** to model electoral uncertainty.

Each iteration introduces several layers of stochastic variation:

1. **Macro National Shock**
   - General shifts in national voter sentiment.
   - Normal distribution with approximately `μ = 0` and `σ = 2.5`.

2. **Candidate Volatility**
   - Higher variance for first-time candidates.
   - Lower variance for established political figures.

3. **State-Level Sampling Variance**
   - Additional localized random variation across each federative unit.

Random Gaussian values are generated using the **Box-Muller transform**.

The simulation then aggregates the results to calculate:

- Overall candidate win probability.
- State-level win probabilities.
- Expected Electoral College performance.
- State conviction levels.
- Delegate distributions.

Expected delegate counts are calculated using the **Hare-Niemeyer largest remainder method**, ensuring that the resulting allocation sums exactly to **594 delegates**.

### State Conviction Levels

States are classified according to simulated win probability:

| Probability | Classification |
|---:|---|
| > 80% | Solid |
| 60%–80% | Likely |
| > 50%–60% | Leaning |
| 50.0% | Toss-up |

---

## 👤 Candidate Creation & Customization

Users can select from predefined political figures or create fully customized candidates.

Custom candidates can be configured with:

- Candidate name.
- Political profile.
- Ideological positioning.
- Political capital.
- Party affiliation.
- Home state.
- Strengths.
- Weaknesses.
- Key political priorities.
- Rejected issues.

Available candidate archetypes include:

- **Populist**
- **Technocrat**
- **Balanced**

This allows users to construct hypothetical candidates and test how different political profiles would perform under the simulated electoral system.

---

## 🌎 Scenario & Political Context

The simulator allows users to modify broader political and socioeconomic conditions that influence the simulated election.

Available scenario variables include:

- GDP growth.
- Inflation.
- Public security crises.
- Presidential approval ratings.
- Major campaign events.
- Political scandals.
- Political endorsements.
- External geopolitical events.

These variables can be combined to create alternative electoral scenarios and explore how changes in the political environment affect the Electoral College outcome.

---

## 🗺️ Interactive Visualization

The simulator includes an interactive map of Brazil powered by **Plotly**.

The map provides:

- State-by-state electoral results.
- Interactive zoom.
- Hover tooltips.
- State-level information.
- Historical electoral tendencies.
- Demographic information.
- Economic priorities.
- Political leanings.
- Simulated conviction levels.

Selecting a state provides additional information about its demographic and political profile.

---

## 📊 Electoral College Telemetry

The interface includes a real-time Electoral College progress indicator.

The visualization highlights:

- Current delegate count.
- Candidate standings.
- The **298-delegate victory threshold**.
- Remaining delegates.
- State-by-state results.

This makes it possible to follow the simulated election similarly to an electoral-night results map.

---

## 📸 Screenshot & History

The application includes client-side utilities for:

- Exporting the current visualization as an image.
- Recording simulation results.
- Reviewing previous simulation outcomes.

Screenshot generation is handled through `html2canvas`.

---

# 🏗️ Architecture

The project follows a **Python static-compiler architecture**.

Python is used to process the source data and generate a standalone HTML application containing the simulation runtime.

```text
brazil-electoral-college-simulator/
│
├── .github/
│   └── workflows/
│       └── deploy.yml          # GitHub Actions deployment workflow
│
├── builder.py                  # HTML/JavaScript compiler
├── data.py                     # Electoral and demographic data
├── simulation.py               # Python reference simulation engine
├── main.py                     # Build orchestrator
├── brazil_states.json          # Brazilian state GeoJSON data
├── index.html                  # Generated web application
├── .gitignore
└── README.md
```

### Core Components

#### `data.py`

Contains the project's underlying data structures, including:

- Historical electoral baselines.
- Candidate presets.
- State profiles.
- Demographic information.
- Electoral weights.
- Political attributes.

#### `simulation.py`

Contains the Python reference implementation of the simulation logic, including:

- Weighted affinity calculations.
- Candidate scoring.
- Electoral College allocation.
- Stochastic modeling.
- Monte Carlo simulation.
- Delegate calculations.

#### `builder.py`

Responsible for assembling the web application.

It combines:

- State data.
- GeoJSON geometry.
- Simulation parameters.
- JavaScript runtime code.
- HTML structure.
- CSS styling.

The result is a self-contained web application.

#### `main.py`

Acts as the project's build orchestrator.

Running it generates the final web application from the project's source data and code.

#### `brazil_states.json`

Contains the geographic boundaries used to render the Brazilian states on the interactive map.

#### `deploy.yml`

Defines the GitHub Actions workflow responsible for automatically publishing the project to GitHub Pages.

---

## 🧩 Technical Stack

### Backend / Build System

- **Python 3.10+**
- Pandas
- Plotly
- Requests

### Frontend

- HTML5
- CSS3
- Vanilla JavaScript (ES6+)
- Plotly.js
- html2canvas

### Deployment

- GitHub
- GitHub Actions
- GitHub Pages

The final application runs entirely in the browser and does not require a backend server.

---

# 💻 Running Locally

## Option 1 — Run the Existing Application

If the generated HTML file is already available, serve it through a local HTTP server:

```bash
python -m http.server 8000
```

Then open:

```text
http://localhost:8000
```

in your browser.

---

## Option 2 — Build from Source

### 1. Clone the repository

```bash
git clone https://github.com/thenauan/brazil-electoral-college-simulator.git
cd brazil-electoral-college-simulator
```

### 2. Install the dependencies

```bash
pip install -r requirements.txt
```

### 3. Build the application

```bash
python main.py
```

The build process generates the final web application.

If configured accordingly, the application can then be served locally through a browser.

---

# 🌐 Live Demo

Try the simulator online:

**https://thenauan.github.io/brazil-electoral-college-simulator/**

---

# 🔄 Continuous Deployment

The project uses **GitHub Actions** to automate deployment.

Whenever changes are pushed to the main branch, the workflow:

1. Checks out the repository.
2. Sets up the Python environment.
3. Installs the required dependencies.
4. Builds the application.
5. Publishes the resulting web application to GitHub Pages.

The deployment configuration is located at:

```text
.github/workflows/deploy.yml
```

---

# 📐 Electoral Model

The simulated Electoral College consists of **594 delegates**:

```text
513 Federal Deputies
        +
81 Senators
        =
594 Delegates
```

The winning threshold is:

```text
594 / 2 + 1 = 298 delegates
```

Each federative unit receives:

```text
Federal Deputies + 3 Senators
```

The resulting distribution creates substantial differences in electoral weight between states, allowing the simulator to explore how a winner-take-all system could produce outcomes that differ significantly from a national popular vote.

---

# 🧮 Mathematical Model

At a high level, the deterministic engine calculates a candidate's state-level affinity through a combination of:

```text
Historical Baseline
        +
Demographic Affinity
        +
Candidate Profile
        +
Regional Effects
        +
Scenario Effects
        +
Strategic Voting
        =
State-Level Candidate Score
```

The stochastic engine subsequently introduces random variation to these estimates:

```text
Deterministic Score
        +
National Shock
        +
Candidate Volatility
        +
State-Level Noise
        =
Simulated Election Result
```

This process is repeated **1,000 times** to estimate the probability distribution of possible outcomes.

---

# ⚠️ Disclaimer

This project is a **fictional and experimental electoral simulation**.

It does not reproduce Brazil's actual presidential electoral system and should not be interpreted as an official electoral forecast.

The candidate profiles, demographic assumptions, weighting mechanisms, historical baselines, stochastic parameters, and scenario effects are modeling choices created for experimentation and visualization.

The simulator is intended for:

- Educational experimentation.
- Political science exploration.
- Mathematical modeling.
- Data visualization.
- Counterfactual electoral analysis.
- Programming experimentation.

---

# 📄 License

No open-source license has currently been specified for this project.

If the project is intended for public distribution, consider adding an appropriate license such as **MIT**, **GPL-3.0**, or another license that reflects the intended usage and distribution terms.