---
trigger: always_on
---
# Approval Gates & Security Policy

1. **Connection Consent:** Ask the user BEFORE connecting Gmail (OAuth consent), Chrome/browser automation, LinkedIn, or any login-gated job portal, and wait for explicit confirmation.
2. **OAuth-Only Email:** Email MUST be sent exclusively through the official Gmail MCP/OAuth connector (official Gmail API). Never use SMTP passwords or scripted SMTP workarounds.
3. **Individual Email Approval:** Before sending ANY email, display the exact recipient (`To`), `Subject`, `Body`, and `Attachments` to the user and wait for individual approval. Never batch-approve emails.
4. **Individual Portal Submission Approval:** For portal applications, use browser automation to fill the form field by field, then PAUSE and show the user the completed form (screenshot/summary of all filled fields) before clicking Submit. Never submit a form the user has not reviewed, and never batch-approve submissions.
