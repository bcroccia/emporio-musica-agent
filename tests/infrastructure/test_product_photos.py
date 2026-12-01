"""As regras de foto ligam cada produto ao tipo certo de instrumento, e toda foto tem autoria e licença."""
from __future__ import annotations

from pathlib import Path

import pytest

from emporio_agent.infrastructure.json_product_photos import JsonProductPhotoResolver

DATA = Path(__file__).resolve().parents[2] / "data"
RESOLVER = JsonProductPhotoResolver(DATA / "product_photos.json")


@pytest.mark.parametrize(("name", "category", "photo"), [
    ("Takamine GD20 Dreadnought Natural", "Violões", "steel-natural.jpg"),
    ("Yamaha C40 Nylon Natural", "Violões", "classical.jpg"),
    ("Takamine GC5CE Elétrico Nylon Natural", "Violões", "electro-acoustic.jpg"),
    ("Rozini RV-174 7 Cordas Nylon Natural", "Violões", "seven-string.jpg"),
    ("Giannini GF-1R Aço Folk Sunburst", "Violões", "steel-sunburst.jpg"),
    ("Kala KA-15S Soprano Mogno", "Ukuleles", "ukulele.jpg"),
    ("Fender Stratocaster American Pro II", "Guitarras", "electric.jpg"),
])
def test_photo_follows_instrument_type(name: str, category: str, photo: str) -> None:
    found = RESOLVER.photo_for(name, category)
    assert found["url"] == f"/media/products/{photo}" and found["illustrative"] is True


def test_every_photo_exists_with_author_and_license() -> None:
    for photo in RESOLVER._photos.values():  # noqa: SLF001 - conferência do próprio arquivo de dados
        assert (DATA / "product_photos" / photo["file"]).is_file()
        assert photo["license"].startswith("CC") and photo["author"] and photo["source"].startswith("https://")


def test_unknown_category_and_missing_file_have_no_photo(tmp_path: Path) -> None:
    assert RESOLVER.photo_for("Flauta", "Sopros") is None
    assert JsonProductPhotoResolver(tmp_path / "missing.json").photo_for("x", "Violões") is None
