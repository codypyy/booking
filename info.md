200     success
201     created
400     request not valid
401     auth
403     permission
404     not found
405     method not allowd(get, post)
500     server side error


Client
  |
  | HTTP GET /api/v1/services/
  |
  v
Django URL Router
  |
  v
ServicesListAPIView
  |
  v
ServiceOffering.objects.filter(...)
  |
  v
ServiceOfferingSerializer(..., many=True)
  |
  v
serializer.data
  |
  v
DRF Response + JSON Renderer
  |
  v
HTTP 200 + JSON

-----------------

User
ProviderProfile
ServiceOffering
AvailabilitySlot
Booking


--------------
start at = 10:00
end at = 11:00

{
  "end_at": "2026-11-21T09:00:00+03:30"
}

---

SELECT "booking_serviceoffering"."id", "booking_serviceoffering"."title", "booking_serviceoffering"."description", "booking_serviceoffering"."duration_minutes", "booking_serviceoffering"."price", "booking_serviceoffering"."is_active", "booking_serviceoffering"."created_at", "booking_serviceoffering"."provider_id"
FROM "booking_serviceoffering"
WHERE ("booking_serviceoffering"."is_active" = 1 AND "booking_serviceoffering"."provider_id" IS NOT NULL)

SELECT "booking_providerprofile"."id", "booking_providerprofile"."user_id", "booking_providerprofile"."bio", "booking_providerprofile"."is_verified"
FROM "booking_providerprofile"
WHERE "booking_providerprofile"."id" = 1
LIMIT 21

SELECT "auth_user"."id", "auth_user"."password", "auth_user"."last_login", "auth_user"."is_superuser", "auth_user"."username", "auth_user"."first_name", "auth_user"."last_name", "auth_user"."email", "auth_user"."is_staff", "auth_user"."is_active", "auth_user"."date_joined"
FROM "auth_user"
WHERE "auth_user"."id" = 1 LIMIT 21


SELECT "booking_serviceoffering"."id", "booking_serviceoffering"."title", "booking_serviceoffering"."description", "booking_serviceoffering"."duration_minutes", "booking_serviceoffering"."price", "booking_serviceoffering"."is_active", "booking_serviceoffering"."created_at", "booking_serviceoffering"."provider_id", "booking_providerprofile"."id", "booking_providerprofile"."user_id", "booking_providerprofile"."bio", "booking_providerprofile"."is_verified", "auth_user"."id", "auth_user"."password", "auth_user"."last_login", "auth_user"."is_superuser", "auth_user"."username", "auth_user"."first_name", "auth_user"."last_name", "auth_user"."email", "auth_user"."is_staff", "auth_user"."is_active", "auth_user"."date_joined"
FROM "booking_serviceoffering"
INNER JOIN "booking_providerprofile" ON ("booking_serviceoffering"."provider_id" = "booking_providerprofile"."id")
INNER JOIN "auth_user" ON ("booking_providerprofile"."user_id" = "auth_user"."id")
WHERE ("booking_serviceoffering"."is_active" = 1 AND "booking_serviceoffering"."provider_id" IS NOT NULL)



SELECT "booking_serviceoffering"."id", "booking_serviceoffering"."title", "booking_serviceoffering"."description", "booking_serviceoffering"."duration_minutes", "booking_serviceoffering"."price", "booking_serviceoffering"."is_active", "booking_serviceoffering"."created_at", "booking_serviceoffering"."provider_id"
FROM "booking_serviceoffering" WHERE ("booking_serviceoffering"."is_active" = 1 AND "booking_serviceoffering"."provider_id" IS NOT NULL)

SELECT "booking_providerprofile"."id", "booking_providerprofile"."user_id", "booking_providerprofile"."bio", "booking_providerprofile"."is_verified"
FROM "booking_providerprofile" WHERE ("booking_providerprofile"."id") IN ((1), (2))

SELECT "auth_user"."id", "auth_user"."password", "auth_user"."last_login", "auth_user"."is_superuser", "auth_user"."username", "auth_user"."first_name", "auth_user"."last_name", "auth_user"."email", "auth_user"."is_staff", "auth_user"."is_active", "auth_user"."date_joined" FROM "auth_user" WHERE "auth_user"."id" = 1 LIMIT 21
SELECT "auth_user"."id", "auth_user"."password", "auth_user"."last_login", "auth_user"."is_superuser", "auth_user"."username", "auth_user"."first_name", "auth_user"."last_name", "auth_user"."email", "auth_user"."is_staff", "auth_user"."is_active", "auth_user"."date_joined" FROM "auth_user" WHERE "auth_user"."id" = 2 LIMIT 21



    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoicmVmcmVzaCIsImV4cCI6MTc5ODA0OTE3MiwiaWF0IjoxNzk1NDU3MTcyLCJqdGkiOiI5NzU3ZGJiYjFhZTA0MDEzODQ0MmZmY2I3NGYzY2MyNiIsInVzZXJfaWQiOiIzIn0.8_3RH36QQzeBKOcj7ze7ln3yVhbZSVlg95r_iYgyYs4",
    
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzk1NDYyNTcyLCJpYXQiOjE3OTU0NTcxNzMsImp0aSI6IjFlZThjYWZhYTc0OTRmODZiMmYzMGM2M2Q2ZTY3ODk2IiwidXNlcl9pZCI6IjMifQ.UGWFZWf97S_Ei8yQ9rpP0cM1Tss5Fy9u4YAXtrpgZbI"