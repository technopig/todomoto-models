import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from models import (
    MechanicHours,
    ShopWeek,
    ModelBParams,
    ModelCParams,
    ModelDParams,
    model_a_pure_billable,
    model_b_hourly_rate,
    model_c_billable_admin_split,
    model_d_base_plus_billable,
    model_e_base_plus_split,
    model_f_equal_split,
)
from scenarios import PREDEFINED_SCENARIOS
from charts import (
    bar_all_models,
    line_junior_risk,
    heatmap_scenario_grid,
    bar_scenario_grid,
)

st.set_page_config(
    layout="wide",
    page_title="Moto Shop Comp Simulator",
    initial_sidebar_state="collapsed",
)

st.title("Motorcycle Shop Compensation Simulator")
st.markdown(
    """
Explore five different compensation models to find the most equitable way to split revenue.
Adjust parameters in real-time to test your own "what if" scenarios.
"""
)

# ============================================================================
# TABS: ONE SCENARIO vs COMPARE SCENARIOS
# ============================================================================

tab_one, tab_compare = st.tabs(["One Scenario", "Compare Scenarios"])

# ============================================================================
# TAB 1: ONE SCENARIO
# ============================================================================

with tab_one:
    col_left, col_right = st.columns([1, 2])

    with col_left:
        st.subheader("Scenario Setup")
        st.markdown("_Define the week: revenue, expenses, and hours for each person_")

        # Revenue & Expenses
        with st.expander("Revenue & Expenses", expanded=True):
            total_revenue_one = st.slider(
                "Weekly Revenue ($)",
                min_value=1000,
                max_value=25000,
                value=6000,
                step=100,
                key="revenue_one",
            )
            shop_expenses_one = st.slider(
                "Shop Expenses ($) — rent, utilities, insurance, etc.",
                min_value=0,
                max_value=10000,
                value=1500,
                step=50,
                key="expenses_one",
            )
            distributable_one = max(0, total_revenue_one - shop_expenses_one)
            st.metric("Distributable", f"${distributable_one:.0f}")
            if distributable_one < 0:
                st.error("Expenses exceed revenue — shop loses money this week!")

        # Hours per mechanic
        with st.expander("Hours — Billable & Admin", expanded=True):
            mechanics_one = []
            mechanic_cols = st.columns(3)

            for idx, col_idx in enumerate([0, 1, 2]):
                with mechanic_cols[col_idx]:
                    if idx == 0:
                        mechanic_name = "G"
                        role = "senior"
                    elif idx == 1:
                        mechanic_name = "S"
                        role = "senior"
                    else:
                        mechanic_name = "A"
                        role = "junior"

                    st.write(f"**{mechanic_name}**")

                    billable_h = st.slider(
                        f"{mechanic_name} billable hours",
                        min_value=0,
                        max_value=50,
                        value=35,
                        key=f"billable_one_{idx}",
                    )
                    wrench_h = st.slider(
                        f"{mechanic_name} wrenching clock hours",
                        min_value=0,
                        max_value=50,
                        value=30,
                        key=f"wrench_one_{idx}",
                    )
                    admin_h = st.slider(
                        f"{mechanic_name} admin hours",
                        min_value=0,
                        max_value=50,
                        value=10,
                        key=f"admin_one_{idx}",
                    )

                    # Efficiency metric
                    efficiency = (
                        (billable_h / wrench_h) if wrench_h > 0 else 0
                    ) * 100
                    efficiency_color = (
                        "green" if efficiency >= 100 else "orange" if efficiency >= 80 else "red"
                    )
                    st.metric(f"Efficiency", f"{efficiency:.0f}%", delta=None)

                    mechanics_one.append(
                        MechanicHours(
                            name=mechanic_name,
                            role=role,
                            billable_hours=billable_h,
                            wrenching_clock_hours=wrench_h,
                            admin_hours=admin_h,
                        )
                    )

        st.divider()
        st.subheader("Model Parameters")

        selected_model = st.radio(
            "Which model to display?",
            ["A: Pure Billable", "B: Hourly Rate", "C: Billable + Admin Split", "D: Base + Billable", "E: Base + Split", "F: Equal Split"],
            key="model_select_one",
            horizontal=True,
        )

        # Model parameters based on selection
        model_params_one = {}
        if selected_model.startswith("C"):
            model_params_one["alpha"] = st.slider(
                "Alpha (% of revenue for billable hours)",
                min_value=0,
                max_value=100,
                value=65,
                step=5,
                key="alpha_one",
            )
            model_params_one["beta"] = st.slider(
                "Beta (% of revenue for admin hours)",
                min_value=0,
                max_value=100,
                value=25,
                step=5,
                key="beta_one",
            )
        elif selected_model.startswith("D"):
            model_params_one["base_draw"] = st.number_input(
                "Base draw per person ($)", min_value=0.0, value=400.0, step=50.0, key="base_draw_d_one"
            )
        elif selected_model.startswith("E"):
            model_params_one["base_draw"] = st.number_input(
                "Base draw per person ($)", min_value=0.0, value=400.0, step=50.0, key="base_draw_e_one"
            )
            model_params_one["alpha"] = st.slider(
                "Alpha (% of bonus for billable hours)",
                min_value=0,
                max_value=100,
                value=65,
                step=5,
                key="alpha_e_one",
            )
            model_params_one["beta"] = st.slider(
                "Beta (% of bonus for admin hours)",
                min_value=0,
                max_value=100,
                value=25,
                step=5,
                key="beta_e_one",
            )
        elif selected_model.startswith("F"):
            own_g = st.number_input(
                "G ownership (%)", min_value=0.0, max_value=100.0, value=33.33, key="own_g_one"
            )
            own_s = st.number_input(
                "S ownership (%)", min_value=0.0, max_value=100.0, value=33.33, key="own_s_one"
            )
            own_a = st.number_input(
                "A ownership (%)", min_value=0.0, max_value=100.0, value=33.34, key="own_a_one"
            )
            total_own = own_g + own_s + own_a
            if abs(total_own - 100) > 0.1:
                st.error("Ownership shares must sum to 100%")
                st.stop()
            model_params_one["ownership"] = {
                "G": own_g / 100,
                "S": own_s / 100,
                "A": own_a / 100,
            }

    with col_right:
        # Build the week and run selected model
        week_one = ShopWeek(
            total_revenue=total_revenue_one,
            shop_expenses=shop_expenses_one,
            mechanics=mechanics_one,
        )

        if distributable_one > 0:
            # Run the selected model
            if selected_model.startswith("A"):
                result_one = model_a_pure_billable(week_one)
            elif selected_model.startswith("B"):
                result_one = model_b_hourly_rate(week_one)
            elif selected_model.startswith("C"):
                result_one = model_c_billable_admin_split(week_one, ModelBParams(alpha=model_params_one["alpha"]/100, beta=model_params_one["beta"]/100))
            elif selected_model.startswith("D"):
                result_one = model_d_base_plus_billable(week_one, ModelCParams(base_draw=model_params_one["base_draw"]))
            elif selected_model.startswith("E"):
                result_one = model_e_base_plus_split(week_one, ModelDParams(base_draw=model_params_one["base_draw"], alpha=model_params_one["alpha"]/100, beta=model_params_one["beta"]/100))
            elif selected_model.startswith("F"):
                result_one = model_f_equal_split(week_one, model_params_one["ownership"])

            # Display single model as a simple bar chart
            mechanic_names_one = list(result_one.pays.keys())
            fig_one = go.Figure()
            values_one = [result_one.pays[name] for name in mechanic_names_one]
            fig_one.add_trace(
                go.Bar(
                    x=mechanic_names_one,
                    y=values_one,
                    text=[f"${v:.0f}" for v in values_one],
                    textposition="auto",
                    marker_color="steelblue",
                )
            )
            equal_split_one = distributable_one / 3
            fig_one.add_hline(
                y=equal_split_one,
                line_dash="dash",
                line_color="gray",
                annotation_text="Equal Split",
                annotation_position="right",
            )
            fig_one.update_layout(
                template="plotly_white",
                title=f"{result_one.model_name}",
                xaxis_title="Mechanic",
                yaxis_title="Weekly Pay ($)",
                height=500,
                showlegend=False,
            )
            fig_one.update_yaxes(zeroline=True, zerolinewidth=1, zerolinecolor="lightgray")
            st.plotly_chart(fig_one, use_container_width=True)

            # Display pay breakdown as table
            st.subheader("Pay Details")
            pay_rows = []
            for name in mechanic_names_one:
                pay_rows.append({"Person": name, "Pay": f"${result_one.pays[name]:.2f}"})
            pay_rows.append({"Person": "Shop", "Pay": f"${result_one.retained:.2f}"})
            pay_df = pd.DataFrame(pay_rows)

            def highlight_shop_row(row):
                if row["Person"] == "Shop":
                    return ["font-weight: bold; background-color: #f0f0f0"] * len(row)
                return [""] * len(row)

            styled_pay_df = pay_df.style.apply(highlight_shop_row, axis=1)
            st.dataframe(styled_pay_df, use_container_width=True, hide_index=True)

            # Show notes if any
            if result_one.notes:
                with st.expander("Notes & Edge Cases"):
                    for note in result_one.notes:
                        st.write(f"  • {note}")
        else:
            st.error(
                "Expenses exceed revenue. Adjust your revenue or expenses to continue."
            )

# ============================================================================
# TAB 2: COMPARE SCENARIOS
# ============================================================================

with tab_compare:
    col_left, col_right = st.columns([1, 2])

    with col_left:
        st.subheader("Scenario Setup")
        st.markdown("_Define the week: revenue, expenses, and hours for each person_")

        # Revenue & Expenses
        with st.expander("Revenue & Expenses", expanded=True):
            total_revenue = st.slider(
                "Weekly Revenue ($)",
                min_value=1000,
                max_value=25000,
                value=6000,
                step=100,
            )
            shop_expenses = st.slider(
                "Shop Expenses ($) — rent, utilities, insurance, etc.",
                min_value=0,
                max_value=10000,
                value=1500,
                step=50,
            )
            distributable = max(0, total_revenue - shop_expenses)
            st.metric("Distributable", f"${distributable:.0f}")
            if distributable < 0:
                st.error("Expenses exceed revenue — shop loses money this week!")

        # Hours per mechanic
        with st.expander("Hours — Billable & Admin", expanded=True):
            mechanics = []
            mechanic_cols = st.columns(3)

            for idx, col_idx in enumerate([0, 1, 2]):
                with mechanic_cols[col_idx]:
                    if idx == 0:
                        mechanic_name = "G"
                        role = "senior"
                    elif idx == 1:
                        mechanic_name = "S"
                        role = "senior"
                    else:
                        mechanic_name = "A"
                        role = "junior"

                    st.write(f"**{mechanic_name}**")

                    billable_h = st.slider(
                        f"{mechanic_name} billable hours",
                        min_value=0,
                        max_value=50,
                        value=35,
                        key=f"billable_{idx}",
                    )
                    wrench_h = st.slider(
                        f"{mechanic_name} wrenching clock hours",
                        min_value=0,
                        max_value=50,
                        value=30,
                        key=f"wrench_{idx}",
                    )
                    admin_h = st.slider(
                        f"{mechanic_name} admin hours",
                        min_value=0,
                        max_value=50,
                        value=10,
                        key=f"admin_{idx}",
                    )

                    # Efficiency metric
                    efficiency = (
                        (billable_h / wrench_h) if wrench_h > 0 else 0
                    ) * 100
                    efficiency_color = (
                        "green" if efficiency >= 100 else "orange" if efficiency >= 80 else "red"
                    )
                    st.metric(f"Efficiency", f"{efficiency:.0f}%", delta=None)

                    mechanics.append(
                        MechanicHours(
                            name=mechanic_name,
                            role=role,
                            billable_hours=billable_h,
                            wrenching_clock_hours=wrench_h,
                            admin_hours=admin_h,
                        )
                    )

        st.divider()
        st.subheader("Model Parameters")

        # Model A: no parameters
        with st.expander("[A] Pure Billable"):
            st.markdown("Splits revenue by billable hours only.")

        # Model B: no parameters
        with st.expander("[B] Hourly"):
            st.markdown("Distributable revenue divided by total clock hours worked. All hours treated equally—no distinction between billable and admin.")

        # Model C Parameters
        with st.expander("[C] Billable + Admin Split"):
            alpha = st.slider(
                "Alpha (% of revenue for billable hours)",
                min_value=0,
                max_value=100,
                value=65,
                step=5,
            )
            beta = st.slider(
                "Beta (% of revenue for admin hours)",
                min_value=0,
                max_value=100,
                value=25,
                step=5,
            )
            if alpha + beta > 100:
                st.warning("Alpha + Beta exceed 100% — revenue would be negative!")

            shop_split = max(0, 100 - alpha - beta)
            col_b1, col_b2, col_b3 = st.columns(3)
            with col_b1:
                st.metric("Billable Pool", f"{alpha}%")
            with col_b2:
                st.metric("Admin Pool", f"{beta}%")
            with col_b3:
                st.metric("Shop Retains", f"{shop_split}%")

            model_b_params = ModelBParams(alpha=alpha / 100, beta=beta / 100)

        # Model D Parameters
        with st.expander("[D] Base Draw + Billable"):
            st.markdown("**Formula:** Everyone gets a guaranteed base draw first. The remaining distributable splits by billable hours as bonus.")
            base_draw = st.number_input(
                "Base draw per person ($)", min_value=0.0, value=400.0, step=50.0
            )
            model_c_params = ModelCParams(base_draw=base_draw)

        # Model E Parameters
        with st.expander("[E] Base Draw + Split"):
            st.markdown("**Formula:** Everyone gets a guaranteed base draw. Remaining bonus splits between billable and admin hours.")
            base_draw_d = st.number_input(
                "Base draw per person ($)", min_value=0.0, value=400.0, step=50.0, key="base_draw_d"
            )
            alpha_d = st.slider(
                "Alpha (% of bonus for billable hours)",
                min_value=0,
                max_value=100,
                value=70,
                step=5,
                key="alpha_d",
            )
            beta_d = st.slider(
                "Beta (% of bonus for admin hours)",
                min_value=0,
                max_value=100,
                value=20,
                step=5,
                key="beta_d",
            )
            if alpha_d + beta_d > 100:
                st.warning("Alpha + Beta exceed 100%!")

            bonus_split = max(0, 100 - alpha_d - beta_d)
            col_d1, col_d2, col_d3 = st.columns(3)
            with col_d1:
                st.metric("Billable Bonus", f"{alpha_d}%")
            with col_d2:
                st.metric("Admin Bonus", f"{beta_d}%")
            with col_d3:
                st.metric("Bonus Retained", f"{bonus_split}%")

            model_d_params = ModelDParams(
                base_draw=base_draw_d,
                alpha=alpha_d / 100,
                beta=beta_d / 100,
            )

        # Model F: Equal Split by Ownership
        with st.expander("[F] Equal Split by Ownership"):
            own_s1 = st.number_input(
                "G ownership (%)", min_value=0.0, max_value=100.0, value=33.33
            )
            own_s2 = st.number_input(
                "S ownership (%)", min_value=0.0, max_value=100.0, value=33.33
            )
            own_jr = st.number_input(
                "A ownership (%)", min_value=0.0, max_value=100.0, value=33.34
            )
            total_own = own_s1 + own_s2 + own_jr
            if abs(total_own - 100) > 0.1:
                st.error("Ownership shares must sum to 100%")
                st.stop()

            ownership_shares = {
                "G": own_s1 / 100,
                "S": own_s2 / 100,
                "A": own_jr / 100,
            }


    with col_right:
        # Build the week and run all models
        week = ShopWeek(
            total_revenue=total_revenue,
            shop_expenses=shop_expenses,
            mechanics=mechanics,
        )

        # Only run models if expenses don't exceed revenue
        if distributable > 0:
            results = []
            results.append(model_a_pure_billable(week))
            results.append(model_b_hourly_rate(week))
            results.append(model_c_billable_admin_split(week, model_b_params))
            results.append(model_d_base_plus_billable(week, model_c_params))
            results.append(model_e_base_plus_split(week, model_d_params))
            results.append(model_f_equal_split(week, ownership_shares))

            # Display chart
            fig = bar_all_models(results, distributable, total_revenue)
            st.plotly_chart(fig, use_container_width=True)

            # Display breakdown table
            st.subheader("Pay Breakdown")
            table_data = {}
            for result in results:
                for mechanic_name, pay in result.pays.items():
                    if mechanic_name not in table_data:
                        table_data[mechanic_name] = {}
                    table_data[mechanic_name][result.model_name] = f"${pay:.2f}"

            # Add shop retained row
            table_data["Shop"] = {r.model_name: f"${r.retained:.2f}" for r in results}

            df = pd.DataFrame(table_data).T

            # Style the dataframe: bold the Shop row
            def highlight_shop(row):
                if row.name == "Shop":
                    return ["font-weight: bold; background-color: #f0f0f0"] * len(row)
                return [""] * len(row)

            styled_df = df.style.apply(highlight_shop, axis=1)
            st.dataframe(styled_df, use_container_width=True)

            # Hour totals summary
            st.subheader("Hours & Calculation Breakdown")

            total_billable = week.total_billable_hours
            total_admin = week.total_admin_hours
            total_wrench = sum(m.wrenching_clock_hours for m in week.mechanics)
            total_clock = sum(m.total_clock_hours for m in week.mechanics)

            col_h1, col_h2, col_h3, col_h4 = st.columns(4)
            with col_h1:
                st.metric("Total Billable Hours", f"{total_billable:.1f}")
            with col_h2:
                st.metric("Total Wrenching Clock Hours", f"{total_wrench:.1f}")
            with col_h3:
                st.metric("Total Admin Hours", f"{total_admin:.1f}")
            with col_h4:
                st.metric("TOTAL CLOCK HOURS", f"{total_clock:.1f}")

            # Detailed breakdown for each model
            with st.expander("Detailed Calculation Breakdown"):
                # Model A
                st.subheader("Model A: Pure Billable", divider=False)
                if total_billable > 0:
                    rate_per_billable = distributable / total_billable
                    st.text(f"Distributable: ${distributable:.2f} ÷ {total_billable:.1f} billable hours = ${rate_per_billable:.2f}/hour")
                    for mechanic in mechanics:
                        pay = mechanic.billable_hours * rate_per_billable
                        st.text(f"• {mechanic.name}: {mechanic.billable_hours:.1f} × ${rate_per_billable:.2f} = ${pay:.2f}")
                    st.text("")
                    st.text("Personal Hourly Rates:")
                    for mechanic in mechanics:
                        pay = mechanic.billable_hours * rate_per_billable
                        personal_rate = pay / mechanic.total_clock_hours if mechanic.total_clock_hours > 0 else 0
                        st.text(f"• {mechanic.name}: ${pay:.2f} ÷ {mechanic.total_clock_hours:.1f} total hours = ${personal_rate:.2f}/hour")
                else:
                    st.text("• No billable hours — split equally")
                st.divider()

                # Model B
                st.subheader("Model B: Hourly Rate (All Hours Equal)", divider=False)
                if total_clock > 0:
                    rate_per_hour = distributable / total_clock
                    st.text(f"Distributable: ${distributable:.2f} ÷ {total_clock:.1f} clock hours = ${rate_per_hour:.2f}/hour")
                    for mechanic in mechanics:
                        pay = mechanic.total_clock_hours * rate_per_hour
                        st.text(f"• {mechanic.name}: {mechanic.total_clock_hours:.1f} × ${rate_per_hour:.2f} = ${pay:.2f}")
                    st.text("")
                    st.text("Personal Hourly Rates:")
                    for mechanic in mechanics:
                        pay = mechanic.total_clock_hours * rate_per_hour
                        personal_rate = pay / mechanic.total_clock_hours if mechanic.total_clock_hours > 0 else 0
                        st.text(f"• {mechanic.name}: ${pay:.2f} ÷ {mechanic.total_clock_hours:.1f} total hours = ${personal_rate:.2f}/hour")
                else:
                    st.text("• No hours — split equally")
                st.divider()

                # Model C
                st.subheader("Model C: Billable + Admin Split", divider=False)
                billable_pool = (model_b_params.alpha) * distributable
                admin_pool = (model_b_params.beta) * distributable
                st.text(f"Distributable: ${distributable:.2f}")
                st.text(f"• Billable pool ({model_b_params.alpha*100:.0f}%): ${billable_pool:.2f} ÷ {total_billable:.1f} hours = ${billable_pool/total_billable:.2f}/hour")
                st.text(f"• Admin pool ({model_b_params.beta*100:.0f}%): ${admin_pool:.2f} ÷ {total_admin:.1f} hours = ${admin_pool/total_admin:.2f}/hour")
                if total_billable > 0 and total_admin > 0:
                    billable_rate = billable_pool / total_billable
                    admin_rate = admin_pool / total_admin
                    for mechanic in mechanics:
                        billable_pay = mechanic.billable_hours * billable_rate
                        admin_pay = mechanic.admin_hours * admin_rate
                        total_pay = billable_pay + admin_pay
                        st.text(f"• {mechanic.name}: ({mechanic.billable_hours:.1f} × ${billable_rate:.2f}) + ({mechanic.admin_hours:.1f} × ${admin_rate:.2f}) = ${total_pay:.2f}")
                    st.text("")
                    st.text("Personal Hourly Rates:")
                    for mechanic in mechanics:
                        billable_pay = mechanic.billable_hours * billable_rate
                        admin_pay = mechanic.admin_hours * admin_rate
                        total_pay = billable_pay + admin_pay
                        personal_rate = total_pay / mechanic.total_clock_hours if mechanic.total_clock_hours > 0 else 0
                        st.text(f"• {mechanic.name}: ${total_pay:.2f} ÷ {mechanic.total_clock_hours:.1f} total hours = ${personal_rate:.2f}/hour")
                else:
                    st.text("• No billable or admin hours — split equally")
                st.divider()

                # Model D
                st.subheader("Model D: Base Draw + Billable Bonus", divider=False)
                max_base = distributable / 3
                actual_base_d = min(model_c_params.base_draw, max_base)
                bonus_pool_d = max(0, distributable - (actual_base_d * 3))
                st.text(f"Distributable: ${distributable:.2f}")
                st.text(f"• Base draw: ${actual_base_d:.2f} × 3 people = ${actual_base_d * 3:.2f}")
                st.text(f"• Remaining for bonus: ${bonus_pool_d:.2f} ÷ {total_billable:.1f} billable hours = ${bonus_pool_d/total_billable:.2f}/hour")
                if total_billable > 0:
                    bonus_rate_d = bonus_pool_d / total_billable
                    for mechanic in mechanics:
                        bonus = mechanic.billable_hours * bonus_rate_d
                        total_pay = actual_base_d + bonus
                        st.text(f"• {mechanic.name}: ${actual_base_d:.2f} + ({mechanic.billable_hours:.1f} × ${bonus_rate_d:.2f}) = ${total_pay:.2f}")
                    st.text("")
                    st.text("Personal Hourly Rates:")
                    for mechanic in mechanics:
                        bonus = mechanic.billable_hours * bonus_rate_d
                        total_pay = actual_base_d + bonus
                        personal_rate = total_pay / mechanic.total_clock_hours if mechanic.total_clock_hours > 0 else 0
                        st.text(f"• {mechanic.name}: ${total_pay:.2f} ÷ {mechanic.total_clock_hours:.1f} total hours = ${personal_rate:.2f}/hour")
                else:
                    st.text("• No billable hours — bonus split equally")
                st.divider()

                # Model E
                st.subheader("Model E: Base Draw + Billable/Admin Bonus Split", divider=False)
                max_base_e = distributable / 3
                actual_base_e = min(model_d_params.base_draw, max_base_e)
                bonus_pool_e = max(0, distributable - (actual_base_e * 3))
                billable_bonus_pool_e = (model_d_params.alpha) * bonus_pool_e
                admin_bonus_pool_e = (model_d_params.beta) * bonus_pool_e
                st.text(f"Distributable: ${distributable:.2f}")
                st.text(f"• Base draw: ${actual_base_e:.2f} × 3 people = ${actual_base_e * 3:.2f}")
                st.text(f"• Remaining for bonus: ${bonus_pool_e:.2f}")
                st.text(f"  ◦ Billable bonus ({model_d_params.alpha*100:.0f}%): ${billable_bonus_pool_e:.2f} ÷ {total_billable:.1f} hours = ${billable_bonus_pool_e/total_billable:.2f}/hour")
                st.text(f"  ◦ Admin bonus ({model_d_params.beta*100:.0f}%): ${admin_bonus_pool_e:.2f} ÷ {total_admin:.1f} hours = ${admin_bonus_pool_e/total_admin:.2f}/hour")
                if total_billable > 0 and total_admin > 0:
                    billable_bonus_rate_e = billable_bonus_pool_e / total_billable
                    admin_bonus_rate_e = admin_bonus_pool_e / total_admin
                    for mechanic in mechanics:
                        billable_bonus = mechanic.billable_hours * billable_bonus_rate_e
                        admin_bonus = mechanic.admin_hours * admin_bonus_rate_e
                        total_pay = actual_base_e + billable_bonus + admin_bonus
                        st.text(f"• {mechanic.name}: ${actual_base_e:.2f} + ({mechanic.billable_hours:.1f} × ${billable_bonus_rate_e:.2f}) + ({mechanic.admin_hours:.1f} × ${admin_bonus_rate_e:.2f}) = ${total_pay:.2f}")
                    st.text("")
                    st.text("Personal Hourly Rates:")
                    for mechanic in mechanics:
                        billable_bonus = mechanic.billable_hours * billable_bonus_rate_e
                        admin_bonus = mechanic.admin_hours * admin_bonus_rate_e
                        total_pay = actual_base_e + billable_bonus + admin_bonus
                        personal_rate = total_pay / mechanic.total_clock_hours if mechanic.total_clock_hours > 0 else 0
                        st.text(f"• {mechanic.name}: ${total_pay:.2f} ÷ {mechanic.total_clock_hours:.1f} total hours = ${personal_rate:.2f}/hour")
                else:
                    st.text("• No billable or admin hours — bonus split equally")
                st.divider()

                # Model F
                st.subheader("Model F: Equal Split by Ownership", divider=False)
                st.text(f"Distributable: ${distributable:.2f}")
                st.text(f"• Ownership: G={ownership_shares['G']*100:.2f}%, S={ownership_shares['S']*100:.2f}%, A={ownership_shares['A']*100:.2f}%")
                for mechanic in mechanics:
                    share = ownership_shares[mechanic.name]
                    pay = distributable * share
                    st.text(f"• {mechanic.name}: ${distributable:.2f} × {share*100:.2f}% = ${pay:.2f}")
                st.text("")
                st.text("Personal Hourly Rates:")
                for mechanic in mechanics:
                    share = ownership_shares[mechanic.name]
                    pay = distributable * share
                    personal_rate = pay / mechanic.total_clock_hours if mechanic.total_clock_hours > 0 else 0
                    st.text(f"• {mechanic.name}: ${pay:.2f} ÷ {mechanic.total_clock_hours:.1f} total hours = ${personal_rate:.2f}/hour")

            # Show notes
            has_notes = any(r.notes for r in results)
            if has_notes:
                with st.expander("Notes & Edge Cases"):
                    for result in results:
                        if result.notes:
                            st.write(f"**{result.model_name}:**")
                            for note in result.notes:
                                st.write(f"  • {note}")
        else:
            st.error(
                "Expenses exceed revenue. Adjust your revenue or expenses to continue."
            )

# ============================================================================
# TAB 2: JUNIOR RISK ANALYSIS
# ============================================================================

if False:  # with tab2 (hidden)
    st.subheader("How Does Job Complexity Affect the A Mechanic's Pay?")
    st.markdown(
        """
This chart shows what happens to the junior mechanic's pay as the job mix shifts
from all-easy jobs (left) to all-complex jobs (right). This is the core anxiety:
how does the chosen model protect the junior on rough weeks?
"""
    )

    col_ctrl_1, col_ctrl_2, col_ctrl_3 = st.columns(3)

    with col_ctrl_1:
        base_revenue = st.number_input(
            "Base weekly revenue ($)", min_value=2000.0, value=5000.0, step=100.0
        )
        scale_revenue = st.checkbox("Scale revenue by job complexity", value=True)

    with col_ctrl_2:
        min_acceptable = st.number_input(
            "Safety floor (minimum acceptable pay $)",
            min_value=100.0,
            value=400.0,
            step=50.0,
        )

    with col_ctrl_3:
        expense_pct = st.slider(
            "Expenses as % of revenue", min_value=0, max_value=50, value=20, step=1
        )

    # Build sweep data
    risk_data = []
    complexity_range = list(range(0, 101, 5))

    # Model parameters (use current values from Tab 1, or defaults)
    alpha = st.slider(
        "Model B: Alpha (%)",
        min_value=0,
        max_value=100,
        value=70,
        step=5,
        key="risk_alpha",
    )
    beta = st.slider(
        "Model B: Beta (%)",
        min_value=0,
        max_value=100,
        value=20,
        step=5,
        key="risk_beta",
    )
    base_draw_risk = st.slider(
        "Model C: Base draw ($)",
        min_value=0.0,
        max_value=1000.0,
        value=400.0,
        step=50.0,
        key="risk_base_draw",
    )

    for complexity_pct in complexity_range:
        # Interpolate between "typical week" and "all complex week"
        pct = complexity_pct / 100.0

        # Senior hours stay constant
        senior1_billable = 35
        senior1_wrench = 30
        senior1_admin = 5

        senior2_billable = 35
        senior2_wrench = 32
        senior2_admin = 5

        # A transitions from all easy (10 billable) to all complex (0 billable)
        junior_billable = int(10 * (1 - pct))
        junior_wrench = int(14 * (1 - pct))
        if complexity_pct == 100:
            junior_wrench = 0
        junior_admin = int(30 + 10 * pct)

        # Revenue scaling
        if scale_revenue:
            # Easy jobs are lower-margin; complex jobs are higher
            sweep_revenue = base_revenue * (1 - 0.15 * pct)
        else:
            sweep_revenue = base_revenue

        expenses = sweep_revenue * (expense_pct / 100)
        distributable_risk = max(0, sweep_revenue - expenses)

        # Build the week
        mechanics_risk = [
            MechanicHours(
                name="G",
                role="senior",
                billable_hours=senior1_billable,
                wrenching_clock_hours=senior1_wrench,
                admin_hours=senior1_admin,
            ),
            MechanicHours(
                name="S",
                role="senior",
                billable_hours=senior2_billable,
                wrenching_clock_hours=senior2_wrench,
                admin_hours=senior2_admin,
            ),
            MechanicHours(
                name="A",
                role="junior",
                billable_hours=junior_billable,
                wrenching_clock_hours=junior_wrench,
                admin_hours=junior_admin,
            ),
        ]

        week_risk = ShopWeek(
            total_revenue=sweep_revenue,
            shop_expenses=expenses,
            mechanics=mechanics_risk,
        )

        # Run all models
        r_a = model_a_pure_billable(week_risk)
        r_b = model_b_hourly_rate(week_risk)
        r_c = model_c_billable_admin_split(
            week_risk, ModelBParams(alpha=alpha / 100, beta=beta / 100)
        )
        r_d = model_d_base_plus_billable(week_risk, ModelCParams(base_draw=base_draw_risk))
        r_e = model_e_base_plus_split(
            week_risk, ModelDParams(base_draw=base_draw_risk, alpha=0.70, beta=0.20)
        )
        r_f = model_f_equal_split(week_risk)

        risk_data.append(
            {
                "complexity_pct": complexity_pct,
                "Model A": r_a.pays["A"],
                "Model B": r_b.pays["A"],
                "Model C": r_c.pays["A"],
                "Model D": r_d.pays["A"],
                "Model E": r_e.pays["A"],
                "Model F": r_f.pays["A"],
            }
        )

    fig_risk = line_junior_risk(risk_data, min_acceptable)
    st.plotly_chart(fig_risk, use_container_width=True)

    st.markdown(
        """
**Interpretation:**
- **Model C** is designed to protect the junior mechanic with a guaranteed base draw.
- **Model A** is harsh: the junior's pay drops to $0 on weeks with no easy jobs.
- **Model E** always pays equally, regardless of work mix.
- The shaded red line marks the minimum acceptable pay — which models keep the junior above it?
"""
    )

# ============================================================================
# TAB 3: SCENARIO GRID
# ============================================================================

if False:  # with tab3 (hidden)
    st.subheader("All Scenarios Compared Across All Models")

    view_type = st.radio(
        "View type:",
        ["Heatmap (Quick Overview)", "Grouped Bars (Detailed Drill-Down)"],
    )

    col_scen, col_model = st.columns(2)

    with col_scen:
        scenarios_to_show = st.multiselect(
            "Scenarios to include:",
            [name for name, _ in PREDEFINED_SCENARIOS],
            default=[name for name, _ in PREDEFINED_SCENARIOS],
        )

    with col_model:
        models_to_show = st.multiselect(
            "Models to include:",
            ["Model A", "Model B", "Model C", "Model D", "Model E", "Model F"],
            default=["Model A", "Model B", "Model C", "Model D", "Model E", "Model F"],
        )

    # Run all scenarios with all models
    all_results_grid = {}
    for scenario_name, scenario_week in PREDEFINED_SCENARIOS:
        if scenario_name not in scenarios_to_show:
            continue

        results_for_scenario = []
        results_for_scenario.append(model_a_pure_billable(scenario_week))
        results_for_scenario.append(model_b_hourly_rate(scenario_week))
        results_for_scenario.append(
            model_c_billable_admin_split(
                scenario_week, ModelBParams(alpha=0.70, beta=0.20)
            )
        )
        results_for_scenario.append(model_d_base_plus_billable(scenario_week, ModelCParams(base_draw=400)))
        results_for_scenario.append(
            model_e_base_plus_split(
                scenario_week, ModelDParams(base_draw=400, alpha=0.70, beta=0.20)
            )
        )
        results_for_scenario.append(model_f_equal_split(scenario_week))

        all_results_grid[scenario_name] = results_for_scenario

    # Build heatmap data
    if view_type == "Heatmap (Quick Overview)":
        heatmap_rows = []
        heatmap_cols = []
        heatmap_values = []

        for scenario_name in scenarios_to_show:
            for result in all_results_grid[scenario_name]:
                if result.model_name not in models_to_show:
                    continue

                for mechanic_name, pay in result.pays.items():
                    heatmap_rows.append(f"{scenario_name}")
                    heatmap_cols.append(f"{mechanic_name} — {result.model_name}")
                    heatmap_values.append(pay)

        # Reshape into a proper heatmap matrix
        unique_scenarios = list(scenarios_to_show)
        unique_cols = set(heatmap_cols)
        unique_cols = sorted(
            list(unique_cols),
            key=lambda x: (
                [m for m in ["Model A", "Model B", "Model C", "Model D", "Model E"]
                 if m in x][0] if any(m in x for m in ["Model A", "Model B", "Model C", "Model D", "Model E"]) else "ZZZ",
                x.split(" — ")[0],
            ),
        )

        matrix_data = []
        for scenario in unique_scenarios:
            row = []
            for col in unique_cols:
                mechanic, model = col.rsplit(" — ", 1)
                matching_results = [
                    r
                    for r in all_results_grid[scenario]
                    if r.model_name == model
                ]
                if matching_results:
                    pay = matching_results[0].pays.get(mechanic, 0)
                    row.append(pay)
                else:
                    row.append(0)
            matrix_data.append(row)

        heatmap_df = pd.DataFrame(matrix_data, index=unique_scenarios, columns=unique_cols)

        fig_heatmap = heatmap_scenario_grid(heatmap_df)
        st.plotly_chart(fig_heatmap, use_container_width=True)

    else:  # Grouped bars
        mechanic_names = ["G", "S", "A"]
        fig_bars = bar_scenario_grid(all_results_grid, mechanic_names)
        st.plotly_chart(fig_bars, use_container_width=True)

    st.markdown(
        """
**How to read this:**
- **Heatmap**: Each cell is one person's pay under one model in one scenario.
  Darker colors = higher pay. Look for patterns across rows (do some scenarios
  consistently disadvantage someone?) or columns (do some models favor one person?).
- **Grouped bars**: Easier to compare models directly for a specific mechanic.
  Look for which model keeps everyone above a "fair" threshold.
"""
    )
