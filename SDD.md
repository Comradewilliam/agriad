AgriAdvisory
Structured Design Document (SDD)
1. Design Overview
1.1 Purpose

This document defines the UI structure, screens, user flows, and interaction behavior for the AgriAdvisory  wisch is a Smart Agriculture Advisory System.

The system supports:

SMS-based farmers (offline)
Web-based farmers, officers and admin
AI advisory
Knowledge base
Weather alerts
Messaging system
Ticket escalation to officers

2. Screen Inventory
Landing Screen
Farmer Screens
Farmer Login
Farmer Registration
Farmer Dashboard (Agri Advisory)
Farmer Profile
Farmer AI Chat (Kiswahili)
Farmer Advisory History (Kiswahili)

Officer Screens
Officer Login
Officer Dashboard
Farmer Directory & Profiles (in his area ward)
Messaging & Alerts Center
Content Manager (Knowledge Base)

Admin Screens
Admin Dashboard
Officer Management Admin
Landing Page Contents
Audit Logs & Reports
System Settings
Weather Rule Configuration

3. Farmer Interface Design
3.1 Farmer Login Screen
Purpose: Allow farmers to login using phone number OTP
Components:
Phone number input
OTP request button
OTP input field
Login button
Language note (Kiswahili)
Behavior:
OTP sent via SMS
Successful login redirects to Farmer Dashboard
OTP expires after defined period
Option to request new OTP
3.2 Farmer Registration Screen
Purpose: Capture farmer profile
Fields:
Full Name
Phone Number
Ward selection
Village selection
Crop(s) selection max 3
Farm Size
GPS Location (optional web capture)
Actions:
Register button
OTP verification
Save profile
Behavior:
Farmer registered only after OTP verification
Profile stored for future personalization
3.3 Farmer Dashboard (Agri Advisory)
Purpose: Main entry point for farmer interaction
Sections:
Welcome header
Ask BwanaShamba AI button
Weather alert card
Recent advice card
Notifications panel
Quick Actions
Ask Question
View History
Update Profile
Layout:
Card-based UI
Mobile-first responsive
Large buttons for low literacy users
3.4 Farmer Profile Screen
Purpose: Allow farmer to view/edit profile
Components:
Farmer details form
Edit button
Save button
Editable Fields
Crops
main crop if select more than 1 crop
Farm size
Ward
Village
3.5 AI Chat Screen (Kiswahili)
Purpose: Conversational advisory interface
Components:
Chat message list
Farmer message bubble
AI response bubble
Text input
Send button
Behavior:
Same-day conversation memory
AI fallback to officer ticket
Kiswahili responses only
Shows “AI is typing…” indicator
3.6 Advisory History Screen
Purpose: View past chats
Components:
List of chats cards (all Q&A from, to sms must be in one chat named SMS messages)
Date filter
Search
View details
4. Officer Interface Design
4.1 Officer Login Screen
Components:
Email input
Password input
Login button
Redirect: Officer Dashboard
4.2 Officer Dashboard
Purpose: Operational overview
Widgets:
Total farmers
total farmers in his ward
Open tickets
Messages sent
Weather alerts sent
Sections:
Quick actions
Recent tickets
Farmer activity feed
4.3 Farmer Directory & Profiles
Purpose: Manage farmers
Components:
Search bar
Filters:Crop,Ward,Village,Farm size
Farmer list table
Profile View
Farmer details
Question history
Send message button
4.4 Messaging & Alerts Center
Purpose: Send targeted messages
Components:
Message textarea
Target filters:Crop,Ward,Village,Farm size
Send button
Message history
4.5 Content Manager (Knowledge Base)
Purpose: Manage advisory content
Components:
Article list
Add new article
Edit article
Delete article
Crop tagging
Language tagging
Fields
Title
Content
Crop
Source
Language

5. Admin Interface Design
5.1 Admin Dashboard
Widgets:
Total farmers
Total officers
SMS usage
AI requests
Active alerts
Sections:
System activity
Quick admin actions
Alerts overview
5.2 Officer Management Admin
Purpose:Manage officers
Components:
Officer table
Add officer
Edit officer
Delete officer
Assign role
Fields:
Name
Email
Phone
Ward
Status
5.3 Audit Logs & Reports
Purpose: Track system activity
Logs:
SMS sent
AI answers
Officer replies
Profile edits
Login activity
Filters:Date,User type,Action type
5.4 System Settings
Purpose: Configure system
Settings:
OTP expiry
AI confidence threshold
Default language
Ticket auto-escalation
5.5 Weather Rule Configuration
Purpose: Define weather alerts
Components:
Crop selector
Weather condition selector
Threshold input
Message template
Example Rule:
"If rainfall < 20mm AND crop = maize → send irrigation alert"

6. User Flow
None User  → Landing Page

Farmer Flow
Registration → Login → Dashboard → Ask Question → AI Response → History

Officer Flow
Login → Dashboard → View Tickets → Respond → Send Alerts

Admin Flow
Login → Admin Dashboard → Manage Officers → Configure Rules

7. Responsive Design Rules

Mobile First
Tablet Supported
Desktop for officers/admin

8. Design Principles

Simple
Low literacy friendly
Kiswahili focused
Offline-first mindset
Minimal typing required

9. Design System
Primary Color: Green (Agriculture theme)
Secondary Color: Earth Brown
Buttons: Large rounded
Typography: Clear Sans-serif
Icons: Agriculture-related

10. Accessibility
Large buttons
Readable fonts
Simple Kiswahili
Low bandwidth optimized

11. Error States
No network
SMS failed
AI not confident
Officer unavailable

12. Empty States
No history yet
No alerts yet
No farmers yet
No tickets

13. Success States
Registration success
Message sent
Alert created
Profile updated