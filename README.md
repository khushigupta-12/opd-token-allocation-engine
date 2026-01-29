\# OPD Token Allocation Engine



This project implements a backend API service for managing OPD token allocation in a hospital.



Doctors operate in fixed time slots with limited capacity. Patients are assigned tokens based on priority and real-world hospital scenarios.



\## Features

\- Fixed time slots with hard capacity limits

\- Priority-based token allocation

\- Emergency patient handling

\- Patient no-show and cancellation handling

\- Doctor delay handling with elastic capacity

\- Staff override for exceptional cases

\- Transparent and explainable decisions



\## Priority Order

1\. Emergency

2\. Paid

3\. Follow-up

4\. Online

5\. Walk-in



\## API Endpoints

\- GET /              : Health check

\- POST /book-token   : Book OPD token

\- POST /check-in     : Patient check-in

\- POST /no-show      : Handle no-shows/cancellations

\- POST /doctor-delay : Handle doctor delays

\- POST /staff-override : Manual staff override

\- GET /slots         : View slot status



\## How to Run

1\. Install dependencies:

&nbsp;  pip install fastapi uvicorn



2\. Start the server:

&nbsp;  uvicorn main:app --reload



3\. Open browser:

&nbsp;  http://127.0.0.1:8000/docs



\## Real-World Problems Solved

\- Emergency insertions without exceeding capacity

\- Automatic slot recovery for no-shows

\- Dynamic capacity adjustment for doctor delays

\- Fairness to avoid repeated patient displacement

\- Manual intervention support for hospital staff



This project focuses on practical problem-solving and realistic hospital workflow handling.



