def validate_stock(current_stock, requested_qty):
    """
    Ελέγχει αν το απόθεμα επαρκεί για την πώληση.
    Returns: True αν επαρκεί, False αν όχι.
    """
    if requested_qty <= 0:
        return False
    return current_stock >= requested_qty