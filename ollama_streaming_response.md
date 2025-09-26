# Ollama API Streaming Response - Problema y Solución

## Problema Original

El script `mio.py` estaba fallando con el siguiente error:

```
requests.exceptions.JSONDecodeError: Extra data: line 2 column 1 (char 93)
```

## Causa del Error

La API de Ollama (`http://localhost:11434/api/generate`) **no devuelve un JSON único**, sino que utiliza **streaming response** donde cada línea es un objeto JSON separado.

Ejemplo de respuesta real de Ollama:
```json
{"model":"gemma:2b","created_at":"2025-09-24T22:07:19.4599321Z","response":"Sure","done":false}
{"model":"gemma:2b","created_at":"2025-09-24T22:07:19.580135Z","response":",","done":false}
{"model":"gemma:2b","created_at":"2025-09-24T22:07:19.7023875Z","response":" I","done":false}
...
{"model":"gemma:2b","created_at":"2025-09-24T22:07:25.5185114Z","response":"","done":true}
```

## Solución Implementada

### Código Original (Con Error)
```python
import requests

response = requests.post(url, json=data)
print(response.json()["response"])  # ❌ Falla porque no es JSON válido
```

### Código Corregido
```python
import requests
import json

response = requests.post(url, json=data)

# Parse streaming JSON response
response_text = ""
for line in response.text.strip().split('\n'):
    if line.strip():
        chunk = json.loads(line)
        response_text += chunk.get("response", "")
        if chunk.get("done", False):
            break

print(response_text)
```

## Explicación de la Solución

1. **Dividir por líneas**: `response.text.strip().split('\n')`
2. **Procesar cada línea**: Cada línea es un JSON separado
3. **Concatenar respuestas**: Sumar todos los fragmentos de `"response"`
4. **Detectar finalización**: Parar cuando `"done": true`

## Parámetros Importantes para Ollama

En el archivo `mio.py` hay parámetros comentados que pueden ser útiles:

```python
data = {
    "model": "gemma:2b",
    "prompt": "tu prompt aquí",
    # "stream": false,      # Para evitar streaming (respuesta única)
    # "format": "json",     # Para forzar respuesta JSON
    # "options": {
    #   "temperature": 0.1,
    #   "top_p": 0.9,
    #   "num_predict": 200
    # }
}
```

## Alternativa: Desactivar Streaming

Si prefieres una respuesta única en lugar de streaming:

```python
data = {
    "model": "gemma:2b",
    "prompt": "tu prompt",
    "stream": false  # ✅ Esto devuelve un JSON único
}

response = requests.post(url, json=data)
result = response.json()
print(result["response"])
```

## Archivo de Contexto

- **Archivo principal**: `mio.py`
- **Propósito**: Clasificación de documentos académicos usando Ollama/Gemma
- **API**: Ollama local en `http://localhost:11434/api/generate`
- **Modelo**: `gemma:2b`