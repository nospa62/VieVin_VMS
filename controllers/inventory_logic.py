def calculate_new_weighted_average(old_qty, old_cost, new_qty, new_cost):
    """
    Υπολογίζει τη νέα τιμή κόστους βάσει του Μέσου Σταθμικού Όρου.
    Formula: ((Old Qty * Old Cost) + (New Qty * New Cost)) / Total Qty
    """
    total_qty = old_qty + new_qty
    if total_qty == 0:
        return 0.0

    total_value = (old_qty * old_cost) + (new_qty * new_cost)
    return round(total_value / total_qty, 2)


def allocate_extra_costs(extra_cost_total, total_bottles):
    """
    Υπολογίζει το επιπλέον κόστος ανά φιάλη (Μεταφορικά + Εκτελωνιστικά).
    """
    if total_bottles == 0:
        return 0.0
    return extra_cost_total / total_bottles