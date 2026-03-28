---
name: generate-diagram
description: >
  Generates a draw.io XML diagram from the unified AWS architecture model.
  Trigger when asked to "generate diagram", "create architecture diagram",
  or "produce draw.io output".
---

## :art: Diagram Generation

### Procedure
1. Read `output/unified-architecture.json`
2. Reference stencil styles from aws-stencils.md
3. Layout: Cloud > Region > VPC > Subnet > Resources
4. Cell IDs: resource address, dots to dashes
5. Write: `output/aws-architecture.drawio.xml`
6. Validate XML: `python3 -c "import xml.etree.ElementTree as ET; ET.parse('output/aws-architecture.drawio.xml')"`
