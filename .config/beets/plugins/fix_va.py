from beets.autotag.match import VA_ARTISTS
from beets.autotag.source import Source
from beets.plugins import BeetsPlugin


def _va_likely(self: Source) -> bool:
    # Trust a single non-VA albumartist over differing track artists.
    albumartists = {i.albumartist.strip() for i in self.items if i.albumartist}
    if len(albumartists) == 1:
        if next(iter(albumartists)).lower() not in VA_ARTISTS:
            return False
    return len({i.artist for i in self.items}) > 1 or any(
        i.comp for i in self.items
    )


class FixVAPlugin(BeetsPlugin):
    def __init__(self) -> None:
        super().__init__()
        Source.va_likely = property(_va_likely)
