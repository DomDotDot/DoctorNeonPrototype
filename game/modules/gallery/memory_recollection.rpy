# --- MEMORY RECOLLECTION HUB SCREEN (делегирован Книге Воспоминаний) ---
screen memory_recollection():
    tag menu
    modal True
    zorder 25

    use book_recollection_view(initial_tab="gallery", skip_closed=False)
