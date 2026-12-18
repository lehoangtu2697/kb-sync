# KB Sync – Knowledge Base Automation

A Python automation that synchronizes support articles from a Zendesk Help Center with a Gemini File Search Store, keeping the knowledge base up to date for an AI support assistant.

## Features

- Scrapes support articles from the Zendesk API.
- Converts article content into clean Markdown while preserving headings, links, and code blocks.
- Synchronizes articles with Gemini File Search through the Google GenAI SDK.
- Detects new, updated, and unchanged articles using article IDs and SHA-256 content hashes.
- Removes duplicate documents and uploads only new or changed content.
- Runs automatically every day using GitHub Actions, with manual workflow dispatch support.
- Logs synchronization results, including new, updated, skipped, and failed articles.

## Architecture

1. **Scrape:** Fetch support articles from the Zendesk Help Center.
2. **Parse:** Convert each article into Markdown in memory.
3. **Compare:** Match source articles with existing Gemini documents using article IDs and content hashes.
4. **Sync:** Upload new articles, replace updated articles, and skip unchanged articles.
5. **Report:** Log synchronization statistics and File Search Store status.

## Chunking Strategy

Gemini File Search handles document chunking and embedding automatically during ingestion. The project uploads one Markdown document per support article and uses Gemini's default chunking behavior.

The synchronization logs track uploaded documents and Store-level statistics. Gemini's API does not expose the actual number of generated chunks, so an exact chunk count is not reported.

## Setup

**Requirements:** Python 3.12+ and Docker, a Google Gemini API key, and a Gemini File Search Store.

1. Clone the repository:

   ```bash
   git clone https://github.com/lehoangtu2697/kb-sync.git
   cd kb-sync
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Configure environment variables using `.env.sample`:

   ```env
   AI_API_KEY=your_api_key
   AI_STORE_ID=your_file_search_store_id
   ```

4. Run the synchronization:

   ```bash
   python main.py
   ```

## Docker

```bash
docker build -t kb-sync .
docker run --rm \
  -e AI_API_KEY=your_api_key \
  -e AI_STORE_ID=your_file_search_store_id \
  kb-sync
```

## Automated Schedule

GitHub Actions runs the synchronization workflow daily. It can also be triggered manually from the Actions tab.

[View workflow runs](https://github.com/lehoangtu2697/kb-sync/actions)

## AI Assistant Verification

The Gemini File Search Store was tested with both supported and unsupported questions:

- In-scope: Asked how to add a YouTube video to a digital signage display. The assistant returned relevant instructions with an article URL.
- Out-of-scope: Asked about PostgreSQL database replication. The assistant correctly declined to answer because the topic was not covered by the uploaded documentation.

![AI Assistant verification](screenshots/optibot-youtube-answer.png)
