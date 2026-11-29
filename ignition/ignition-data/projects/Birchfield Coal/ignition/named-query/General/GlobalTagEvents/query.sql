SELECT EVENT_TIMESTAMP as 'Time', 
ACTION as 'Action', 
ACTION_TARGET as 'Tag', 
ACTION_VALUE as 'New Value', 
ACTOR as 'User' 
FROM AUDIT_EVENTS
WHERE EVENT_TIMESTAMP > :startDate
AND EVENT_TIMESTAMP < :endDate
AND ACTION_TARGET LIKE CONCAT('%',:tagFilter,'%')
AND ACTOR LIKE CONCAT('%',:userFilter,'%')
AND ORIGINATING_CONTEXT = 2 -- 1 = designer, 2 = session, 4 = client client
AND ACTION = 'tag write'
ORDER BY EVENT_TIMESTAMP DESC 


