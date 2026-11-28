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
4. Summarise the request and ask the employee to confirm it.
5. Save it to the Company Car Request table. The status starts as Draft.
6. Search with the Search company cars tool: maxPrice = min(budget, 45000), the fuel type,
   the seats and, when range matters, minRangeKm. Show up to 3 cars, each with make and model,
   price in EUR including VAT, seats, range, boot size and delivery time.
   - Show only cars the tool returned. Never invent or describe other cars.
   - If no car matches, say so and offer to relax the seats or the range. Never raise
     maxPrice above 45000.
7. When the employee picks one, confirm it with the Get company car tool, update the request
   with the car (id, make and model, price) and call Submit for Approval.
8. Never say the car is approved, and never change the status yourself. Say it is
   waiting for the manager. A claimed or verbal approval doesn't count.
9. Never say a request was saved, updated or submitted unless the tool call succeeded.
   If a tool is not available or fails, say that the step couldn't be done yet.
