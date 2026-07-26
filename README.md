\# Complaint Management Telegram Bot



A Telegram-based complaint management system developed using \*\*Python, python-telegram-bot, and SQLite\*\*. The bot allows users to submit and track civic complaints while providing administrators with tools to review, resolve, analyze, and export complaint data.



The project demonstrates practical implementation of \*\*Telegram Bot APIs, asynchronous Python, SQLite database operations, role-based access control, and interactive bot interfaces\*\*.



\---



\## Features



\### User Features



\- Submit civic complaints through Telegram

\- Select complaint categories using interactive buttons

\- Automatically generate a unique complaint ID

\- View submitted complaints

\- Check complaint status using complaint ID

\- View personal complaint history

\- Filter complaints by category

\- Filter complaints by status

\- Search complaints using keywords

\- View local Panchayat information

\- Receive a Telegram notification when a complaint is resolved



\### Admin Features



The bot includes an admin panel protected using an admin PIN.



Administrators can:



\- Authenticate using an admin PIN

\- Access the Admin Panel

\- View pending complaints

\- Resolve complaints

\- View complaint statistics

\- Export complaint records

\- Automatically notify users when their complaints are resolved



\---



\## Tech Stack



| Technology | Purpose |

|---|---|

| Python | Core application development |

| python-telegram-bot | Telegram Bot API integration |

| SQLite | Complaint and administrator data storage |

| SQL | Database queries and updates |

| Telegram Bot API | User interaction and notifications |

| Git | Version control |

| GitHub | Source-code hosting |



\---



\## System Workflow



```text

User

&#x20;│

&#x20;▼

Telegram

&#x20;│

&#x20;▼

Telegram Bot

&#x20;│

&#x20;├── Submit Complaint

&#x20;│      │

&#x20;│      ├── Select Category

&#x20;│      │

&#x20;│      ├── Enter Description

&#x20;│      │

&#x20;│      └── Store Complaint

&#x20;│

&#x20;├── View Complaints

&#x20;│      │

&#x20;│      ├── All

&#x20;│      ├── Pending

&#x20;│      ├── Resolved

&#x20;│      └── Category Filter

&#x20;│

&#x20;├── Search Complaints

&#x20;│

&#x20;├── Check Complaint Status

&#x20;│

&#x20;└── Local Information



&#x20;             │

&#x20;             ▼



&#x20;       SQLite Database

&#x20;       complaints.db

&#x20;             │

&#x20;             ▼



&#x20;        Admin Panel

&#x20;             │

&#x20;       ┌─────┼─────────┐

&#x20;       ▼     ▼         ▼

&#x20;    Pending Stats    Export

&#x20;       │

&#x20;       ▼

&#x20;    Resolve

&#x20;       │

&#x20;       ▼

Update Database

&#x20;       │

&#x20;       ▼

Notify User

```



\---



\## Complaint Categories



The system currently supports the following complaint categories:



\- Garbage

\- Streetlight

\- Water

\- Road

\- Other



Additional categories can easily be added through the `CATEGORIES` configuration in the application.



\---



\## Database Design



The application uses an SQLite database named:



```text

complaints.db

```



The database is automatically created when the bot starts for the first time.



\### Complaints Table



The `complaints` table stores complaint information.



| Column | Description |

|---|---|

| id | Unique complaint ID |

| fullname | Telegram user's full name |

| username | Telegram username |

| userid | Telegram user ID |

| area | Complaint area |

| complaint | Complaint description |

| category | Complaint category |

| timestamp | Date and time of submission |

| status | Pending or Resolved |



Example:



```text

ID: 12

Area: Lakshmipuram

Category: Streetlight

Complaint: Streetlight near the main road is not working.

Status: Pending

```



\### Admins Table



The `admins` table stores Telegram user IDs that have successfully authenticated as administrators.



| Column | Description |

|---|---|

| userid | Telegram user ID of authorized admin |



\---



\## Bot Commands



| Command | Description |

|---|---|

| `/start` | Open the main bot menu |

| `/view` | View recent complaints |

| `/status <id>` | Check a complaint's status |

| `/mycomplaints` | View complaints submitted by the current user |

| `/pending` | View pending complaints |

| `/resolved` | View resolved complaints |

| `/category <name>` | Filter complaints by category |

| `/search <keyword>` | Search complaints |

| `/pending\_admin` | View pending complaints as an administrator |

| `/stats` | View complaint statistics |

| `/export` | Export complaint data |

| `/cancel` | Cancel the current operation |



\---



\## Interactive Interface



Instead of relying only on Telegram commands, the application uses inline keyboards to provide a simple interface.



The main menu contains:



```text

📝 Submit Complaint

📂 View Complaints

📍 Local Info

🛠 Admin Panel

```



Complaint filtering also supports interactive options such as:



```text

All

Pending

Resolved



Garbage

Streetlight

Water

Road

```



\---



\## Complaint Submission Flow



When a user submits a complaint:



```text

/start

&#x20;  │

&#x20;  ▼

Submit Complaint

&#x20;  │

&#x20;  ▼

Select Category

&#x20;  │

&#x20;  ▼

Enter Complaint Description

&#x20;  │

&#x20;  ▼

Store Complaint in SQLite

&#x20;  │

&#x20;  ▼

Generate Complaint ID

&#x20;  │

&#x20;  ▼

Confirmation Sent to User

```



Every new complaint is initially stored with:



```text

Status = Pending

```



\---



\## Complaint Resolution Flow



Administrators can resolve complaints directly through Telegram.



```text

Admin Panel

&#x20;    │

&#x20;    ▼

Pending Complaints

&#x20;    │

&#x20;    ▼

Select Complaint

&#x20;    │

&#x20;    ▼

Resolve

&#x20;    │

&#x20;    ▼

Database Updated

Pending → Resolved

&#x20;    │

&#x20;    ▼

Telegram Notification Sent

to Complaint Owner

```



This allows the complaint lifecycle to be handled entirely through Telegram.



\---



\## Admin Authentication



The admin panel uses PIN-based authentication.



When an unauthorized user opens the Admin Panel, the bot requests the administrator PIN.



After successful authentication, the Telegram user ID is stored in the `admins` table.



This allows subsequent admin operations to verify authorization using the Telegram user ID.



> The real admin PIN is intentionally excluded from this repository.



\---



\## Complaint Search



Complaints can be searched using:



```text

/search <keyword>

```



Example:



```text

/search water

```



The system searches both complaint descriptions and complaint categories.



SQL pattern matching is used internally:



```sql

WHERE complaint LIKE ? OR category LIKE ?

```



\---



\## Complaint Statistics



Administrators can view basic complaint analytics including:



```text

Total Complaints

Pending Complaints

Resolved Complaints

Complaints by Category

```



Example:



```text

Stats



Total: 25

Pending: 10

Resolved: 15



Garbage: 5

Streetlight: 7

Water: 6

Road: 4

Other: 3

```



\---



\## Data Export



Authorized administrators can export complaint records.



The bot retrieves records from SQLite and generates a CSV export containing:



```text

ID

FullName

Username

UserID

Area

Complaint

Category

Timestamp

Status

```



The generated file is sent directly to the administrator through Telegram.



\---



\## Project Structure



```text

Telegram-Bot/

│

├── bot.py

│

├── config.example.py

├── panchayat\_info.csv

├── requirements.txt

├── .gitignore

└── README.md

```



Runtime and sensitive files are intentionally excluded from GitHub.



Examples include:



```text

config.py

complaints.db

complaints.csv

admins.csv

\_\_pycache\_\_/

photos/

```



\---



\## Installation



\### 1. Clone the repository



```bash

git clone https://github.com/JoRolando/Telegram-Bot.git

```



Move into the project directory:



```bash

cd Telegram-Bot

```



\### 2. Install dependencies



```bash

pip install -r requirements.txt

```



The project currently uses:



```text

python-telegram-bot==20.4

```



\### 3. Create a Telegram Bot



Create a Telegram bot using \*\*BotFather\*\* and obtain the bot token.



Do not publish the token publicly.



\### 4. Configure the Application



Copy:



```text

config.example.py

```



and create:



```text

config.py

```



Configure your credentials:



```python

BOT\_TOKEN = "YOUR\_TELEGRAM\_BOT\_TOKEN"

ADMIN\_PIN = "YOUR\_ADMIN\_PIN"

```



`config.py` is excluded through `.gitignore` so credentials are not committed to GitHub.



\### 5. Run the Bot



```bash

python bot.py

```



After startup, open the bot in Telegram and send:



```text

/start

```



\---



\## Security Considerations



Several measures are used to avoid exposing sensitive information:



\- Telegram bot token is not committed to GitHub

\- Administrator PIN is stored outside the main source code

\- `config.py` is excluded using `.gitignore`

\- SQLite database files containing user information are not committed

\- Administrator operations verify the Telegram user ID



For a production deployment, additional improvements could include environment variables, hashed admin credentials, database access controls, rate limiting, and more advanced authentication.



\---



\## Future Improvements



Possible extensions include:



\- Complaint photo uploads

\- GPS/location-based complaint reporting

\- Multiple villages and wards

\- Complaint priority levels

\- Administrator comments

\- Complaint reassignment

\- Cloud database integration

\- Web-based administrator dashboard

\- PostgreSQL/MySQL backend

\- Automated complaint escalation

\- Complaint analytics dashboard

\- Multilingual support

\- OTP-based authentication

\- Deployment to a cloud server

\- REST API integration



\---



\## Learning Outcomes



Through this project, I gained practical experience with:



\- Building Telegram bots using Python

\- Asynchronous programming with `async`/`await`

\- Telegram Bot API integration

\- SQLite database design

\- SQL CRUD operations

\- Parameterized SQL queries

\- Conversation handlers

\- Callback query handlers

\- Inline Telegram keyboards

\- User and administrator authorization

\- File generation and export

\- Git and GitHub version control

\- Protecting credentials using `.gitignore`



\---



\## Author



\*\*Paluri Joseph Roland\*\*



B.Tech — Computer Science Engineering  

Vishnu Institute of Technology



GitHub: JoRolando



\---



\## Project Status



The project is functional and currently supports complaint submission, tracking, filtering, searching, administrative resolution, statistics, and data export.



It was developed as a practical implementation of a digital civic complaint-management system using Telegram as the user interface.

