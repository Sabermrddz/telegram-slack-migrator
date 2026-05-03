# Telegram to Slack Migration Tool

A Python script that migrates messages from a Telegram group to a Slack channel using webhooks.

## Features

- ✅ Fetches all messages from a Telegram group
- ✅ Sends messages to Slack with proper formatting
- ✅ Preserves message order (oldest to newest)
- ✅ Includes sender information and timestamps
- ✅ Media file indicators (images, documents, etc.)
- ✅ Rate limiting and retry logic for reliability
- ✅ Comprehensive logging with file output
- ✅ Error handling and progress tracking

## Requirements

- Python 3.7 or higher
- Telegram account with API credentials
- Slack workspace with webhook access

## Installation

1. **Clone or download the project:**
   ```bash
   cd SCLACK
   ```

2. **Install dependencies:**
   ```bash
   pip install telethon aiohttp python-dotenv
   ```

## Configuration

1. **Create a `.env` file in the project directory:**
   ```
   TELEGRAM_API_ID=your_api_id_here
   TELEGRAM_API_HASH=your_api_hash_here
   TELEGRAM_GROUP=@group_username_or_id
   SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
   ```

### Getting Telegram Credentials

1. Go to [https://my.telegram.org](https://my.telegram.org)
2. Login with your phone number
3. Select "API development tools"
4. Create an app (if not already created)
5. Copy your `API ID` and `API Hash`

### Creating a Slack Webhook

1. Go to your Slack workspace settings
2. Navigate to "Apps and integrations" → "Manage apps"
3. Search for "Incoming Webhooks"
4. Click "Add to Slack"
5. Select a channel and authorize
6. Copy the webhook URL

## Usage

Run the script:
```bash
python script.py
```

The script will:
1. Connect to Telegram
2. Authenticate (first run may require QR code or phone verification)
3. Fetch all messages from the specified group
4. Send each message to Slack with a 1.2-second delay
5. Display progress and final statistics

## Configuration Options

You can customize these settings in `script.py`:

| Setting | Default | Purpose |
|---------|---------|---------|
| `SLACK_RATE_LIMIT_DELAY` | 1.2 | Seconds between each Slack message |
| `MAX_RETRIES` | 3 | Failed send retry attempts |
| `INCLUDE_MEDIA_INFO` | True | Show indicator for media files |
| `BATCH_SIZE` | 100 | Messages fetched per batch |
| `LOG_LEVEL` | INFO | Logging verbosity |

## Output

The script generates:
- **Console logs** - Real-time migration progress
- **migration.log** - Detailed log file with timestamps

## Message Format

Messages are formatted in Slack as:
- **Author**: Sender name from Telegram
- **Message Body**: Original text with media indicators
- **Timestamp**: Original post date/time
- **Color**: Blue (#4A90E2) for visual distinction

## Troubleshooting

**"Invalid API ID/Hash"**
- Verify your credentials at [https://my.telegram.org](https://my.telegram.org)

**"429 Rate Limit" error**
- The script automatically handles Slack rate limits by backing off
- Increase `SLACK_RATE_LIMIT_DELAY` if needed

**"Webhook URL not found"**
- Verify your Slack webhook URL is correct
- Ensure the webhook channel still exists

**"Connection timeout"**
- Check your internet connection
- Verify Telegram API is accessible from your network

**"No messages found"**
- Ensure the group name/ID is correct
- Verify you have access to the specified group

## Tips

- For large groups (1000+ messages), migration may take several minutes
- Keep the terminal window open until migration completes
- All messages are preserved in `migration.log` for reference
- You can interrupt with `Ctrl+C` and re-run to continue (skipped messages are not re-sent)

## License

Use freely for personal or organizational purposes.

## Support

For issues or questions, check the logs in `migration.log` for detailed error information.
