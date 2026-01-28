# AGNO Skills System

> Skills proporcionan a los agentes expertise de dominio estructurado a través de instrucciones, scripts y documentación de referencia.

**Basado en:** [Anthropic Agent Skills Specification](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)

---

## ¿Qué es un Skill?

Un skill es un paquete autocontenido que un Agent puede usar para extender sus capacidades en un dominio específico, o para adquirir una nueva capacidad específica.

Todos los skills contienen:

| Componente | Descripción |
|------------|-------------|
| **Instructions** | Guía detallada sobre cuándo y cómo aplicar el skill (en `SKILL.md`) |
| **Scripts** | Templates de código ejecutable opcionales que el agente puede ejecutar |
| **References** | Documentación de soporte opcional (guías, cheatsheets, ejemplos) |

---

## ¿Por Qué Usar Skills?

### Expertise de Dominio On Demand

En lugar de llenar el system message con instrucciones para cubrir cada caso de uso, los skills te permiten organizar conocimiento de dominio en paquetes enfocados.

El agente carga solo lo que necesita, permitiéndote ahorrar tokens y reducir costos.

### Paquetes de Conocimiento Reutilizables

Crea skills una vez, úsalos en múltiples agentes. Un skill de code review puede compartirse entre tu debugging agent, PR review agent, y code generation agent.

### Descubrimiento Progresivo

Skills usan lazy loading para mantener las ventanas de contexto eficientes:

1. **Browse**: El agente ve resúmenes de skills en su system prompt
2. **Load**: Cuando una tarea coincide con un skill, el agente carga las instrucciones completas
3. **Reference**: El agente accede documentación detallada según sea necesario
4. **Execute**: El agente puede ejecutar scripts del skill

---

## Quick Start

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.skills import Skills, LocalSkills

# Cargar skills desde un directorio
agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    skills=Skills(loaders=[LocalSkills("/path/to/skills")])
)

# El agente ahora tiene acceso a skill tools:
# - get_skill_instructions(skill_name)
# - get_skill_reference(skill_name, reference_path)
# - get_skill_script(skill_name, script_path, execute, args, timeout)
```

---

## Estructura de un Skill

```
my-skill/
├── SKILL.md           # Instrucciones con YAML frontmatter (requerido)
├── scripts/           # Scripts ejecutables opcionales
│   └── helper.py
└── references/        # Documentación de referencia opcional
    └── guide.md
```

---

## Creando Skills

### El Archivo SKILL.md

El `SKILL.md` es el corazón de un skill. Contiene YAML frontmatter con metadata, seguido de instrucciones en markdown.

#### Campos Requeridos

```yaml
---
name: my-skill
description: Short description of what this skill does
---
```

| Campo | Requisitos |
|-------|------------|
| `name` | Lowercase, alfanumérico con guiones, máx 64 caracteres |
| `description` | Resumen breve mostrado en el system prompt del agente, máx 1024 caracteres |

#### Campos Opcionales

```yaml
---
name: code-review
description: Code review assistance with style checking and best practices
license: Apache-2.0
metadata:
  version: "1.0.0"
  author: your-name
  tags: ["python", "code-quality"]
---
```

### Ejemplo Completo de SKILL.md

```markdown
---
name: code-review
description: Code review assistance with style checking and best practices
license: Apache-2.0
metadata:
  version: "1.0.0"
  author: your-name
  tags: ["python", "code-quality"]
---

# Code Review Skill

Use this skill when reviewing code for quality, style, and best practices.

## When to Use

- User asks for code review or feedback
- User wants to improve code quality
- User needs help with refactoring

## Process

1. **Analyze Structure**: Review overall code organization
2. **Check Style**: Look for style guide violations
3. **Identify Issues**: Find bugs, security issues, performance problems
4. **Suggest Improvements**: Provide actionable recommendations

## Best Practices

- Focus on the most impactful issues first
- Explain the "why" behind suggestions
- Provide code examples for fixes
```

---

## Agregando Scripts

Scripts son archivos ejecutables que el agente puede correr. Deben tener una línea shebang.

### Ejemplo Script Python

Crear `scripts/check_style.py`:

```python
#!/usr/bin/env python3
"""Check code style and return results."""

import sys

def check_style(code: str) -> dict:
    issues = []
    lines = code.split('\n')

    for i, line in enumerate(lines, 1):
        if len(line) > 100:
            issues.append(f"Line {i}: exceeds 100 characters")
        if line.endswith(' '):
            issues.append(f"Line {i}: trailing whitespace")

    return {"issues": issues, "count": len(issues)}

if __name__ == "__main__":
    # Read code from stdin or argument
    code = sys.stdin.read() if not sys.argv[1:] else sys.argv[1]
    result = check_style(code)
    print(result)
```

### Ejemplo Script Shell

Crear `scripts/lint.sh`:

```bash
#!/bin/bash
# Run linting on provided file

if [ -z "$1" ]; then
    echo "Usage: lint.sh <file>"
    exit 1
fi

ruff check "$1" 2>&1
```

> **Nota:** Los scripts se ejecutan con el directorio del skill como working directory. El agente puede pasar argumentos cuando ejecuta scripts.

---

## Agregando Referencias

Referencias son archivos de documentación que el agente puede cargar on demand.

### Ejemplo de Referencia

Crear `references/style-guide.md`:

```markdown
# Python Style Guide

## Naming Conventions

- **Variables**: `snake_case`
- **Classes**: `PascalCase`
- **Constants**: `UPPER_SNAKE_CASE`

## Line Length

- Maximum 100 characters per line
- Break long lines at logical points

## Imports

- Standard library imports first
- Third-party imports second
- Local imports third
- Alphabetize within each group
```

---

## Cargando Skills

### LocalSkills Loader

El loader `LocalSkills` lee skills del filesystem local.

#### Cargar desde Directorio de Skills

Si tienes múltiples skills en subdirectorios:

```
skills/
├── code-review/
│   └── SKILL.md
├── git-workflow/
│   └── SKILL.md
└── testing/
    └── SKILL.md
```

```python
from agno.skills import Skills, LocalSkills

# Cargar todos los skills del directorio
skills = Skills(loaders=[LocalSkills("/path/to/skills")])
```

#### Cargar un Solo Skill

```python
from agno.skills import Skills, LocalSkills

# Cargar un solo directorio de skill
skills = Skills(loaders=[LocalSkills("/path/to/skills/code-review")])
```

#### Múltiples Loaders

Puedes combinar múltiples loaders para cargar skills de diferentes ubicaciones:

```python
from agno.skills import Skills, LocalSkills

skills = Skills(loaders=[
    LocalSkills("/path/to/shared-skills"),
    LocalSkills("/path/to/project-skills"),
])
```

> **Nota:** Si skills de diferentes loaders tienen el mismo nombre, el skill del loader posterior sobrescribirá al anterior.

---

## Tools del Agente

Cuando agregas skills a un agente, automáticamente obtiene acceso a estos tools:

| Tool | Descripción |
|------|-------------|
| `get_skill_instructions(skill_name)` | Cargar instrucciones completas para un skill |
| `get_skill_reference(skill_name, reference_path)` | Cargar un documento de referencia |
| `get_skill_script(skill_name, script_path, execute, args, timeout)` | Leer o ejecutar un script |

### Ejemplo: Usando Skill Tools

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.skills import Skills, LocalSkills

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    skills=Skills(loaders=[LocalSkills("/path/to/skills")]),
    instructions=[
        "You have access to specialized skills.",
        "Use get_skill_instructions to load full guidance when needed.",
    ],
)

# El agente usará skills automáticamente cuando sea relevante
agent.print_response("Review this code for best practices: def foo(): pass")
```

---

## Integración con System Prompt

La metadata de skills se agrega automáticamente al system prompt del agente. El agente ve:

- Nombres y descripciones de skills
- Scripts y referencias disponibles
- Instrucciones de cómo cargar detalles completos del skill

Esto permite al agente descubrir y usar skills sin cargar todo de entrada.

---

## Recargar Skills

Si tus skills cambian en runtime, puedes recargarlos:

```python
from agno.skills import Skills, LocalSkills

skills = Skills(loaders=[LocalSkills("/path/to/skills")])

# ... skills son modificados en disco ...

# Recargar para obtener cambios
skills.reload()
```

---

## Manejo de Errores

Skills son validados cuando se cargan. Si la validación falla, se lanza `SkillValidationError`:

```python
from agno.skills import Skills, LocalSkills, SkillValidationError

try:
    skills = Skills(loaders=[LocalSkills("/path/to/skills")])
except SkillValidationError as e:
    print(f"Skill validation failed: {e}")
    print(f"Errors: {e.errors}")
```

---

## Reglas de Validación

### Requisitos de Nombre

- Máximo 64 caracteres
- Solo letras minúsculas, números, y guiones
- No puede empezar o terminar con guión
- No guiones consecutivos (`--`)
- Debe coincidir con el nombre del directorio

### Límites de Campos

| Campo | Máx Longitud |
|-------|--------------|
| name | 64 caracteres |
| description | 1024 caracteres |

### Licencias Válidas

Se aceptan identificadores SPDX comunes: `MIT`, `Apache-2.0`, `GPL-3.0`, `BSD-3-Clause`, etc.

---

## Organizando Múltiples Skills

```
skills/
├── code-review/
│   ├── SKILL.md
│   ├── scripts/
│   └── references/
├── git-workflow/
│   ├── SKILL.md
│   ├── scripts/
│   └── references/
└── testing/
    ├── SKILL.md
    └── references/
```

Cargar todos los skills de una vez:

```python
from agno.skills import Skills, LocalSkills

skills = Skills(loaders=[LocalSkills("/path/to/skills")])
```

---

## Ejemplo Completo

```python
from pathlib import Path
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.skills import Skills, LocalSkills

# Obtener directorio de skills relativo a este archivo
skills_dir = Path(__file__).parent / "skills"

# Crear agente con skills
agent = Agent(
    name="Code Assistant",
    model=OpenAIChat(id="gpt-4o"),
    skills=Skills(loaders=[LocalSkills(str(skills_dir))]),
    instructions=[
        "You are a helpful coding assistant with access to specialized skills."
    ],
    markdown=True,
)

if __name__ == "__main__":
    agent.print_response(
        "Review this Python function:\n\n"
        "def calc(x,y): return x+y"
    )
```

---

## Referencias

- [Anthropic Agent Skills Specification](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- [AGNO Skills Documentation](https://docs.agno.com/basics/skills)
