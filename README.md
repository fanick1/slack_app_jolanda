
# prerequisites
Create slack app
https://docs.slack.dev/app-management/quickstart-app-settings/

Copy App credentials from Basic Information
 - store them in `slack.env`
 - SLACK_APP_ID
 - SLACK_CLIENT_ID
 - SLACK_CLIENT_SECRET
 - SLACK_SIGNING_SECRET
 - SLACK_APP_TOKEN  (xapp-...)
 - SLACK_BOT_TOKEN (xoxb-...)


Configure socket mode under Socket Mode
 - Enable Socket Mode

Set up scopes in Oauth & Permissions in Slack workspace
 - app_mentions:read
 - chat:write
 - users:read

Allow messages to the app under App Home
- check 'Allow users to send Slash commands and messages from the messages tab'

Configure event subscriptions under Event Subscription
 - app_mention
 - message.im
 - user_status_changed (this seems not to work with the Socket mode)
 

# instructions
`direnv allow .`

`make setup`

`make backend`

`make client`