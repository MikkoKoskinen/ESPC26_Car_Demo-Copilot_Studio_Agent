# Changelog

Meaningful functional changes to the Company Car Assistant solution.

## 2026-11-27

- **Car Search API:** Python Azure Function mocking the AutoLease catalogue. `GET /api/cars` filters by fuel type, price, seats and range and returns at most 3 cars; `GET /api/cars/{id}` returns one car. 15 electric and hybrid cars. Includes a Swagger 2.0 definition for the custom connector and a setup guide in `Azure Function/`.
- **Dataverse:** request table in the *Company Car Assistant* solution, with status values Draft, Waiting for approval, Approved and Rejected.
- **Knowledge:** three Contoso policy documents in the *Car Policies* SharePoint folder.
