import subprocess
import os
from dagster import asset, Definitions, AssetExecutionContext

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@asset
def ingestion_data(context: AssetExecutionContext):
    """Execute le pipeline dlt : split + chargement dans DuckDB"""
    context.log.info("Lancement de l'ingestion (dlt)")
    subprocess.run(
        ["python", "ingestion/split_data.py"],
        cwd=PROJECT_ROOT, check=True
    )
    subprocess.run(
        ["python", "ingestion/pipelines/load_credit_data.py"],
        cwd=PROJECT_ROOT, check=True
    )
    context.log.info("Ingestion terminee")


@asset(deps=[ingestion_data])
def dbt_transformation(context: AssetExecutionContext):
    """Execute les modeles dbt (staging -> marts)"""
    context.log.info("Lancement de dbt run")
    dbt_project_path = os.path.join(PROJECT_ROOT, "transformation", "karar_credit_scoring")
    subprocess.run(
        ["dbt", "run"],
        cwd=dbt_project_path, check=True
    )
    context.log.info("Transformation dbt terminee")


@asset(deps=[dbt_transformation])
def dbt_tests(context: AssetExecutionContext):
    """Execute les tests qualite dbt"""
    context.log.info("Lancement des tests dbt")
    dbt_project_path = os.path.join(PROJECT_ROOT, "transformation", "karar_credit_scoring")
    subprocess.run(
        ["dbt", "test"],
        cwd=dbt_project_path, check=True
    )
    context.log.info("Tests dbt termines")


@asset(deps=[dbt_tests])
def ml_training(context: AssetExecutionContext):
    """Reentraine le modele ML et l'exporte en pkl"""
    context.log.info("Lancement de l'entrainement ML")
    ml_path = os.path.join(PROJECT_ROOT, "ml")
    subprocess.run(
        ["python", "src/export_model.py"],
        cwd=ml_path, check=True
    )
    context.log.info("Modele ML entraine et exporte")


defs = Definitions(
    assets=[ingestion_data, dbt_transformation, dbt_tests, ml_training]
)