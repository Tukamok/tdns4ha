# Technitium DNS Home Assistant Addon

This addon integrates Technitium DNS API with Home Assistant.

This integration will pull the stats shown on the tDNS dashboard, plus the zone count. The default behavior of the get stats API is to pull the last hour of data, of which we only save the most recent minute.

# Installation - Manual

Right now it's all manual.  

1. Drop into config/custom_components/tDNS4HA
1. Restart HA
1. Go to Devices and add an integration
1. Don't forget to get an API Key from your Technitium server(s)

# Notes
I did this just because I wanted to pull the stats into HA so I can add yet another tab to my Infrastructure dashboard. 

I'm not a python guy, and this is vibe coded to heck and back, so if you can improve it, do a PR and we'll go from there.