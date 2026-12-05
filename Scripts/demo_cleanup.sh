# 3.1 Список рецептов ДО
uv run python -c "
import httpx, json
r = httpx.get('http://localhost:8000/api/entities/recipe')
print(json.dumps(r.json(), indent=2, ensure_ascii=False))
"

# 3.2 Взять id номенклатуры из первого рецепта
NOM_ID=$(uv run python -c "
import httpx
r = httpx.get('http://localhost:8000/api/entities/recipe')
print(r.json()[0]['ingredients'][0]['nomenclature']['id'])
")
echo "Удаляем номенклатуру: $NOM_ID"

# 3.3 Удалить
uv run python -c "
import httpx
r = httpx.delete('http://localhost:8000/api/entities/nomenclature/$NOM_ID')
print(f'HTTP {r.status_code}')
print(r.text)
"

# 3.4 Список рецептов ПОСЛЕ
uv run python -c "
import httpx, json
r = httpx.get('http://localhost:8000/api/entities/recipe')
print(json.dumps(r.json(), indent=2, ensure_ascii=False))
"

# 3.5 Логи
tail -n 20 logs/app.log
