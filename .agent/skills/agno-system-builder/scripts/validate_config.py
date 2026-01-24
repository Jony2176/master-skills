#!/usr/bin/env python3
"""
Script: Validador de Configuración AGNO
=======================================

Valida que un proyecto AGNO esté correctamente configurado.

Uso:
    python validate_config.py
    python validate_config.py --path /ruta/al/proyecto
    python validate_config.py --test-model

Checks realizados:
    - Variables de entorno requeridas
    - Estructura de directorios
    - Dependencias instaladas
    - Conexión con APIs (opcional)
"""

import argparse
import os
import sys
from pathlib import Path
from typing import Tuple, List


class ValidationResult:
    """Resultado de una validación."""
    
    def __init__(self, name: str):
        self.name = name
        self.passed = True
        self.message = ""
        self.warnings: List[str] = []
    
    def fail(self, message: str):
        self.passed = False
        self.message = message
    
    def warn(self, message: str):
        self.warnings.append(message)
    
    def success(self, message: str = ""):
        self.passed = True
        self.message = message


def check_env_vars() -> ValidationResult:
    """Verifica variables de entorno requeridas."""
    
    result = ValidationResult("Variables de Entorno")
    
    # Al menos una API key es requerida
    api_keys = {
        "OPENROUTER_API_KEY": os.getenv("OPENROUTER_API_KEY"),
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
        "ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY"),
        "GOOGLE_API_KEY": os.getenv("GOOGLE_API_KEY"),
    }
    
    configured_keys = [k for k, v in api_keys.items() if v]
    
    if not configured_keys:
        result.fail("No hay API keys configuradas. Configura al menos una.")
        return result
    
    result.success(f"API keys configuradas: {', '.join(configured_keys)}")
    
    # Verificar formato básico de las keys
    for key_name, key_value in api_keys.items():
        if key_value:
            if len(key_value) < 20:
                result.warn(f"{key_name} parece demasiado corta")
            if key_value.startswith("sk-or-v1-") and key_name != "OPENROUTER_API_KEY":
                result.warn(f"{key_name} parece ser una key de OpenRouter")
    
    return result


def check_dotenv_file(project_path: Path) -> ValidationResult:
    """Verifica archivo .env."""
    
    result = ValidationResult("Archivo .env")
    
    env_file = project_path / ".env"
    env_example = project_path / ".env.example"
    
    if not env_file.exists():
        if env_example.exists():
            result.fail(".env no existe. Copia .env.example como .env")
        else:
            result.fail(".env no existe y no hay .env.example")
        return result
    
    result.success(".env existe")
    
    # Verificar que .env no esté en git
    gitignore = project_path / ".gitignore"
    if gitignore.exists():
        content = gitignore.read_text()
        if ".env" not in content:
            result.warn(".env no está en .gitignore - riesgo de seguridad!")
    
    return result


def check_dependencies() -> ValidationResult:
    """Verifica dependencias instaladas."""
    
    result = ValidationResult("Dependencias")
    
    required = ["agno", "dotenv"]
    optional = ["duckduckgo_search", "lancedb", "openai", "anthropic"]
    
    missing_required = []
    installed_optional = []
    
    for pkg in required:
        try:
            __import__(pkg.replace("-", "_"))
        except ImportError:
            missing_required.append(pkg)
    
    for pkg in optional:
        try:
            __import__(pkg.replace("-", "_"))
            installed_optional.append(pkg)
        except ImportError:
            pass
    
    if missing_required:
        result.fail(f"Faltan dependencias requeridas: {', '.join(missing_required)}")
        return result
    
    msg = "Todas las dependencias requeridas instaladas"
    if installed_optional:
        msg += f". Opcionales: {', '.join(installed_optional)}"
    
    result.success(msg)
    return result


def check_project_structure(project_path: Path) -> ValidationResult:
    """Verifica estructura del proyecto."""
    
    result = ValidationResult("Estructura de Proyecto")
    
    required_files = ["main.py", "requirements.txt"]
    recommended_dirs = ["agents", "tools", "data"]
    
    missing_files = []
    missing_dirs = []
    
    for f in required_files:
        if not (project_path / f).exists():
            missing_files.append(f)
    
    for d in recommended_dirs:
        if not (project_path / d).exists():
            missing_dirs.append(d)
    
    if missing_files:
        result.fail(f"Archivos faltantes: {', '.join(missing_files)}")
        return result
    
    result.success("Estructura básica correcta")
    
    if missing_dirs:
        result.warn(f"Directorios recomendados faltantes: {', '.join(missing_dirs)}")
    
    return result


def test_model_connection() -> ValidationResult:
    """Prueba conexión con el modelo LLM."""
    
    result = ValidationResult("Conexión con Modelo")
    
    try:
        from agno.agent import Agent
        from agno.models.openrouter import OpenRouter
        
        # Intentar crear agente y hacer llamada simple
        agent = Agent(
            model=OpenRouter(id="google/gemini-2.5-flash"),
            description="Test agent"
        )
        
        response = agent.run("Di solo 'OK'")
        
        if response and response.content:
            result.success(f"Conexión exitosa. Respuesta: {response.content[:50]}...")
        else:
            result.fail("Conexión establecida pero respuesta vacía")
            
    except ImportError as e:
        result.fail(f"Error de importación: {e}")
    except Exception as e:
        result.fail(f"Error de conexión: {e}")
    
    return result


def print_result(result: ValidationResult):
    """Imprime resultado de validación."""
    
    status = "✅" if result.passed else "❌"
    print(f"{status} {result.name}")
    
    if result.message:
        print(f"   {result.message}")
    
    for warning in result.warnings:
        print(f"   ⚠️  {warning}")


def main():
    parser = argparse.ArgumentParser(
        description="Valida la configuración de un proyecto AGNO"
    )
    parser.add_argument(
        "--path", "-p",
        type=Path,
        default=Path.cwd(),
        help="Ruta al proyecto (default: directorio actual)"
    )
    parser.add_argument(
        "--test-model", "-t",
        action="store_true",
        help="Probar conexión con el modelo LLM"
    )
    
    args = parser.parse_args()
    
    # Cargar .env si existe
    env_path = args.path / ".env"
    if env_path.exists():
        from dotenv import load_dotenv
        load_dotenv(env_path)
    
    print("=" * 50)
    print("🔍 Validador de Configuración AGNO")
    print("=" * 50)
    print(f"📁 Proyecto: {args.path.absolute()}")
    print("=" * 50)
    print()
    
    # Ejecutar validaciones
    results = []
    
    results.append(check_project_structure(args.path))
    results.append(check_dotenv_file(args.path))
    results.append(check_env_vars())
    results.append(check_dependencies())
    
    if args.test_model:
        print("🔄 Probando conexión con modelo...")
        results.append(test_model_connection())
    
    # Imprimir resultados
    print("📋 Resultados:\n")
    
    all_passed = True
    has_warnings = False
    
    for result in results:
        print_result(result)
        if not result.passed:
            all_passed = False
        if result.warnings:
            has_warnings = True
        print()
    
    # Resumen
    print("=" * 50)
    if all_passed:
        if has_warnings:
            print("⚠️  Configuración válida con advertencias")
        else:
            print("✅ Configuración válida - ¡Listo para usar!")
    else:
        print("❌ Configuración inválida - Revisa los errores arriba")
        sys.exit(1)


if __name__ == "__main__":
    main()
