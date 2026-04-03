# Product Requirements Document (PRD)
## 1. Product Overview
**Product Name:** AgriAdvisory
**Product Type:** Smart agricultural advisory support system
**Primary Goal:** Provide farmers in one district of Kakonko with timely, relevant, and practical agricultural guidance through USSD, SMS, and web, while allowing officers to manage agricultural content and send targeted notifications.
**Version:** v1
**Core Channels:**
- USSD
- SMS
- Web
**Core Users:**
- Farmer
- Officer
- Admin
**Primary Language Model:**
- Farmers: Kiswahili and English
- Officers/Admin: Kiswahili and English
## 2. Problem Statement
Farmers often lack fast access to reliable, localized agricultural advice, especially when they are offline or using low-end phones. They also struggle to receive weather-based guidance, crop-specific recommendations, and timely notices from extension officers. Officers need a controlled way to distribute advice and monitor farmer questions, while admins need visibility and system control.
---
## 3. Product Vision
To build a Kakonko district-level agricultural support platform that helps farmers ask questions, receive practical advice, and get weather-aware alerts, even without internet access, while giving officers and admins a structured system for content management, communication, and tracking.
---
## 4. Objectives
### Business Objectives
- Improve farmer access to agricultural advice.
- Reduce delays in getting support from officers.
- Centralize agricultural knowledge and notifications.
- Create a scalable foundation for future district expansion.

### User Objectives

- Farmers can register and ask questions through USSD, two-way SMS, and web.
- Farmers receive relevant advice in Kiswahili and English as they choose.
- Farmers receive weather-related alerts tied to their location and crops.
- Officers can send announcements and manage advice content.
- Admin can monitor all activity and maintain system control.

---

## 5. Success Criteria

Version 1 is successful if:

- Farmers can register and log in successfully using phone OTP.
- Farmers can ask questions and receive useful replies via SMS and web.
- Officers can add and manage agricultural content.
- Weather alerts are delivered based on stored farmer location and crop context.
- Officers can receive and respond to unresolved AI cases.
- SMS logs, AI answer logs, approval logs, and profile edit logs are available.
- The system is usable for one district and supports the initial expected load.

---

## 6. Scope

### In Scope for v1

- Farmer registration via USSD or web
- Farmer login via phone OTP
- Farmer profile storage
- Farm information storage
- Officer and admin login via email/password
- AI-assisted question answering through SMS and web
- Simple question-answer inbox with same-day chat remembrance
- Weather alerts based on location and crop context
- Direct SMS messages from officers
- Targeted officer messages by individual, crop, farm size, village, or ward
- Officer-written content and government agriculture materials as knowledge base sources
- Ticket fallback to officer when AI cannot answer but the AI should tell the farmer that the question has been forwarded to an officer and the officer will respond as soon as possible but if you need you can call the officer directly at [PHONE_NUMBER] is your nearest officer named [OFFICER_NAME] or visit the nearest agricultural office.
- Audit logs for SMS sent, AI answers, approvals, and profile edits
- One district only
- One super admin only

### Out of Scope for v1

- Market price listing
- Multi-district expansion
- Payment features
- Social features
- Photo upload for crop diagnosis
- Full offline mobile app
- Automated content approval workflow requiring admin approval before publishing
- Pricing, ordering, or input marketplace features
- non agricultural related questions should be rejected and the farmer should be advised to only ask agricultural related questions or contact the nearest agricultural office on [PHONE_NUMBER] and [name of the officer] or visit the nearest agricultural office.
## 7. Target Users and Roles
### 7.1 Farmer
**Profile:** Smallholder farmer in the target district, using basic phone or web when available.
**Needs:**
- Registration with minimal data
- Kiswahili-first interaction
- Fast advice access without internet
- SMS notifications and reminders
- Weather-based alerts
**Permissions:**
- Register via USSD or web
- Log in via OTP
- Ask questions
- Receive responses
- View own history on web
- Receive officer messages
- Receive weather-based alerts aligned to their location and crop stage
### 7.2 Officer
**Profile:** Agricultural extension or Agriculture Officer (agronomist).
**Needs:**
- Add and manage agricultural content
- Send targeted messages
- See unresolved questions
- Answer farmer tickets
- Access system in both Kiswahili and English
- see his working area and the farmers in his working villages and wards,
- Plan a season visit calendar and record his visits and the progress of the farmers in his working area
**Permissions:**
- Login via email/password
- Create/edit advisory content
- Send SMS notifications
- View farmer profiles and question history
- Respond to tickets
### 7.3 Admin
**Profile:** Super admin with full control.
**Needs:**
- Manage officers and system settings
- Audit platform activity
- Monitor logs and usage
- Maintain system integrity
- see all officers and farmers in the district
- see all officers visit calendar and records
- Manage landing page content
**Permissions:**
- Full access to all data and settings
- User management
- Log review
- Content oversight
- System monitoring
## 8. Assumptions
- The first release covers only one district.
- Farmers use Kiswahili and English.
- Officer content and government agricultural materials are the primary knowledge sources.
- Weather data will be processed by the system into actionable alerts.
- GPS location from web users can be stored and reused until manually changed or updated by the farmer or officer when he visits the farmer field.
- Farmer OTP is used only during registration and later whenever they need to recover access or log in again. expiry time is 10 minutes.
- The system will support approximately 150 farmers, 15 officers, and 15,000 SMS per day.
- The farmer experience must work even when no internet is available.
## 9. Key Product Principles
- **Low-friction access:** Farmers should reach help in 3–4 steps where possible.
- **Kiswahili first:** Farmer interactions must be simple and clear.
- **Offline-friendly access:** Core interactions must work without internet.
- **Localized advice:** Recommendations should reflect crop, farm, and location context.
- **Human fallback:** The AI should defer to officers when unsure.
- **Traceability:** Important actions must be logged.
## 10. Functional Requirements
## 10.1 Registration and Authentication
### Farmer Registration
Farmers can register through USSD or web.
**Required fields:**
- Full name
- Phone number
- Ward selected from the list of wards in the district
- Village selected from the list of villages in the ward
- Crop(s) selected from the list of crops in the district
- Farm size selected from the list of farm sizes in the district
- Location
- Optional notes if needed for context
### Farmer Login
- Farmers use phone OTP.
- OTP is sent during first registration and again when the farmer requests recovery or logs in again.
- The system remembers the farmer for future access where applicable.
- OTP must also be available on demand if the farmer forgets access.
### Officer/Admin Login
- Officers and admin use email/password.
- Officers can use both Kiswahili and English on the web.
- Admin has full system access.
## 10.2 Farmer Advisory Interaction
### SMS Question and Answer
Farmers can send free-text SMS questions to the system or BwanaShamba AI.
The system should:
- Detect the intent of the question.
- Search the knowledge base.
- Generate a relevant response.
- Send a concise answer by SMS.
- Save the question and answer history.
### Web Chat
Farmers using the web can chat with BwanaShamba AI.
The system should:
- Maintain the conversation memory for the current day.
- Use previous messages from that day to respond naturally.
- Store the conversation history.
### USSD Guidance
USSD should provide a short menu flow for:
- Registration
- Asking for advice
- Getting weather alerts or important notices
- Contact/help options
USSD must be simple and usable in 3–4 steps where possible.
## 10.3 Knowledge Base and AI Response System
The AI must answer from a controlled knowledge base.
### Knowledge Sources
- Officer-written content:
Title
Content
Crop
Language
Source if needed
AI uses knowledge base to answer questions.
- Government agriculture materials
### AI Behavior
- Return direct answers when confident.
- Use farmer context such as crop, ward, season, and farm size.
- Tailor advice to the local environment.
- Respond in Kiswahili for farmers.
- Fall back to officer support when unsure.
### AI Rules
- AI should not invent unsupported agricultural guidance.
- AI should prefer localized advice.
- AI should support context-based recommendations.
## 10.4 Weather Alert System
The system must generate weather alerts using stored farmer location and crop context.
### Alert Types
- Rain
- Drought
- Wind
- Heat
- Humidity
- Frost
- Storms
### Weather Alert Requirements
- Alerts should be connected to farmer ward and stored location.
- GPS from web login may be saved and reused until changed.
- Alerts must be relevant to the farmer’s crop situation.
- Messages should be sent by SMS.
## 10.5 Officer Messaging
Officers can send direct messages to farmers.
### Targeting Options
Messages may be sent:
- To an individual farmer
- By crop
- By farm size
- By village
- By ward
### Message Types
- General announcements
- Crop-specific advice
- Emergency alerts
- Training invitations
- Seasonal guidance
Messages should be delivered by SMS.
## 10.6 Ticketing and Escalation
When the AI cannot answer a question reliably, it should:
- Create a ticket for an officer (broadcast to all officers in the district and when an officer picks it up, it should be assigned to that officer)
- Inform the farmer to wait for officer feedback
- Show the contact details of a nearby officer if available
The system should store:
- Ticket question
- Farmer details
- Date/time
- Assigned officer if applicable
- Resolution status
## 10.7 History and Memory
### Farmer History
Farmers should be able to see their own question history on web.
### Officer History
Officers should be able to see his or her farmer question history for support purposes.
### Same-Day Memory
Web chat should remember the day’s conversation context.
## 10.8 Audit and Logging
The system must log the following actions:
- SMS sent
- AI answers
- Approvals
- Profile edits
- Login attempts where necessary
- Ticket creation and resolution
Logs should support traceability and accountability.
## 11. User Flows
## 11.1 Farmer Registration Flow
1. Farmer opens USSD or web.
2. Enters registration details.
3. Receives and submits OTP.
4. Profile is created.
5. Farmer can now ask questions or receive alerts.
## 11.2 Farmer Question Flow
1. Farmer sends SMS or uses web chat.
2. System checks profile and context.
3. AI searches knowledge base.
4. System sends answer.
5. If unsure, a ticket is created for officer follow-up.
## 11.3 Officer Messaging Flow
1. Officer logs in.
2. Chooses audience by one or more filters.
3. Writes message.
4. System sends SMS.
5. Log is stored.
## 11.4 Weather Alert Flow
1. System receives weather data.
2. Matches it with farmer location and crop.
3. Determines whether alert is relevant.
4. Sends SMS if needed.
5. Logs the alert.
## 12. Data Requirements
### Farmer Data
- ID
- Name
- Phone number
- Ward
- Village
- Crop(s)
- Farm size
- Interaction Data
- Question
- AI response
- Timestamp
- Ticket status
- Location
- GPS coordinates if web-based and available
- Alerts received
- Question history
### Officer Data
- ID
- Name
- Email
- Phone number
- Working Ward
- Working Villages
### Admin Data
- ID
- Name
- Email
## 12. Technology Stack (Planned)
- Backend: Django
- API: Django REST Framework
- SMS: Africa's Talking API
- Database: PostgreSQL
- Queue: Redis + Celery
- AI Engine: Knowledge base (RAG) + NLP + LLM (OpenAI)
- Frontend: HTML + Bootstrap (Farmer/Officer/Admin)
## 13. Future Enhancements (Not in MVP)
Voice advisory
Market price listing
Mobile app
Multi-district expansion
## 14. Risks
Low AI accuracy → mitigated with officer fallback
SMS cost high → message batching
Farmer literacy → short Kiswahili responses
## 15. Acceptance Criteria
System is complete when:
Farmer can register via USSD
Farmer can ask question via SMS
AI responds correctly
Officer can send alerts
Admin configures system
Weather alerts working