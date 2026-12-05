from Src.Core.abstract_observabile import abstract_observabile
from Src.Core.event_type import event_type
from Src.Dtos.event_dto import event_dto
from Src.Logics.observer import observer
from Src.Logics.storage_manager import storage_manager


class recipe_cleanup_service(abstract_observabile):
    """Наблюдатель: при удалении номенклатуры — вычищает её из всех рецептов."""

    def __new__(cls, *args, **kwargs):
        if not hasattr(cls, "instance"):
            cls.instance = super().__new__(cls)
        return cls.instance

    def __init__(self) -> None:
        observer.add(self)

    def handler(self, event_types: str, params=None) -> None:
        if event_types != event_type.nomenclature_delete():
            return
        if params is None or not hasattr(params, "data"):
            return

        nom_id = params.data.get("id")
        if not nom_id:
            return

        st = storage_manager()
        nomenclature = st.nomenclatures.get(nom_id)
        if nomenclature is None:
            return

        removed_from: list[str] = []

        for recipe in st.recipes.values():
            if self.__remove_from_recipe(recipe, nomenclature):
                removed_from.append(getattr(recipe, "id", ""))

        removed_movements = self.__remove_movements(st, nom_id)

        observer.create(
            event_type.crud_operation(),
            event_dto(
                event_type=event_type.crud_operation(),
                source="recipe_cleanup_service",
                action="cleanup_recipes",
                message=(
                    f"Номенклатура «{nomenclature.name}» удалена из "
                    f"{len(removed_from)} рецептов, "
                    f"удалено {len(removed_movements)} движений"
                ),
                data={
                    "nomenclature_id": nom_id,
                    "nomenclature_name": nomenclature.name,
                    "removed_from_recipes": removed_from,
                    "removed_movements": removed_movements,
                },
            ),
        )

    @staticmethod
    def __remove_movements(st, nom_id: str) -> list[str]:
        """Удалить движения (movements), ссылающиеся на номенклатуру."""
        movements = getattr(st, "movements", None)
        if not isinstance(movements, dict):
            return []

        removed: list[str] = []
        for mid, movement in list(movements.items()):
            nom = getattr(movement, "nomenclature", None)
            if nom is not None and getattr(nom, "id", None) == nom_id:
                del movements[mid]
                removed.append(mid)
        return removed

    @staticmethod
    def __remove_from_recipe(recipe, nomenclature) -> bool:
        """Удалить номенклатуру из состава рецепта. Возвращает True если удалено."""
        remove = getattr(recipe, "remove_ingredient", None)
        if callable(remove):
            try:
                remove(nomenclature)
                return True
            except Exception:
                pass

        for attr, container in vars(recipe).items():
            if not isinstance(container, (dict, list)):
                continue

            if isinstance(container, dict):
                if nomenclature.id in container:
                    del container[nomenclature.id]
                    return True
            else:
                for i, ing in enumerate(container):
                    if getattr(ing, "nomenclature", None) is nomenclature:
                        container.pop(i)
                        return True
        return False
