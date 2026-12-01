
# ============================================================
# CALCULATION FUNCTIONS
# ============================================================

def calculate_percentage(part, total):
    """Calculate the percentage of a part relative to a total."""

    if total == 0:
        raise ValueError("Total cannot be zero.")

    return (part / total) * 100


def calculate_employee_count(department_counts):
    """Calculate the total number of employees across departments."""

    if not department_counts:
        return 0

    if any(count < 0 for count in department_counts):
        raise ValueError("Employee counts cannot be negative.")

    return sum(department_counts)


def calculate_production_quantity(production_units):
    """Calculate total production across production units."""

    if not production_units:
        return 0

    if any(quantity < 0 for quantity in production_units):
        raise ValueError("Production quantities cannot be negative.")

    return sum(production_units)


def calculate_average_production(daily_production):
    """Calculate average production per day."""

    if not daily_production:
        raise ValueError("Production data cannot be empty.")

    if any(quantity < 0 for quantity in daily_production):
        raise ValueError("Production quantities cannot be negative.")

    return sum(daily_production) / len(daily_production)
