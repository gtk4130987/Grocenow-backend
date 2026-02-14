import json
from datetime import datetime
from pathlib import Path

input_file = Path("openapi.json")
output_file = Path("API_Documentation.md")

# Load OpenAPI JSON
with open(input_file, "r", encoding="utf-8") as f:
    data = json.load(f)

# Metadata
title = data.get("info", {}).get("title", "FastAPI Project")
version = data.get("info", {}).get("version", "1.0.0")
description = data.get("info", {}).get("description", "API Documentation")
paths = data.get("paths", {})

# Start Markdown
md = []
md.append(f"# {title} API Documentation\n")
md.append(f"**Version:** {version}\n")
md.append(f"**Generated on:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
md.append(f"\n---\n{description}\n---\n")

# Loop through endpoints
for path, methods in paths.items():
    md.append(f"\n## `{path}`\n")
    for method, details in methods.items():
        summary = details.get("summary", "")
        md.append(f"### {method.upper()}: {summary}\n")
        md.append(f"**Description:** {details.get('description', '')}\n")
        md.append(f"**Tags:** {', '.join(details.get('tags', []))}\n")

        # Parameters (query, path, header)
        params = details.get("parameters", [])
        if params:
            md.append("\n**Parameters:**\n")
            md.append("| Name | In | Type | Required | Description |\n")
            md.append("|------|-----|------|----------|-------------|\n")
            for p in params:
                name = p.get('name', '')
                location = p.get('in', '')
                schema = p.get('schema', {})
                param_type = schema.get('type', 'string')
                required = '✓' if p.get('required', False) else '✗'
                desc = p.get('description', '')
                md.append(f"| `{name}` | {location} | {param_type} | {required} | {desc} |\n")
            md.append("\n")

        # Request Body - Handle ALL content types
        if "requestBody" in details:
            request_body = details["requestBody"]
            content = request_body.get("content", {})
            is_required = request_body.get("required", False)
            
            md.append("\n**Request Body:**\n")
            md.append(f"*Required:* {'Yes' if is_required else 'No'}\n\n")
            
                        # Handle application/json
            if "application/json" in content:
                md.append("*Content-Type:* `application/json`\n\n")
                schema = content["application/json"].get("schema", {})
                example = content["application/json"].get("example")
                
                if example:
                    md.append("**Example:**\n")
                    md.append(json.dumps(example, indent=2))
                    md.append("\n```\n\n")
                elif "$ref" in schema:
                    md.append(f"**Schema:** `{schema['$ref']}`\n\n")

            
            # Handle multipart/form-data (file uploads, forms)
            elif "multipart/form-data" in content:
                md.append("*Content-Type:* `multipart/form-data`\n\n")
                schema = content["multipart/form-data"].get("schema", {})
                properties = schema.get("properties", {})
                required_fields = schema.get("required", [])
                
                if properties:
                    md.append("**Form Fields:**\n")
                    md.append("| Field | Type | Required | Description |\n")
                    md.append("|-------|------|----------|-------------|\n")
                    
                    for field_name, field_schema in properties.items():
                        field_type = field_schema.get("type", "string")
                        field_format = field_schema.get("format", "")
                        
                        # Handle file uploads
                        if field_format == "binary":
                            field_type = "file"
                        
                        is_req = '✓' if field_name in required_fields else '✗'
                        field_desc = field_schema.get("description", "")
                        
                        md.append(f"| `{field_name}` | {field_type} | {is_req} | {field_desc} |\n")
                    
                    md.append("\n")
            
            # Handle application/x-www-form-urlencoded
            elif "application/x-www-form-urlencoded" in content:
                md.append("*Content-Type:* `application/x-www-form-urlencoded`\n\n")
                schema = content["application/x-www-form-urlencoded"].get("schema", {})
                properties = schema.get("properties", {})
                required_fields = schema.get("required", [])
                
                if properties:
                    md.append("**Form Data:**\n")
                    md.append("| Field | Type | Required | Description |\n")
                    md.append("|-------|------|----------|-------------|\n")
                    
                    for field_name, field_schema in properties.items():
                        field_type = field_schema.get("type", "string")
                        is_req = '✓' if field_name in required_fields else '✗'
                        field_desc = field_schema.get("description", "")
                        
                        md.append(f"| `{field_name}` | {field_type} | {is_req} | {field_desc} |\n")
                    
                    md.append("\n")

        # Responses
        responses = details.get("responses", {})
        if responses:
            md.append("**Responses:**\n")
            md.append("| Status | Description |\n")
            md.append("|--------|-------------|\n")
            for code, resp in sorted(responses.items()):
                desc = resp.get('description', '')
                md.append(f"| `{code}` | {desc} |\n")
            md.append("\n")

        md.append("---\n")

# Write output file
output_file.write_text("\n".join(md), encoding="utf-8")
print(f"✅ Documentation generated at {output_file}")
print(f"📄 Output: {output_file.absolute()}")
