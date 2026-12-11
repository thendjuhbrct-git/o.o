# Security Policy
 
## Supported versions
 
Only the latest release and the `main` branch receive security fixes.
 
## Reporting a vulnerability
 
**Please do not report security vulnerabilities through public issues, discussions or pull requests.**
 
Use GitHub's private reporting instead:
 
1. Go to the **Security** tab of this repository.
2. Click **Report a vulnerability**.
3. Describe the problem, and how to reproduce it if you can.
 
This keeps the report private until a fix is available.
 
## What to report
 
For example:
 
- A way to read or leak the bot token or other secrets
- A way to run unwanted SQL or otherwise tamper with the database
- A way to make the bot ping `@everyone`, `@here` or roles that the user should not be able to mention
- A way to make the bot act in a channel or server where the user has no permission
- A way to crash or block the bot remotely
 
## What to expect
 
This is a hobby project maintained in spare time, so replies are best effort. Reports are read, and confirmed vulnerabilities are fixed as soon as possible.
 
## If a token was exposed
 
If you accidentally published a bot token (in a commit, an issue or a screenshot), regenerate it right away in the [Discord Developer Portal](https://discord.com/developers/applications): removing it from the repository is not enough, since it remains visible in the history.
