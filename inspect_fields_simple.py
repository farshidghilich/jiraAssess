#!/usr/bin/env python3
"""
Inspect Jira Issue Fields - بررسی فیلدهای یک تسک جیرا
Usage: python inspect_fields_simple.py ISSUE_KEY
"""

import httpx
import asyncio
import json
import sys
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from config import Config
from jira_client import JiraClient

console = Console(force_terminal=True, legacy_windows=False)


async def inspect_issue_fields(issue_key: str):
    """بررسی تمام فیلدهای یک تسک."""
    
    config = Config()
    jira_client = JiraClient(require_openai=False)
    
    url = f"{jira_client.base_url}/issue/{issue_key}"
    
    params = {
        "expand": "renderedFields,names,schema",
        "fields": "*all"
    }
    
    try:
        async with httpx.AsyncClient(timeout=config.REQUEST_TIMEOUT, verify=False) as client:
            response = await client.get(
                url,
                auth=jira_client.auth,
                headers=jira_client.headers,
                params=params
            )
            response.raise_for_status()
            data = response.json()
            
            console.print(Panel(f"[bold green]Issue: {issue_key}[/bold green]", expand=False))
            console.print(f"[cyan]Summary:[/cyan] {data.get('fields', {}).get('summary', 'N/A')}\n")
            
            # نمایش فیلدهای اصلی
            console.print("[bold yellow]Main Fields:[/bold yellow]")
            fields = data.get('fields', {})
            
            main_fields = {
                'description': fields.get('description'),
                'assignee': fields.get('assignee'),
                'reporter': fields.get('reporter'),
                'status': fields.get('status'),
                'priority': fields.get('priority'),
            }
            
            for field_name, field_value in main_fields.items():
                if field_value:
                    if isinstance(field_value, dict):
                        if 'displayName' in field_value:
                            console.print(f"  - {field_name}: {field_value.get('displayName')}")
                        elif 'name' in field_value:
                            console.print(f"  - {field_name}: {field_value.get('name')}")
                        else:
                            console.print(f"  - {field_name}: [dim]{type(field_value).__name__}[/dim]")
                    else:
                        value_str = str(field_value)[:100]
                        console.print(f"  - {field_name}: {value_str}")
            
            # نمایش تمام custom fields
            console.print("\n[bold yellow]Custom Fields (customfield_*):[/bold yellow]")
            
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("Field ID", style="cyan", width=20)
            table.add_column("Type", style="yellow", width=15)
            table.add_column("Value", style="white")
            
            custom_fields = {k: v for k, v in fields.items() if k.startswith('customfield_')}
            
            for field_id, field_value in sorted(custom_fields.items()):
                if field_value is not None:  # فقط فیلدهایی که مقدار دارند
                    value_type = type(field_value).__name__
                    
                    # فرمت کردن مقدار
                    if isinstance(field_value, dict):
                        if 'displayName' in field_value:
                            value_str = f"User: {field_value.get('displayName')}"
                        elif 'name' in field_value:
                            value_str = f"Name: {field_value.get('name')}"
                        elif 'value' in field_value:
                            value_str = f"Value: {field_value.get('value')}"
                        else:
                            value_str = json.dumps(field_value, indent=2, ensure_ascii=False)[:200]
                    elif isinstance(field_value, list):
                        if len(field_value) > 0:
                            first_item = field_value[0]
                            if isinstance(first_item, dict):
                                if 'displayName' in first_item:
                                    value_str = f"Users: {', '.join([u.get('displayName', '?') for u in field_value])}"
                                elif 'name' in first_item:
                                    value_str = f"Items: {', '.join([u.get('name', '?') for u in field_value])}"
                                else:
                                    value_str = f"List[{len(field_value)}]: {json.dumps(first_item, indent=2, ensure_ascii=False)[:100]}"
                            else:
                                value_str = f"List: {', '.join(map(str, field_value))}"
                        else:
                            value_str = "Empty list"
                    elif isinstance(field_value, str):
                        value_str = field_value[:100] + ("..." if len(field_value) > 100 else "")
                    else:
                        value_str = str(field_value)[:100]
                    
                    table.add_row(field_id, value_type, value_str)
            
            console.print(table)
            
            # ذخیره کامل در فایل JSON
            output_file = f"issue_{issue_key.replace('-', '_')}_fields.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            console.print(f"\n[green]Full data saved to: {output_file}[/green]")
            
            # نمایش field names (اگر موجود باشد)
            if 'names' in data:
                console.print("\n[bold yellow]Field Names Mapping:[/bold yellow]")
                names = data['names']
                custom_names = {k: v for k, v in names.items() if k.startswith('customfield_')}
                
                for field_id, field_name in sorted(custom_names.items()):
                    if field_id in fields and fields[field_id] is not None:
                        console.print(f"  {field_id} -> {field_name}")
            
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        import traceback
        traceback.print_exc()


async def main():
    """Main execution."""
    if len(sys.argv) < 2:
        console.print("[red]Usage: python inspect_fields_simple.py ISSUE_KEY[/red]")
        console.print("[yellow]Example: python inspect_fields_simple.py PLT-123[/yellow]")
        sys.exit(1)
    
    issue_key = sys.argv[1]
    
    console.print("\n" + "="*80)
    console.print("[bold blue]Jira Issue Field Inspector[/bold blue]")
    console.print("="*80 + "\n")
    
    await inspect_issue_fields(issue_key)


if __name__ == "__main__":
    asyncio.run(main())

