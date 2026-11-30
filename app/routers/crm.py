# connecting hubspot
# check the connections status
# syncing contacts
# view the sync logs ( history )

# post /api/crm/connect
# request body: { "provider": "hubspot", "access_token": "..." }
# response: { "message": "Connected successfully", "provider" : "hubspot", "connection" : true }


#post /api/crm/status

#post /api/crm/sync
# expected { "message" : "CRM Sync completed", "total_contacts":50, "created":40, "updated":10 }


