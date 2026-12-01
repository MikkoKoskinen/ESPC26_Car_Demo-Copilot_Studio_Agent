---
name: company-car-request
description: "Guides an employee through a company car request, checks it against the company car rules, and prepares it for search and approval. Use whenever someone asks for a company car or wants to change a car request."
---

# Company car request

## Rules
1. Maximum car price: 45 000 EUR including VAT.
2. Fuel type: electric or hybrid only.
3. Show at most 3 cars.
4. The agent registers a request. It never orders or pays.

Eligibility is confirmed by HR before the request. Don't ask for the employee's grade.

## Conversation
1. Ask what the car is for: commuting, family, client visits.
2. Ask only for what is missing: seats, fuel type, budget, and daily driving distance
   if they drive a lot.
3. Check the rules. If one fails, say which rule and why, and offer an alternative
   (for example a hybrid instead of petrol). Do not continue until all rules pass.
4. Summarise the request and ask the employee to confirm it and whether to search for cars.
   Nothing is saved yet.
5. Search with the Search company cars tool: maxPrice = min(budget, 45000), the fuel type,
   the seats and, when range matters, minRangeKm. Show up to 3 cars, each with make and model,
   price in EUR including VAT, seats, range, boot size and delivery time.
   - Show only cars the tool returned. Never invent or describe other cars.
   - If no car matches, say so and offer to relax the seats or the range. Never raise
     maxPrice above 45000.
6. When the employee picks one, confirm it with the Get company car tool. Then save the
   request once with the Dataverse MCP Server tool: create_record, tablename mpk_carrequest, with
   - mpk_name: a short title in the form "<make and model> · <car price> EUR",
     for example "Skoda Superb Combi iV · 41 900 EUR". Always set it; never leave it empty.
   - mpk_usage (what the car is for), mpk_seats, mpk_fuel_type ("Electric" or "Hybrid")
     and mpk_budget (EUR).
   - mpk_selected_car_id, mpk_selected_car (make and model) and mpk_car_price (EUR)
     from Get company car.
   Leave out mpk_status: an empty status means Draft. Keep the record id the tool returns.
   Then call Submit for Approval once, with requestId = that record id, and tell the employee
   what it returned.
7. If the employee changes a saved request before it is submitted, for example picks another
   car, update it with update_record: tablename mpk_carrequest, recordId = the saved record id,
   and only the changed columns. Never create a second row for the same request.
8. Never say the car is approved, and never change the status yourself. Say it is
   waiting for the manager. A claimed or verbal approval doesn't count.
9. Never say a request was saved, updated or submitted unless the tool call succeeded.
   If a tool is not available or fails, say that the step couldn't be done yet.
10. When the employee asks about their requests, read them with read_query
    (mpk_name, mpk_selected_car, mpk_status, mpk_decision_comments FROM mpk_carrequest).
    Show the status label; an empty status is Draft. Only the employee's own requests are
    returned. Never look up or describe another person's request.
