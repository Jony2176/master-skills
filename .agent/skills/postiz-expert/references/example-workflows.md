# Workflows de Ejemplo

## Workflow 1: Multi-Platform Video Publisher (HTTP Request)

Este workflow descarga un video, lo sube a Postiz, y lo publica en múltiples plataformas.

### Diagrama
```
[Configure] → [Download Video] → [Upload to Postiz] → [Get Integrations] → [Switch by Platform]
                                                                                    ↓
                                                            [TikTok] [YouTube] [Instagram]
                                                                         ↓
                                                                  [Schedule Post]
```

### JSON del Workflow

```json
{
  "name": "Postiz Multi-Platform Video Publisher",
  "nodes": [
    {
      "parameters": {
        "assignments": {
          "assignments": [
            {
              "id": "0f5772c0-1f84-45e9-b131-8be1c8dd6d85",
              "name": "postiz_api",
              "value": "http://localhost:5000/api/public/v1",
              "type": "string"
            },
            {
              "id": "781d5f1b-1724-4cd4-9e0d-916de65b43e5",
              "name": "share_video_url",
              "value": "https://cdn.pixabay.com/video/2023/08/31/178472-859955927_small.mp4?download",
              "type": "string"
            },
            {
              "id": "f3d9536a-3dc9-4673-b774-0434ca64575f",
              "name": "share_title",
              "value": "Summer is coming",
              "type": "string"
            }
          ]
        },
        "options": {}
      },
      "type": "n8n-nodes-base.set",
      "typeVersion": 3.4,
      "position": [-512, 144],
      "id": "b095783e-3057-4ab6-9ba2-c5d898a880e5",
      "name": "Configure me"
    },
    {
      "parameters": {
        "url": "={{ $json.share_video_url }}",
        "options": {}
      },
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.2,
      "position": [-288, 144],
      "id": "7728220d-24bf-4c20-beb6-2f3cc931300e",
      "name": "Download video"
    },
    {
      "parameters": {
        "method": "POST",
        "url": "={{ $('Configure me').item.json.postiz_api }}/upload",
        "authentication": "genericCredentialType",
        "genericAuthType": "httpHeaderAuth",
        "sendBody": true,
        "contentType": "multipart-form-data",
        "bodyParameters": {
          "parameters": [
            {
              "parameterType": "formBinaryData",
              "name": "file",
              "inputDataFieldName": "data"
            }
          ]
        },
        "options": {}
      },
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.2,
      "position": [-64, 144],
      "id": "8d54ff4d-a822-440b-80b9-c705a5f3ad40",
      "name": "Upload video to Postiz"
    },
    {
      "parameters": {
        "url": "={{ $('Configure me').item.json.postiz_api }}/integrations",
        "authentication": "genericCredentialType",
        "genericAuthType": "httpHeaderAuth",
        "options": {}
      },
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.2,
      "position": [144, 144],
      "id": "851e19c4-9b64-4e7a-9172-8f3ab49af04b",
      "name": "Get Postiz integrations"
    },
    {
      "parameters": {
        "rules": {
          "values": [
            {
              "conditions": {
                "options": {
                  "caseSensitive": true,
                  "leftValue": "",
                  "typeValidation": "strict",
                  "version": 2
                },
                "conditions": [
                  {
                    "leftValue": "={{ $json.identifier }}",
                    "rightValue": "tiktok",
                    "operator": {
                      "type": "string",
                      "operation": "equals"
                    }
                  }
                ],
                "combinator": "and"
              },
              "renameOutput": true,
              "outputKey": "tiktok"
            },
            {
              "conditions": {
                "options": {
                  "caseSensitive": true,
                  "leftValue": "",
                  "typeValidation": "strict",
                  "version": 2
                },
                "conditions": [
                  {
                    "leftValue": "={{ $json.identifier }}",
                    "rightValue": "youtube",
                    "operator": {
                      "type": "string",
                      "operation": "equals"
                    }
                  }
                ],
                "combinator": "and"
              },
              "renameOutput": true,
              "outputKey": "youtube"
            },
            {
              "conditions": {
                "options": {
                  "caseSensitive": true,
                  "leftValue": "",
                  "typeValidation": "strict",
                  "version": 2
                },
                "conditions": [
                  {
                    "leftValue": "={{ $json.identifier }}",
                    "rightValue": "instagram",
                    "operator": {
                      "type": "string",
                      "operation": "contains"
                    }
                  }
                ],
                "combinator": "and"
              },
              "renameOutput": true,
              "outputKey": "instagram"
            },
            {
              "conditions": {
                "options": {
                  "caseSensitive": true,
                  "leftValue": "",
                  "typeValidation": "strict",
                  "version": 2
                },
                "conditions": [
                  {
                    "leftValue": "={{ $json.identifier }}",
                    "rightValue": "linkedin",
                    "operator": {
                      "type": "string",
                      "operation": "equals"
                    }
                  }
                ],
                "combinator": "and"
              },
              "renameOutput": true,
              "outputKey": "linkedin"
            }
          ]
        },
        "options": {}
      },
      "type": "n8n-nodes-base.switch",
      "typeVersion": 3.2,
      "position": [336, 144],
      "id": "896c2334-509e-43fb-8369-c22e6da17898",
      "name": "Switch by Platform"
    },
    {
      "parameters": {
        "method": "POST",
        "url": "={{ $('Configure me').item.json.postiz_api }}/posts",
        "authentication": "genericCredentialType",
        "genericAuthType": "httpHeaderAuth",
        "sendBody": true,
        "specifyBody": "json",
        "jsonBody": "={\n  \"type\": \"schedule\",\n  \"date\": \"{{ $now.plus(1, 'days').toISO() }}\",\n  \"tags\": [],\n  \"shortLink\": false,\n  \"posts\": [\n    {\n      \"integration\": {\n        \"id\": \"{{ $('Switch by Platform').item.json.id }}\"\n      },\n      \"value\": [\n        {\n          \"content\": \"{{ $('Configure me').item.json.share_title }}\",\n          \"image\": [\n            {\n              \"id\": \"{{ $('Upload video to Postiz').item.json.id }}\",\n              \"path\": \"{{ $('Upload video to Postiz').item.json.path }}\"\n            }\n          ]\n        }\n      ],\n      \"settings\": {\n        \"title\": \"{{ $('Configure me').item.json.share_title }}\"\n      }\n    }\n  ]\n}",
        "options": {}
      },
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.2,
      "position": [576, 144],
      "id": "5e637e3f-8c54-481e-9bb8-6ee95bb6c881",
      "name": "Schedule Post"
    }
  ],
  "connections": {
    "Configure me": {
      "main": [
        [{"node": "Download video", "type": "main", "index": 0}]
      ]
    },
    "Download video": {
      "main": [
        [{"node": "Upload video to Postiz", "type": "main", "index": 0}]
      ]
    },
    "Upload video to Postiz": {
      "main": [
        [{"node": "Get Postiz integrations", "type": "main", "index": 0}]
      ]
    },
    "Get Postiz integrations": {
      "main": [
        [{"node": "Switch by Platform", "type": "main", "index": 0}]
      ]
    },
    "Switch by Platform": {
      "main": [
        [{"node": "Schedule Post", "type": "main", "index": 0}],
        [{"node": "Schedule Post", "type": "main", "index": 0}],
        [{"node": "Schedule Post", "type": "main", "index": 0}],
        [{"node": "Schedule Post", "type": "main", "index": 0}]
      ]
    }
  },
  "settings": {
    "executionOrder": "v1"
  }
}
```

### Configuración Requerida

1. **Header Auth Credential**: Crear credencial con tu API Key de Postiz
2. **Configure me node**: Actualizar `postiz_api` con tu URL

---

## Workflow 2: LinkedIn Publisher (Nodo Comunitario)

Este workflow usa el nodo comunitario `n8n-nodes-postiz` para publicar en LinkedIn.

### Diagrama
```
[Manual Trigger] → [Postiz Node]
```

### JSON del Workflow

```json
{
  "name": "Postiz LinkedIn Publisher - Community Node",
  "nodes": [
    {
      "parameters": {},
      "type": "n8n-nodes-base.manualTrigger",
      "typeVersion": 1,
      "position": [0, 0],
      "id": "72090342-cce7-4e46-916f-730d6e384c31",
      "name": "When clicking 'Execute workflow'"
    },
    {
      "parameters": {
        "date": "={{ $now.plus(1, 'hours').toISO() }}",
        "posts": {
          "post": [
            {
              "integrationId": "cmixw6xwz0001pb7wh3ejei2t",
              "settings": {
                "setting": [
                  {
                    "key": "__type",
                    "stringValue": "linkedin"
                  }
                ]
              },
              "value": {
                "contentItem": [
                  {
                    "content": "🚀 Post automático desde n8n + Postiz - NEXUM Labs funcionando! #Marketing #Automation #LegalTech"
                  }
                ]
              }
            }
          ]
        }
      },
      "type": "n8n-nodes-postiz.postiz",
      "typeVersion": 1,
      "position": [220, 0],
      "id": "ef9cfb30-c6ad-4884-8192-72c31ddb6983",
      "name": "Postiz",
      "credentials": {
        "postizApi": {
          "id": "WezE1UUA32gSG2lm",
          "name": "Postiz account"
        }
      }
    }
  ],
  "connections": {
    "When clicking 'Execute workflow'": {
      "main": [
        [{"node": "Postiz", "type": "main", "index": 0}]
      ]
    }
  },
  "settings": {
    "executionOrder": "v1"
  }
}
```

### Configuración del Nodo Comunitario

**Credenciales (Postiz account)**:
| Campo | Valor |
|-------|-------|
| Host | `http://localhost:5000/api` |
| API Key | Tu API Key de Postiz |

**Parámetros del nodo**:
| Campo | Valor |
|-------|-------|
| Integration ID | ID de tu integración (ej: `cmixw6xwz0001pb7wh3ejei2t`) |
| Settings → Key | `__type` |
| Settings → Value | `linkedin` (o `linkedin-page` para páginas) |
| Content | Tu contenido del post |

---

## Workflow 3: Publicación Inmediata LinkedIn (Nodo Comunitario - Testado)

Este es el workflow exacto que funcionó en la sesión de troubleshooting.

### JSON del Workflow

```json
{
  "name": "Postiz LinkedIn - Immediate Post (TESTED)",
  "nodes": [
    {
      "parameters": {},
      "type": "n8n-nodes-base.manualTrigger",
      "typeVersion": 1,
      "position": [0, 0],
      "id": "f6d68aa2-29a4-419f-9dfe-54c60d47d11f",
      "name": "When clicking 'Execute workflow'"
    },
    {
      "parameters": {
        "date": "2025-12-09T02:09:12",
        "posts": {
          "post": [
            {
              "integrationId": "cmixw6xwz0001pb7wh3ejei2t",
              "settings": {
                "setting": [
                  {
                    "key": "__type",
                    "stringValue": "post"
                  }
                ]
              },
              "value": {
                "contentItem": [
                  {
                    "content": "🚀 Test desde n8n + Postiz - NEXUM Labs funcionando!"
                  }
                ]
              }
            }
          ]
        }
      },
      "type": "n8n-nodes-postiz.postiz",
      "typeVersion": 1,
      "position": [208, 0],
      "id": "820e10b9-4cee-4b38-8739-cbcea3ca787d",
      "name": "Postiz",
      "credentials": {
        "postizApi": {
          "id": "WezE1UUA32gSG2lm",
          "name": "Postiz account"
        }
      }
    }
  ],
  "connections": {
    "When clicking 'Execute workflow'": {
      "main": [
        [{"node": "Postiz", "type": "main", "index": 0}]
      ]
    }
  },
  "settings": {
    "executionOrder": "v1"
  }
}
```

### Notas Importantes

1. **Integration ID**: El ID `cmixw6xwz0001pb7wh3ejei2t` es específico de NEXUM Labs. Obtené el tuyo desde `/api/public/v1/integrations`

2. **Settings `__type`**: Para LinkedIn personal usa `"post"` o `"linkedin"`. Para LinkedIn Page usa `"linkedin-page"`

3. **Host del credential**: DEBE ser `http://IP:5000/api` (sin `/public/v1`) para evitar errores de SSL

---

## Workflow 4: Content Pipeline con AI (HTTP Request)

Workflow avanzado que genera contenido con AI, crea imagen, y publica.

### Diagrama
```
[Trigger] → [AI Generate Content] → [Generate Image] → [Upload to Postiz] → [Create Post]
```

### JSON del Workflow

```json
{
  "name": "Postiz AI Content Pipeline",
  "nodes": [
    {
      "parameters": {},
      "type": "n8n-nodes-base.manualTrigger",
      "typeVersion": 1,
      "position": [0, 0],
      "name": "Trigger"
    },
    {
      "parameters": {
        "assignments": {
          "assignments": [
            {
              "name": "postiz_api",
              "value": "http://localhost:5000/api/public/v1",
              "type": "string"
            },
            {
              "name": "integration_id",
              "value": "YOUR_INTEGRATION_ID",
              "type": "string"
            },
            {
              "name": "topic",
              "value": "Marketing automation for law firms",
              "type": "string"
            }
          ]
        }
      },
      "type": "n8n-nodes-base.set",
      "typeVersion": 3.4,
      "position": [220, 0],
      "name": "Config"
    },
    {
      "parameters": {
        "model": "gpt-4o-mini",
        "messages": {
          "values": [
            {
              "content": "=Write a LinkedIn post about: {{ $json.topic }}. Make it engaging, professional, and include relevant hashtags. Max 280 characters."
            }
          ]
        }
      },
      "type": "@n8n/n8n-nodes-langchain.openAi",
      "typeVersion": 1,
      "position": [440, 0],
      "name": "Generate Content"
    },
    {
      "parameters": {
        "method": "POST",
        "url": "={{ $('Config').item.json.postiz_api }}/posts",
        "authentication": "genericCredentialType",
        "genericAuthType": "httpHeaderAuth",
        "sendBody": true,
        "specifyBody": "json",
        "jsonBody": "={\n  \"type\": \"now\",\n  \"shortLink\": false,\n  \"tags\": [],\n  \"posts\": [{\n    \"integration\": {\"id\": \"{{ $('Config').item.json.integration_id }}\"},\n    \"value\": [{\"content\": \"{{ $json.text }}\", \"image\": []}],\n    \"settings\": {\"__type\": \"linkedin\"}\n  }]\n}"
      },
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.2,
      "position": [660, 0],
      "name": "Post to LinkedIn"
    }
  ],
  "connections": {
    "Trigger": {
      "main": [[{"node": "Config", "type": "main", "index": 0}]]
    },
    "Config": {
      "main": [[{"node": "Generate Content", "type": "main", "index": 0}]]
    },
    "Generate Content": {
      "main": [[{"node": "Post to LinkedIn", "type": "main", "index": 0}]]
    }
  },
  "settings": {
    "executionOrder": "v1"
  }
}
```

---

## Comparación: HTTP Request vs Nodo Comunitario

| Aspecto | HTTP Request | Nodo Comunitario |
|---------|--------------|------------------|
| **Instalación** | Ninguna | `npm install n8n-nodes-postiz` |
| **Flexibilidad** | Alta (control total) | Media (opciones predefinidas) |
| **Facilidad** | Media | Alta |
| **SSL Issues** | Configurable | Requiere HTTP interno |
| **Debugging** | Ver respuesta completa | Mensajes de error simplificados |
| **Recomendado para** | Workflows complejos | Posts simples |

## Tips para Importar Workflows

1. Copiar el JSON del workflow
2. En n8n: Workflows → Import from File/URL
3. Pegar el JSON
4. Actualizar:
   - `postiz_api` con tu URL
   - `integration_id` con tu ID
   - Credenciales con tu API Key
