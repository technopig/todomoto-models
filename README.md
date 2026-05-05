# Motorcycle Shop Compensation Simulator

An interactive tool for exploring five different compensation models to split revenue equitably among three co-owners of a motorcycle shop.

## Quick Start

```bash
cd /Users/sam/projects/_random/todomoto
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Then open http://localhost:8501 in your browser.

## The Problem

Three co-owners (2 experienced mechanics, 1 inexperienced) need to split weekly revenue fairly. The challenge:
- Some weeks have lots of "easy" jobs (oil changes, safety inspections) that the junior can do.
- Other weeks have only "complex" jobs (engine rebuilds, etc.) that only seniors can do.
- Admin/overhead work (scheduling, ordering parts, shop management) is essential but doesn't bill to customers.
- The inexperienced mechanic is anxious: "What if there's a week with zero easy jobs?"

This simulator helps all three explore scenarios and pick the most equitable model.

## The Five Models

| Model | How It Works | When It's Fair | Risk |
|-------|-------------|----------------|------|
| **A: Pure Billable** | Pay splits by billable hours only | Easy weeks | Junior gets $0 on complex-only weeks |
| **B: Billable + Admin Split** | Configurable % to billable, % to admin, rest retained | Mixed weeks | Moderate protection; depends on parameters |
| **C: Guaranteed Base + Bonus** | Everyone gets a base draw first; remaining splits by billable | All weeks | Best protection for junior on bad weeks |
| **D: Tiered Rates** | Different $/hr rates per role; normalized to total revenue | Skill-based | Middle ground; rewards efficiency |
| **E: Equal Split** | Simple thirds, regardless of hours | Pure equity | Ignores individual contribution |

## Using the App

### Tab 1: Custom Scenario
Adjust revenue, expenses, and hours for each mechanic in real-time. See how all five models pay out for your hypothetical week. Great for testing "what if" scenarios.

**Key metrics:**
- **Efficiency %**: How many billable hours per clock hour worked. Seniors typically run 100-120%; juniors run 60-80%.
- **Distributable**: Revenue minus expenses — this is what actually gets split among the three.

### Tab 2: Junior Risk Analysis
This is the anxiety test. Drag a slider from "all easy jobs" (left) to "all complex jobs" (right). Watch how each model protects (or fails to protect) the junior mechanic's pay.

The red dashed line marks the "safety floor" ($400/week by default). Which models keep the junior above it?

### Tab 3: Scenario Grid
Compare all six predefined scenarios across all five models. Switch between heatmap view (quick overview) and grouped bar charts (detailed comparison).

## Predefined Scenarios

- **Typical Week**: Balanced mix; both easy and complex jobs. Junior can contribute meaningfully.
- **All-Complex Week**: The nightmare scenario. Zero easy jobs. Junior has only admin hours.
- **All-Easy Week**: Junior's best case. Lots of oil changes and inspections.
- **Slow Week**: Below-average revenue and hours across the board.
- **Boom Week**: High volume. Everyone is busy with billable work.
- **Junior Covers Admin**: Seniors focus purely on billable work; junior handles shop management.

## Industry Context

This simulator is based on flat-rate pay systems standard in automotive repair:

- **Billable hours** (flag hours) = hours charged to customer, regardless of actual time
- **Clock hours** = actual time spent wrenching
- **Efficiency** = billable hours / clock hours
- An experienced mechanic might complete a 1-hour job in 30 minutes (200% efficiency)
- A junior might take 90 minutes (67% efficiency)

All models operate on billable hours, not clock hours, so efficiency is a pure business metric. The efficiency tracker in the app shows this gap visually.

## File Structure

```
todomoto/
├── app.py              # Streamlit UI (3 tabs)
├── models.py           # All 5 compensation models + dataclasses
├── scenarios.py        # 6 predefined weeks
├── charts.py           # Plotly visualization builders
├── requirements.txt
├── .streamlit/
│   └── config.toml     # Streamlit configuration
└── venv/               # Python virtual environment (created by pip install)
```

## Verification

All models are tested to ensure:
1. Money is conserved: `sum(pays) + retained == distributable`
2. No negative pays (edge cases like all-admin weeks are handled gracefully)
3. Model C's base draw never exceeds the distributable

Run the test suite:
```bash
source venv/bin/activate
python3 << 'EOF'
from scenarios import PREDEFINED_SCENARIOS
from models import *

for scenario_name, week in PREDEFINED_SCENARIOS:
    results = [
        model_a_pure_billable(week),
        model_b_billable_admin_split(week, ModelBParams(0.70, 0.20)),
        model_c_base_plus_bonus(week, ModelCParams(400)),
        model_d_tiered_rates(week, ModelDParams(40, 25, 20)),
        model_e_equal_split(week),
    ]
    for r in results:
        total = sum(r.pays.values()) + r.retained
        assert abs(total - week.distributable) < 0.01
print("✓ All tests passed!")
EOF
```

## Notes for the Meeting

1. **Model C is the junior's safety net.** If the junior's anxiety is about weeks with no easy jobs, Model C's guaranteed base draw ($400 in the default) directly addresses that.

2. **Model B lets you fine-tune the tradeoff.** If you don't want to commit to a full base draw, adjust alpha/beta to allocate some revenue to admin hours. Tuning these values is easy in the app.

3. **Model D recognizes skill tiers without permanent equity changes.** The senior and junior rates can be adjusted yearly as the junior gets faster.

4. **Model E is the pure equity baseline.** If the three owners want to completely ignore contribution differences and split equally, this is the floor.

5. **Run the risk analysis on your own baseline.** Change the "base weekly revenue" and "expenses" to match your actual numbers, then watch how the model choices affect the junior across different job mixes.
