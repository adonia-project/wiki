#!/usr/bin/env python3
"""
Push updated Okami Metro article to TALOD Miraheze wiki.
"""

import json
import requests

# --- Configuration ---
CONFIG_PATH = r'B:\02_GIT CONNECTED\wiki\sync_config.json'
ARTICLE_PATH = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_current\Okami_Metro.mediawiki'
WIKI_TITLE = 'Okami Metro'
EDIT_SUMMARY = 'Updated line table, verified station counts and line codes'
USER_AGENT = 'Takeru-Sync/1.0 (Letta Code)'


def load_config(path):
    """Load credentials and settings from sync_config.json."""
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_article(path):
    """Load the wiki article text from the local mediawiki file."""
    with open(path, 'r', encoding='utf-8', newline='') as f:
        return f.read()


def get_login_token(session, api_url):
    """Fetch a login token from the MediaWiki API."""
    params = {
        'action': 'query',
        'meta': 'tokens',
        'type': 'login',
        'format': 'json'
    }
    resp = session.get(api_url, params=params)
    resp.raise_for_status()
    data = resp.json()
    return data['query']['tokens']['logintoken']


def login(session, api_url, username, password, login_token):
    """Log in to the wiki using the bot credentials."""
    params = {
        'action': 'login',
        'lgname': username,
        'lgpassword': password,
        'lgtoken': login_token,
        'format': 'json'
    }
    resp = session.post(api_url, data=params)
    resp.raise_for_status()
    data = resp.json()
    if data.get('login', {}).get('result') != 'Success':
        raise RuntimeError(f"Login failed: {data}")
    print(f"Logged in as {username}")
    return data


def get_csrf_token(session, api_url):
    """Fetch a CSRF token (edit token) from the MediaWiki API."""
    params = {
        'action': 'query',
        'meta': 'tokens',
        'format': 'json'
    }
    resp = session.get(api_url, params=params)
    resp.raise_for_status()
    data = resp.json()
    return data['query']['tokens']['csrftoken']


def edit_page(session, api_url, csrf_token, title, text, summary):
    """Push the updated article content to the wiki."""
    params = {
        'action': 'edit',
        'title': title,
        'text': text,
        'summary': summary,
        'token': csrf_token,
        'format': 'json',
        'bot': '1'
    }
    resp = session.post(api_url, data=params)
    resp.raise_for_status()
    data = resp.json()
    if data.get('edit', {}).get('result') != 'Success':
        raise RuntimeError(f"Edit failed: {data}")
    print(f"Successfully edited: {title}")
    print(f"  Page ID: {data['edit'].get('pageid')}")
    print(f"  New revision ID: {data['edit'].get('newrevid')}")
    return data


def main():
    # Load config
    config = load_config(CONFIG_PATH)
    wiki_cfg = config['wiki']
    api_url = wiki_cfg['url']
    username = wiki_cfg['bot_username']
    password = wiki_cfg['bot_password']

    # Load article
    article_text = load_article(ARTICLE_PATH)
    print(f"Loaded article: {len(article_text)} characters")

    # Set up session with User-Agent
    session = requests.Session()
    session.headers.update({
        'User-Agent': USER_AGENT
    })

    # Login
    login_token = get_login_token(session, api_url)
    login(session, api_url, username, password, login_token)

    # Get CSRF token
    csrf_token = get_csrf_token(session, api_url)
    print("Obtained CSRF edit token")

    # Edit the page
    edit_page(session, api_url, csrf_token, WIKI_TITLE, article_text, EDIT_SUMMARY)

    print("\nDone! Article pushed successfully.")


if __name__ == '__main__':
    main()
