"""
Command-Line Interface for the Appian Assistant

Provides an interactive CLI for processing tasks and managing the system.
"""

import click
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown

from .assistant import AppianAssistant
from .config import Config

console = Console()


@click.group()
@click.option("--dry-run/--no-dry-run", default=True, help="Run in dry-run mode (no actual deployments)")
@click.pass_context
def cli(ctx, dry_run):
    """AI-Powered Appian Development Assistant"""
    ctx.ensure_object(dict)
    ctx.obj["assistant"] = AppianAssistant(dry_run=dry_run)
    ctx.obj["dry_run"] = dry_run


@cli.command()
@click.argument("task", required=False)
@click.option("--auto-approve", is_flag=True, help="Skip human review")
@click.pass_context
def process(ctx, task, auto_approve):
    """Process a natural language task to generate and deploy Appian objects."""
    assistant = ctx.obj["assistant"]

    if not task:
        # Interactive mode
        console.print("\n[bold cyan]Appian Assistant - Interactive Mode[/bold cyan]")
        console.print("Enter your task description (or 'quit' to exit):\n")
        task = click.prompt("Task")

        if task.lower() in ("quit", "exit", "q"):
            return

    try:
        result = assistant.process_task(task, auto_approve=auto_approve)

        if result["success"]:
            console.print("\n[bold green]✓ Task completed successfully![/bold green]")
        else:
            console.print("\n[bold red]✗ Task failed[/bold red]")
            if "error" in result:
                console.print(f"Error: {result['error']}")

    except Exception as e:
        console.print(f"\n[bold red]Error:[/bold red] {str(e)}")
        import traceback

        traceback.print_exc()


@cli.command()
@click.pass_context
def list_objects(ctx):
    """List all objects in the architecture index."""
    assistant = ctx.obj["assistant"]

    objects = assistant.list_objects()

    if not objects:
        console.print("[yellow]No objects found in architecture index.[/yellow]")
        return

    table = Table(title="Appian Objects")
    table.add_column("Name", style="cyan")
    table.add_column("Type", style="magenta")
    table.add_column("UUID", style="green")

    for obj in objects:
        table.add_row(obj["name"], obj["type"], obj["uuid"])

    console.print(table)


@cli.command()
@click.pass_context
def summary(ctx):
    """Display architecture summary."""
    assistant = ctx.obj["assistant"]

    summary_data = assistant.get_architecture_summary()

    console.print(Panel("[bold]Architecture Summary[/bold]"))
    console.print(f"\nTotal Objects: {summary_data['total_objects']}")
    console.print("\nObjects by Type:")

    for obj_type, count in summary_data["objects_by_type"].items():
        console.print(f"  {obj_type}: {count}")


@cli.command()
@click.option("--type", "obj_type", help="Object type (interface, expression_rule, etc.)")
@click.argument("name")
@click.pass_context
def info(ctx, name, obj_type):
    """Get detailed information about a specific object."""
    assistant = ctx.obj["assistant"]

    obj = assistant.architecture_index.get_object(name)

    if not obj:
        console.print(f"[red]Object not found: {name}[/red]")
        return

    console.print(Panel(f"[bold]{obj.name}[/bold]"))
    console.print(f"\nType: {obj.object_type.value}")
    console.print(f"UUID: {obj.uuid}")

    if obj.description:
        console.print(f"Description: {obj.description}")

    if obj.dependencies:
        console.print(f"\nDependencies: {len(obj.dependencies)}")
        for dep_uuid in obj.dependencies[:5]:  # Show first 5
            dep_obj = assistant.architecture_index.get_object(dep_uuid)
            if dep_obj:
                console.print(f"  - {dep_obj.name}")

    if obj.dependents:
        console.print(f"\nDependents: {len(obj.dependents)}")
        for dep_uuid in obj.dependents[:5]:  # Show first 5
            dep_obj = assistant.architecture_index.get_object(dep_uuid)
            if dep_obj:
                console.print(f"  - {dep_obj.name}")


@cli.command()
@click.pass_context
def interactive(ctx):
    """Start interactive mode for processing multiple tasks."""
    assistant = ctx.obj["assistant"]

    console.print(Panel("[bold cyan]Appian Assistant - Interactive Mode[/bold cyan]"))
    console.print("\nEnter tasks to process. Type 'help' for commands, 'quit' to exit.\n")

    while True:
        try:
            task = click.prompt("\n[Task]", type=str)

            if task.lower() in ("quit", "exit", "q"):
                break

            if task.lower() == "help":
                console.print("\nCommands:")
                console.print("  help     - Show this help")
                console.print("  list     - List all objects")
                console.print("  summary  - Show architecture summary")
                console.print("  quit     - Exit interactive mode")
                console.print("\nOr enter a natural language task to process.")
                continue

            if task.lower() == "list":
                ctx.invoke(list_objects)
                continue

            if task.lower() == "summary":
                ctx.invoke(summary)
                continue

            # Process the task
            result = assistant.process_task(task, auto_approve=False)

            if result["success"]:
                console.print("[bold green]✓ Task completed successfully![/bold green]")
            else:
                console.print("[bold red]✗ Task failed[/bold red]")

        except KeyboardInterrupt:
            console.print("\n\nInterrupted. Type 'quit' to exit.")
        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] {str(e)}")


@cli.command()
def init():
    """Initialize the assistant (create directories and sample data)."""
    config = Config.load()
    config.ensure_paths()

    console.print("[green]✓[/green] Created directory structure")
    console.print("[green]✓[/green] Configuration loaded")
    console.print("\nAppian Assistant initialized successfully!")
    console.print("\nNext steps:")
    console.print("  1. Copy .env.example to .env and configure your API keys")
    console.print("  2. Run 'appian-assistant interactive' to start processing tasks")


def main():
    """Entry point for the CLI."""
    cli(obj={})


if __name__ == "__main__":
    main()
