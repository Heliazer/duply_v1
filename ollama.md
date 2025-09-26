# Informe: Formas de interactuar con Gemma 3 usando Ollama

## 1. Requisitos previos
- Contar con **Ollama 0.6 o superior** instalado.  
- Descargar el modelo deseado con:  
  ```bash
  ollama pull gemma3

Perfecto, aquí tienes el informe en **Markdown** listo para usar en tu proyecto o como README:

````markdown
# Informe: Formas de interactuar con Gemma 3 usando Ollama

## 1. Requisitos previos
- Contar con **Ollama 0.6 o superior** instalado.  
- Descargar el modelo deseado con:  
  ```bash
  ollama pull gemma3
````

* También pueden usarse variantes específicas como `gemma3:1b`, `gemma3:12b` o `gemma3:27b`.

---

## 2. Uso desde la línea de comandos (CLI)

### a) Sesión interactiva

Permite conversar directamente con el modelo desde la terminal:

```bash
ollama run gemma3
```

El prompt se escribe en vivo y las respuestas aparecen en pantalla.
Para salir se utiliza `/bye`.

### b) Prompt en una sola línea

Ejecuta el modelo con un prompt dado sin abrir sesión interactiva:

```bash
ollama run gemma3 "Explica la paradoja de Fermi en 5 puntos."
```

---

## 3. API REST de Ollama

Ollama expone endpoints locales en `http://localhost:11434` para integrar Gemma 3 en aplicaciones.

### ⚠️ IMPORTANTE: Formato de respuesta de Ollama

**Por defecto, Ollama devuelve respuestas en STREAMING**, no un JSON único. Esto significa que la respuesta viene como múltiples objetos JSON separados por líneas:

```json
{"model":"gemma3","response":"La","done":false}
{"model":"gemma3","response":" Segunda","done":false}
{"model":"gemma3","response":" Guerra","done":false}
...
{"model":"gemma3","response":"","done":true}
```

**Para obtener un JSON único**, usar `"stream": false` en la petición.

### a) Endpoint `/api/generate` (completado de texto)

#### Con streaming (por defecto):
```bash
curl http://localhost:11434/api/generate -d '{
  "model": "gemma3",
  "prompt": "Resumí en 100 palabras la Segunda Guerra Mundial."
}'
```

**Procesar respuesta streaming en Python:**
```python
import requests
import json

response = requests.post(url, json=data)
response_text = ""
for line in response.text.strip().split('\n'):
    if line.strip():
        chunk = json.loads(line)
        response_text += chunk.get("response", "")
        if chunk.get("done", False):
            break
```

#### Sin streaming (JSON único):
```bash
curl http://localhost:11434/api/generate -d '{
  "model": "gemma3",
  "prompt": "Resumí en 100 palabras la Segunda Guerra Mundial.",
  "stream": false
}'
```

**Procesar respuesta sin streaming:**
```python
response = requests.post(url, json=data)
result = response.json()
print(result["response"])
```

### b) Endpoint `/api/chat` (modo conversacional)

Permite mantener historial de mensajes con roles (`system`, `user`, `assistant`):

```bash
curl http://localhost:11434/api/chat -d '{
  "model": "gemma3",
  "messages": [
    { "role": "system", "content": "Sé conciso." },
    { "role": "user", "content": "¿Qué es la hipótesis de Sapir-Whorf?" }
  ],
  "stream": false
}'
```

> **Nota:** El endpoint `/api/chat` también usa streaming por defecto. Aplicar la misma lógica de procesamiento que con `/api/generate`.

---

## 4. Interacción multimodal (texto + imágenes)

Gemma 3 puede procesar imágenes en consultas. Se envían en formato **Base64** a través del endpoint `/api/chat`:

```bash
curl http://localhost:11434/api/chat -d '{
  "model": "gemma3",
  "messages": [
    {
      "role": "user",
      "content": "Describe el diagrama.",
      "images": ["<BASE64_DE_LA_IMAGEN>"]
    }
  ],
  "stream": false
}'
```

---

## 5. Comandos útiles de gestión en Ollama

* **Listar modelos instalados:**

  ```bash
  ollama list
  ```
* **Ver información del modelo:**

  ```bash
  ollama show gemma3
  ```
* **Actualizar un modelo:**

  ```bash
  ollama pull gemma3
  ```

---

## 6. Elección de tamaño de modelo

* **1B / 4B:** ligeros, ideales para CPU o GPU modesta.
* **12B:** balance entre capacidad y consumo.
* **27B:** mayor calidad de salida, requiere GPU potente.

---

## 7. Resumen

Gemma 3 puede usarse con Ollama de cuatro formas principales:

1. **CLI interactiva:** conversación en vivo en la terminal.
2. **CLI con prompt directo:** ejecutar consultas en una sola línea.
3. **API REST `/api/generate`:** respuestas a prompts simples.
4. **API REST `/api/chat`:** interacción estilo chat, incluyendo soporte multimodal con imágenes.

Estas modalidades permiten desde un uso personal sencillo hasta la integración profesional en aplicaciones y servicios.

```

¿Quieres que te lo prepare también como un **README.md descargable** (archivo real) para que lo uses directamente en tu proyecto?
```
