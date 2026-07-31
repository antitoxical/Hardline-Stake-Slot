HARDLINE_METER = "hardlineMeter"


def send_hardline_meter_event(gamestate, added: int, source: str) -> None:
    """Record a monotonic, recovery-safe Hardline meter update."""
    gamestate.book.add_event(
        {
            "index": len(gamestate.book.events),
            "type": HARDLINE_METER,
            "meter": int(gamestate.hardline_meter),
            "added": int(added),
            "tierBonus": int(gamestate.hardline_tier_bonus),
            "source": source,
        }
    )


