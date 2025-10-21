# Password Generator MCP Server - Installation Instructions

## Step 1: Move Files to Target Directory

First, copy all the project files to your desired location:

```bash
# Create the target directory
mkdir -p "/Users/lakshyagupta/Desktop/My stuff/Personal Projects/password-generator-mcp-server"

# Copy all files from current workspace to target directory
cp Dockerfile requirements.txt password_generator_server.py README.md CLAUDE.md "/Users/lakshyagupta/Desktop/My stuff/Personal Projects/password-generator-mcp-server/"

# Navigate to the project directory
cd "/Users/lakshyagupta/Desktop/My stuff/Personal Projects/password-generator-mcp-server"
```

## Step 2: Build Docker Image

```bash
docker build -t password-generator-mcp-server .
```

## Step 3: Create Custom Catalog

```bash
# Create catalogs directory if it doesn't exist
mkdir -p ~/.docker/mcp/catalogs

# Create or edit custom.yaml
nano ~/.docker/mcp/catalogs/custom.yaml
```

Add this entry to custom.yaml:

```yaml
version: 2
name: custom
displayName: Custom MCP Servers
registry:
  password-generator:
    title: "Password Generator"
    type: server
    dateAdded: "2025-01-21T00:00:00Z"
    image: password-generator-mcp-server:latest
    ref: ""
    readme: ""
    toolsUrl: ""
    source: ""
    upstream: ""
    icon: ""
    tools:
      - name: generate_password
      - name: generate_passphrase
      - name: check_password_strength
      - name: generate_api_key
      - name: generate_pin
      - name: generate_batch_passwords
      - name: generate_secure_phrase
    metadata:
      category: productivity
      tags:
        - security
        - passwords
        - authentication
        - tokens
      license: MIT
      owner: local
```

## Step 4: Update Registry

```bash
# Edit registry file
nano ~/.docker/mcp/registry.yaml
```

Add this entry under the existing `registry:` key:

```yaml
registry:
  # ... existing servers ...
  password-generator:
    ref: ""
```

**IMPORTANT**: The entry must be under the `registry:` key, not at the root level.

## Step 5: Configure Claude Desktop

Find your Claude Desktop config file:

- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
- **Linux**: `~/.config/Claude/claude_desktop_config.json`

Edit the file and ensure your custom catalog is included:

```json
{
  "mcpServers": {
    "mcp-toolkit-gateway": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "-v",
        "/var/run/docker.sock:/var/run/docker.sock",
        "-v",
        "/Users/lakshyagupta/.docker/mcp:/mcp",
        "docker/mcp-gateway",
        "--catalog=/mcp/catalogs/docker-mcp.yaml",
        "--catalog=/mcp/catalogs/custom.yaml",
        "--config=/mcp/config.yaml",
        "--registry=/mcp/registry.yaml",
        "--tools-config=/mcp/tools.yaml",
        "--transport=stdio"
      ]
    }
  }
}
```

Replace `/Users/lakshyagupta` with your actual home directory path:

- **macOS**: `/Users/your_username`
- **Windows**: `C:\\Users\\your_username` (use double backslashes)
- **Linux**: `/home/your_username`

## Step 6: Restart Claude Desktop

1. Quit Claude Desktop completely
2. Start Claude Desktop again
3. Your password generation tools should appear!

## Step 7: Test Your Server

```bash
# Verify it appears in the list
docker mcp server list

# If you don't see your server, check logs:
docker logs [container_name]
```

## Usage Examples

Once configured, try these commands in Claude Desktop:

- "Generate a 20-character password with symbols"
- "Create a 5-word passphrase for my WiFi"
- "Check the strength of 'MyPassword123!'"
- "Generate a hex API key that's 64 characters long"
- "Create 8 passwords for my team, each 14 characters"
- "Generate a secure phrase with a space theme"

Your Password Generator MCP Server is now ready to create secure credentials on demand!
