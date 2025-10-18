#!/usr/bin/env python3
"""
RIP.ie Condolence Scraper

A CLI tool to scrape condolences from RIP.ie obituary pages.
"""

import requests
import click
import json
import csv
import time
import re
from typing import List, Dict, Optional


class RipIeScraper:
    """Scraper for RIP.ie condolence pages."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
    def parse_notice_url(self, notice_url: str) -> int:
        """Extract the obituary ID from the notice URL."""
        # Support both formats:
        # https://rip.ie/death-notice/john-ryan-dublin-ranelagh-100000
        # https://rip.ie/death-notice/condolences/john-ryan-dublin-ranelagh-100000
        
        # Try the condolences URL format first
        match = re.search(r'/death-notice/condolences/.+-(\d+)(?:\?|$)', notice_url)
        if match:
            obituary_id = int(match.group(1))
            return obituary_id
        
        # Fall back to the standard death notice URL format
        match = re.search(r'/death-notice/(?!condolences).+-(\d+)(?:\?|$)', notice_url)
        if match:
            obituary_id = int(match.group(1))
            return obituary_id
        
        raise ValueError(f"Could not extract obituary ID from URL: {notice_url}. Supported formats:\n"
                        f"  - https://rip.ie/death-notice/john-ryan-dublin-ranelagh-100000\n"
                        f"  - https://rip.ie/death-notice/condolences/john-ryan-dublin-ranelagh-100000")
    
    def scrape_page(self, death_notice_id: int, page: int = 1, records: int = 60) -> tuple[List[Dict], bool]:
        """
        Scrape a single page of condolences using GraphQL API.
        
        Returns:
            tuple: (list of condolences, has_more_pages)
        """
        click.echo(f"Fetching page {page}...")
        
        # GraphQL query and variables
        graphql_query = {
            "operationName": "getCondolencesForDeathNotice",
            "variables": {
                "deathNoticeId": death_notice_id,
                "list": {
                    "page": page,
                    "records": records,
                    "sortField": "a.createdAt",
                    "sortDirection": "DESC"
                }
            },
            "query": """query getCondolencesForDeathNotice($deathNoticeId: Float!, $list: ListInput!) {
                getCondolencesForDeathNotice(deathNoticeId: $deathNoticeId, query: $list) {
                    records {
                        id
                        author
                        message
                    }
                    perPage
                    count
                    page
                }
            }"""
        }
        
        try:
            # Make GraphQL request
            response = self.session.post(
                'https://rip.ie/api/graphql',
                json=graphql_query,
                headers={'Content-Type': 'application/json'}
            )
            response.raise_for_status()
            
            # Parse response
            data = response.json()
            
            if 'errors' in data:
                raise Exception(f"GraphQL errors: {data['errors']}")
            
            condolences_data = data['data']['getCondolencesForDeathNotice']
            
            # Extract condolences
            condolences = []
            records_list = condolences_data.get('records', [])
            
            for record in records_list:
                condolence = {
                    'id': record.get('id'),
                    'message': record.get('message', '').strip(),
                    'author': record.get('author', 'Anonymous').strip()
                }
                condolences.append(condolence)
            
            # Check pagination info
            current_page = condolences_data.get('page', 1)
            per_page = condolences_data.get('perPage', 60)
            total_count = condolences_data.get('count', 0)
            
            # Calculate if there are more pages
            total_pages = (total_count + per_page - 1) // per_page  # Ceiling division
            has_more = current_page < total_pages
            
            click.echo(f"Found {len(condolences)} condolences (page {current_page} of {total_pages}, total: {total_count})")
            
            return condolences, has_more
            
        except requests.RequestException as e:
            raise Exception(f"Failed to fetch page {page}: {e}")
        except (json.JSONDecodeError, KeyError) as e:
            raise Exception(f"Failed to parse GraphQL response: {e}")
    
    def scrape_all_pages(self, death_notice_id: int, max_pages: Optional[int] = None) -> List[Dict]:
        """Scrape all pages of condolences using GraphQL API."""
        all_condolences = []
        page = 1
        
        while True:
            if max_pages and page > max_pages:
                break
                
            try:
                condolences, has_more = self.scrape_page(death_notice_id, page)
                
                if not condolences:
                    click.echo("No more condolences found.")
                    break
                
                all_condolences.extend(condolences)
                click.echo(f"Found {len(condolences)} condolences on page {page}")
                
                if not has_more:
                    click.echo("Reached last page.")
                    break
                
                page += 1
                
                # Be respectful with rate limiting
                time.sleep(1)
                
            except Exception as e:
                click.echo(f"Error on page {page}: {e}", err=True)
                break
        
        return all_condolences
    
    def save_data(self, condolences: List[Dict], filename: str, format_type: str):
        """Save condolences data to file."""
        if format_type == 'json':
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(condolences, f, indent=2, ensure_ascii=False)
        
        elif format_type == 'csv':
            if not filename.endswith('.csv'):
                filename += '.csv'
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                if condolences:
                    fieldnames = condolences[0].keys()
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(condolences)
        
        elif format_type == 'txt':
            if not filename.endswith('.txt'):
                filename += '.txt'
            with open(filename, 'w', encoding='utf-8') as f:
                for i, c in enumerate(condolences, 1):
                    f.write(f"Condolence ID: {c['id']}\n")
                    f.write(f"From: {c['author']}\n")
                    f.write(f"Message: {c['message']}\n")
                    f.write("-" * 50 + "\n\n")


@click.command()
@click.argument('notice_url')
@click.option('--output', '-o', default='condolences.json', help='Output file name')
@click.option('--format', '-f', type=click.Choice(['json', 'csv', 'txt']), default='json', help='Output format')
@click.option('--all-pages', '-a', is_flag=True, help='Scrape all pagination pages')
@click.option('--max-pages', '-m', type=int, help='Maximum number of pages to scrape')
@click.option('--records-per-page', '-r', type=int, default=60, help='Number of records per page (default: 60)')
def main(notice_url, output, format, all_pages, max_pages, records_per_page):
    """
    Scrape condolences from a RIP.ie obituary page using GraphQL API.
    
    NOTICE_URL can be either format:
    - https://rip.ie/death-notice/john-ryan-dublin-ranelagh-100000
    - https://rip.ie/death-notice/condolences/john-ryan-dublin-ranelagh-100000
    
    The tool will automatically extract the death notice ID and use the GraphQL API.
    """
    scraper = RipIeScraper()
    
    try:
        # Extract death notice ID from URL
        death_notice_id = scraper.parse_notice_url(notice_url)
        click.echo(f"Extracted death notice ID: {death_notice_id}")
        
        if all_pages:
            click.echo("Scraping all pages using GraphQL API...")
            condolences = scraper.scrape_all_pages(death_notice_id, max_pages)
        else:
            click.echo("Scraping first page only using GraphQL API...")
            condolences, _ = scraper.scrape_page(death_notice_id, records=records_per_page)
        
        if not condolences:
            click.echo("No condolences found. This might be due to:")
            click.echo("1. The obituary has no condolences yet")
            click.echo("2. The death notice ID is incorrect")
            click.echo("3. The GraphQL API has changed")
            return
        
        click.echo(f"Successfully scraped {len(condolences)} condolences")
        
        # Add extension if not present
        if format == 'json' and not output.endswith('.json'):
            output += '.json'
        elif format == 'csv' and not output.endswith('.csv'):
            output += '.csv'
        elif format == 'txt' and not output.endswith('.txt'):
            output += '.txt'
        
        scraper.save_data(condolences, output, format)
        click.echo(f"Data saved to: {output}")
        
        # Show sample of first few condolences
        click.echo("\nSample condolences:")
        for i, condolence in enumerate(condolences[:3], 1):
            click.echo(f"{i}. From: {condolence['author']}")
            message_preview = condolence['message'][:100] + "..." if len(condolence['message']) > 100 else condolence['message']
            click.echo(f"   Message: {message_preview}")
            click.echo()
        
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        return 1

if __name__ == '__main__':
    main()