from fastapi.testclient import TestClient

from main import app
from Src.Services.logger_service import logger_service
from Src.Logics.observer import observer
from Src.Services.recipe_cleanup_service import recipe_cleanup_service
from Src.Logics.storage_manager import storage_manager


def test_delete_nomenclature_removes_from_recipes(tmp_path):
    """При удалении номенклатуры она исчезает из состава всех рецептов"""
    observer.clear()
    logger_service(log_file=str(tmp_path / "cleanup.log"))
    recipe_cleanup_service()

    st = storage_manager()
    st.convert(True)

    recipe = next(iter(st.recipes.values()))
    if not recipe.ingredients:
        return

    ingredient = recipe.ingredients[0]
    nom = ingredient.nomenclature
    nom_id = nom.id
    initial = len(recipe.ingredients)

    client = TestClient(app)
    r = client.delete(f"/api/entities/nomenclature/{nom_id}")
    assert r.status_code == 204

    remaining_ids = {i.nomenclature.id for i in recipe.ingredients}
    assert nom_id not in remaining_ids
    assert len(recipe.ingredients) == initial - 1

    log_text = (tmp_path / "cleanup.log").read_text(encoding="utf-8")
    assert "nomenclature_delete" in log_text
    assert "cleanup_recipes" in log_text

    observer.clear()
