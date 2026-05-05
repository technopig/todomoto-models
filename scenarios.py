from models import MechanicHours, ShopWeek


def typical_week() -> ShopWeek:
    return ShopWeek(
        total_revenue=6000,
        shop_expenses=1200,
        mechanics=[
            MechanicHours(
                name="G",
                role="senior",
                billable_hours=35,
                wrenching_clock_hours=30,
                admin_hours=5,
            ),
            MechanicHours(
                name="S",
                role="senior",
                billable_hours=35,
                wrenching_clock_hours=32,
                admin_hours=5,
            ),
            MechanicHours(
                name="A",
                role="junior",
                billable_hours=10,
                wrenching_clock_hours=14,
                admin_hours=30,
            ),
        ],
    )


def all_complex_week() -> ShopWeek:
    """The nightmare scenario: all jobs are too complex for the junior."""
    return ShopWeek(
        total_revenue=5500,
        shop_expenses=1200,
        mechanics=[
            MechanicHours(
                name="G",
                role="senior",
                billable_hours=38,
                wrenching_clock_hours=32,
                admin_hours=2,
            ),
            MechanicHours(
                name="S",
                role="senior",
                billable_hours=38,
                wrenching_clock_hours=34,
                admin_hours=2,
            ),
            MechanicHours(
                name="A",
                role="junior",
                billable_hours=0,
                wrenching_clock_hours=0,
                admin_hours=40,
            ),
        ],
    )


def all_easy_week() -> ShopWeek:
    """All jobs are oil changes and safety inspections."""
    return ShopWeek(
        total_revenue=4500,
        shop_expenses=1200,
        mechanics=[
            MechanicHours(
                name="G",
                role="senior",
                billable_hours=20,
                wrenching_clock_hours=18,
                admin_hours=5,
            ),
            MechanicHours(
                name="S",
                role="senior",
                billable_hours=20,
                wrenching_clock_hours=19,
                admin_hours=5,
            ),
            MechanicHours(
                name="A",
                role="junior",
                billable_hours=20,
                wrenching_clock_hours=28,
                admin_hours=30,
            ),
        ],
    )


def slow_week() -> ShopWeek:
    """Below-average week, fewer hours overall."""
    return ShopWeek(
        total_revenue=3500,
        shop_expenses=1200,
        mechanics=[
            MechanicHours(
                name="G",
                role="senior",
                billable_hours=25,
                wrenching_clock_hours=22,
                admin_hours=5,
            ),
            MechanicHours(
                name="S",
                role="senior",
                billable_hours=25,
                wrenching_clock_hours=23,
                admin_hours=5,
            ),
            MechanicHours(
                name="A",
                role="junior",
                billable_hours=8,
                wrenching_clock_hours=12,
                admin_hours=22,
            ),
        ],
    )


def boom_week() -> ShopWeek:
    """High-volume week, lots of billable hours."""
    return ShopWeek(
        total_revenue=9000,
        shop_expenses=1400,
        mechanics=[
            MechanicHours(
                name="G",
                role="senior",
                billable_hours=40,
                wrenching_clock_hours=34,
                admin_hours=5,
            ),
            MechanicHours(
                name="S",
                role="senior",
                billable_hours=40,
                wrenching_clock_hours=36,
                admin_hours=5,
            ),
            MechanicHours(
                name="A",
                role="junior",
                billable_hours=10,
                wrenching_clock_hours=14,
                admin_hours=30,
            ),
        ],
    )


def junior_covers_admin() -> ShopWeek:
    """A handles most admin/shop duties; seniors focus on billable work."""
    return ShopWeek(
        total_revenue=6000,
        shop_expenses=1200,
        mechanics=[
            MechanicHours(
                name="G",
                role="senior",
                billable_hours=38,
                wrenching_clock_hours=32,
                admin_hours=2,
            ),
            MechanicHours(
                name="S",
                role="senior",
                billable_hours=38,
                wrenching_clock_hours=34,
                admin_hours=2,
            ),
            MechanicHours(
                name="A",
                role="junior",
                billable_hours=2,
                wrenching_clock_hours=3,
                admin_hours=48,
            ),
        ],
    )


PREDEFINED_SCENARIOS = [
    ("Typical Week", typical_week()),
    ("All-Complex Week", all_complex_week()),
    ("All-Easy Week", all_easy_week()),
    ("Slow Week", slow_week()),
    ("Boom Week", boom_week()),
    ("A Covers Admin", junior_covers_admin()),
]
