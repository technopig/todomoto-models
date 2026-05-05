# Using This Tool in Your Meeting

This guide helps you navigate the Compensation Simulator as you explore which model is fairest for all three owners.

## Before the Meeting: Setup

1. Make sure the app is running: http://localhost:8501 (it should be open in your browser)
2. If it's not running, open a terminal and type:
   ```bash
   cd /Users/sam/projects/_random/todomoto
   source venv/bin/activate
   streamlit run app.py
   ```
   Then go to http://localhost:8501

## The Three Tabs: What They Show

### Tab 1: Custom Scenario
**This is where you test YOUR numbers.**

Use the sliders on the left to set:
- **Weekly Revenue**: What you actually gross in a typical week (gross sales before expenses)
- **Shop Expenses**: Rent, utilities, insurance, parts, etc. — the money that leaves before anyone gets paid
- **For each mechanic**: Billable hours (what customers pay for) and admin hours (shop management, ordering, etc.)

The **Efficiency %** shows a mechanic's speed. Example:
- Senior at 120% efficiency = they bill 1.2 hours in 1 actual hour (fast)
- Junior at 70% efficiency = they take 1.43 hours of work to bill 1 hour (still learning, but getting faster)

**The bars on the right show what each mechanic earns under all five models.** What surprises you?

### Tab 2: Junior Risk Analysis
**This directly addresses the anxiety: "What if there are no easy jobs?"**

The slider at the top represents job complexity:
- **Left (0%)**: All jobs are easy (oil changes, safety inspections)
- **Right (100%)**: All jobs are complex (engine rebuilds, etc.) — junior can't do any

Watch how the **five lines** (one per model) change as you move the slider:
- **Model C's line** stays flat at $400 — the guaranteed base draw catches the junior on bad weeks
- **Model A's line** drops to $0 at the right end — this is the risk the junior is anxious about
- **Model E's line** stays perfectly flat — pure equality, regardless of work

The **red dashed line** is the "safety floor" ($400/week). Which models keep the junior above it?

### Tab 3: Scenario Grid
**Big picture: How do all the models perform across all types of weeks?**

Look at the **heatmap** (darker = higher pay). Each cell is one person's pay under one model in one scenario:
- **All-Complex Week row**: Where does the junior earn the least? Where do they earn $400?
- **Boom Week row**: Where does the junior earn the most?
- **Slow Week row**: Which models have the most protection when times are tight?

Notice patterns:
- **Model A** (leftmost columns): Varies wildly based on work type. Great weeks, scary weeks.
- **Model C** (middle columns): More consistent. Junior always above floor.
- **Model E** (rightmost columns): Perfectly flat. No variability.

## Running the Meeting: A Suggested Flow

### Step 1: Calibrate to Reality (5 min)
- Go to **Tab 1**
- Set the **Revenue** slider to your typical week gross
- Set the **Expenses** slider to your typical weekly operating costs
- Adjust the **hours** sliders to roughly match what you actually work

Now you have a personalized baseline.

### Step 2: Understand the Risk (10 min)
- Go to **Tab 2** (Junior Risk Analysis)
- Drag the **Complexity %** slider all the way to the right (100% complex)
- Look at what happens to the junior's pay under each model
- Ask the junior: "How far below this line would you feel genuinely worried?"

Adjust the **"Safety Floor"** slider to match that threshold. For example, if the junior says "$400/week is the minimum I need to stay afloat," keep it there. If they say "$600," move it up.

### Step 3: Test Edge Cases (10 min)
Switch back to **Tab 1** and manually test:
- **All-Admin week**: Set everyone's billable hours to 0, admin hours to 40. What happens?
- **Slow week**: Drop revenue to $3,000, keep expenses at $1,200. Distributable is tiny. Who suffers most?
- **Boom week**: Crank revenue to $12,000. Who benefits most?

### Step 4: Compare Models Side-by-Side (10 min)
- Go to **Tab 3**
- Toggle to the **Grouped Bars** view for easier model-by-model comparison
- For each mechanic (one row), ask: "Which models keep this person's income most stable across scenarios?"

### Step 5: Narrow Down (remaining time)
Based on what you've seen:
- **If the junior's anxiety is your #1 concern**: Model C wins (guaranteed base draw)
- **If you want to recognize skill differences**: Model D (tiered rates)
- **If you want flexibility**: Model B (tune alpha/beta to your comfort level)
- **If you want pure fairness**: Model E (equal split)

Pick 2-3 finalists and dive deeper with custom scenarios that match your real business.

## Common Questions

**Q: Why do the models show different "retained" amounts?**
A: Some models don't distribute all the revenue (e.g., Model B allocates a % to be "retained by the shop" for growth/emergency fund). Others distribute everything.

**Q: The numbers on Tab 1 don't match our P&L. Why?**
A: You might be including stuff in "expenses" that the model treats differently. Try just including fixed operating costs (rent, utilities, insurance) and see if it's closer. Or adjust the sliders until it matches reality.

**Q: Can we mix models (e.g., Model C base draw + Model B admin split)?**
A: Absolutely! That's why this tool exists. You can see how each model behaves, then propose a hybrid to the team. The app shows all five, but you're free to pick pieces.

**Q: What if we want to revisit this in 6 months?**
A: As the junior gets faster, their efficiency % will improve (70% → 80% → 90%+). You can adjust the **wrenching clock hours** slider to show lower times for the same billable hours. Or use **Model D** with adjusted junior_rate to reflect improved speed.

**Q: Should we commit to one model forever?**
A: No. Set it for 6-12 months, then revisit. This tool will still be here, and the numbers will be different (junior gets faster, revenue changes, expenses change). The model that's fair today might need tweaking tomorrow.

## After the Meeting

Once you've picked a model:
1. **Document it**: Write down the exact parameters (alpha/beta for Model B, base draw for Model C, etc.)
2. **Track it**: Each week, log actual revenue/expenses and hours for each mechanic
3. **Review quarterly**: Compare actual outcomes to the simulator predictions
4. **Adjust if needed**: If someone consistently feels shortchanged, tweak the model or try a different one

Good luck! 🏍️
