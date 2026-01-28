# Postiz Expert Skill - Updated Version

## Resumen de Actualizaciones

Esta versión actualizada de la skill `postiz-expert` incluye todos los aprendizajes de la sesión de troubleshooting con NEXUM Labs.

### Cambios Principales

#### 1. Redirect URIs Corregidas
- **Antes**: `/api/auth/oauth2/{provider}`
- **Después**: `/integrations/social/{provider}`
- Se agregó sección detallada sobre cómo descubrir la URI correcta

#### 2. LinkedIn Page Requirements
- Documentado que LinkedIn Page requiere **Community Management API**
- Este producto requiere aprobación de LinkedIn (puede tomar días/semanas)
- Sin esta aprobación, OAuth funciona pero la API retorna 403

#### 3. n8n Integration Mejorada
- Agregado soporte para **n8n-nodes-postiz** (nodo comunitario)
- **CRITICAL**: El host debe ser `http://IP:5000/api` (no `/api/public/v1`)
- Solución para errores de certificado SSL autofirmado
- Ejemplo de configuración que funciona para LinkedIn

#### 4. Troubleshooting PM2
- Documentado que Postiz usa PM2 internamente
- Comandos para reiniciar backend específicamente:
  ```bash
  docker exec postiz pm2 restart backend
  ```

#### 5. API Reference Actualizada
- Ejemplos de curl que funcionan
- Notas sobre verificación de Integration ID
- Sección de troubleshooting de API

### Archivos Incluidos

```
postiz-expert/
├── SKILL.md                      # Documento principal (actualizado)
├── README.md                     # Este archivo con configuración de referencia
├── references/
│   ├── api-reference.md          # Referencia API completa
│   ├── docker-compose.md         # Configuración Docker + PM2
│   ├── example-workflows.md      # Ejemplos de workflows
│   ├── n8n-integration.md        # Integración n8n (nodo + HTTP)
│   ├── providers-setup.md        # Setup de proveedores (URIs correctas)
│   └── reverse-proxy.md          # Nginx/Caddy + self-signed SSL
└── workflows/
    ├── postiz-http-request-tested.json     # ⭐ RECOMENDADO - HTTP Request probado
    ├── linkedin-publisher-workflow.json    # Publicación LinkedIn via OAuth
    └── image-generation-subworkflow.json   # Generación imágenes AI
```

## Instalación

### Opción 1: Reemplazar en Claude Projects

1. Ir a tu Claude Project
2. En Knowledge, eliminar la skill `postiz-expert` existente
3. Subir los archivos de esta carpeta manteniendo la estructura

### Opción 2: Copiar manualmente

Si tenés acceso al servidor donde está Claude/skills:

```bash
# Backup de la skill existente
cp -r /mnt/skills/user/postiz-expert /mnt/skills/user/postiz-expert.backup

# Reemplazar con la nueva versión
cp -r postiz-expert/* /mnt/skills/user/postiz-expert/
```

## Configuración de Referencia (NEXUM Labs)

### Postiz
| Campo | Valor |
|-------|-------|
| URL Externa | `https://168.231.98.115:8443` |
| URL Interna | `http://168.231.98.115:5000` |
| Usuario | `admin@nexumlabs.ai` |
| Password | `Nexum2025!` |
| **API Key** | `e35e610bbb160401cd4aa7fbed45ce658840997425cd202b7e8ebde880f0b77c` |

### n8n Credentials (Header Auth)
| Campo | Valor |
|-------|-------|
| Credential Name | `Postiz1` |
| Header Name | `Authorization` |
| Header Value | `e35e610bbb160401cd4aa7fbed45ce658840997425cd202b7e8ebde880f0b77c` |

### n8n HTTP Request Node (Tested & Working)
| Campo | Valor |
|-------|-------|
| Method | `POST` |
| URL | `http://168.231.98.115:5000/api/public/v1/posts` |
| Authentication | `Header Auth` → `Postiz1` |
| Body Type | `JSON` |
| JSON Body | `={{ $json.postBody }}` |

### LinkedIn Integration
| Campo | Valor |
|-------|-------|
| Integration ID | `cmixw6xwz0001pb7wh3ejei2t` |
| Tipo | LinkedIn Personal |
| Nombre | Jonatan Ertel |
| Profile | `jonatan-ertel-1283731a8` |

### Workflows Incluidos
- `workflows/postiz-http-request-tested.json` - **⭐ RECOMENDADO** Workflow HTTP Request probado y funcionando (2025-12-14)
- `workflows/linkedin-publisher-workflow.json` - Publicación directa a LinkedIn via OAuth
- `workflows/image-generation-subworkflow.json` - Generación de imágenes con Gemini/Stability

## Lecciones Aprendidas

1. **Redirect URIs**: Siempre verificar la URI real capturándola del flujo OAuth
2. **SSL**: Para integración entre servicios en el mismo servidor, usar HTTP interno
3. **API Key**: Debe pertenecer al usuario que tiene las integraciones conectadas
4. **Integration ID**: Copiar exactamente - un caracter diferente causa errores
5. **LinkedIn Page**: Requiere aprobación especial de LinkedIn para publicar
6. **PM2**: El container de Postiz usa PM2, puede requerir restart específico del backend
