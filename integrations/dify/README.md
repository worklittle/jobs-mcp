# Worklittle

**Author:** worklittle
**Version:** 0.1.0
**Type:** tool
**Source:** https://github.com/worklittle/jobs-mcp/tree/main/integrations/dify

## Description

Worklittle is a free job search API. This plugin lets Dify apps and agents search 7.5M+ open jobs from company career pages and read full job details. Every result links straight to the employer's own posting.

## Tools

| Tool | What it does |
| --- | --- |
| Search Jobs | Search by title, skill or company. Optional filters for location, workplace (remote, hybrid, on-site), employment type and posting age. |
| Get Job Details | Full description, pay when listed, level, locations and the posting link for one job id from Search Jobs. |

## Setup

1. Sign in at [worklittle.com](https://worklittle.com) and create an API key at [worklittle.com/business/api-keys](https://worklittle.com/business/api-keys) with the `jobs:read` permission.
2. In Dify, open **Plugins**, install **Worklittle**, and click **Authorize**.
3. Paste the key (it starts with `sk-wl-api01-`). Dify checks it with one test search.

## Usage

Add the tools to an Agent app or a Workflow. Example prompts for an agent:

- "Find remote data analyst jobs posted this week."
- "Show nursing jobs in Austin, TX, then open the details of the first one."

## Connection

The plugin calls `https://api.worklittle.com` (`GET /jobs` and `GET /jobs/{id}`) over HTTPS with your key in the `Authorization` header. No other host is contacted.

API docs: https://docs.worklittle.com

## Privacy

See [PRIVACY.md](PRIVACY.md) and https://worklittle.com/privacy.

## Support

support@worklittle.com
