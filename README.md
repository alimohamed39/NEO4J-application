# University Management CLI (Neo4j)

A simple Python command-line app to manage a university database in Neo4j. It lets you search for lectures, manage students, check connections between people, and keep an audit log of anything you delete.

## What you can do with it

- **Search Lectures**: Look up lectures by typing in a topic, ID, or anything else.
- **Manage Lecture Participants**: Pull up a lecture and see who's taking it. You can add new students to the lecture or edit their details (like updating their name or matriculation number).
- **Grade Exams**: Search for a student and give them a grade. The app makes sure you can only grade them if they're actually registered for the exam.
- **Find Connections**: Check if two people are classmates (they take the same lecture) or colleagues (they teach the same lecture).
- **Shortest Paths**: Pick any two nodes in the database (by name, topic, or ID) and the app will find the shortest paths between them, showing you exactly how they're connected.
- **Delete Nodes safely**: You can delete any node (Student, Professor, Lecture, whatever). When you do, it completely wipes the node and its relationships, but leaves behind a `Notification` node that tells you what got deleted, when, and why.
- **View Notifications**: Check the audit log of everything that's been deleted.

## Setup

1. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *(Optional: install `python-dotenv` if you want to use a `.env` file instead of exporting variables manually).*

2. Set up your database credentials. You can copy `.env.example` to `.env` and fill it in, or just export them:
   ```bash
   export NEO4J_URI=bolt://localhost:7687
   export NEO4J_USERNAME=neo4j
   export NEO4J_PASSWORD=your_password
   ```
   *(If you don't set a password, the app will just ask you for it when you run it).*

3. Run the app:
   ```bash
   python main.py
   ```

## Database Schema

The app expects a specific graph structure to work properly. Here's how the data is organized:

**Nodes:**
- `Student` (properties: `name`, `matriculationNumber`)
- `Professor` (properties: `name`)
- `Lecture` (properties: `id`, `topic`, `room`, `date`, `ects`)
- `Exam` (properties: `subject`, `date`, `room`, `note`) - *Note: Exams don't have explicit IDs, the app uses Neo4j's built-in `elementId()` to reference them.*
- `Notification` (properties: `action`, `nodeLabel`, `deletedId`, `deletedName`, `reason`, `timestamp`) -> *These are created automatically when you delete something.*

**Relationships:**
- `(Student)-[:HEARS]->(Lecture)`
- `(Professor)-[:TEACHES]->(Lecture)`
- `(Student)-[:REGISTERS]->(Exam)`
- `(Student)-[:HAS_GRADE {grade: 1.0}]->(Exam)`

## Security stuff

All the database queries under the hood use parameterized Cypher. So whatever you type into the prompts goes straight into the parameters, meaning you don't have to worry about Cypher injection breaking the queries if someone types in a weird name.

## Important Parts of the Application

The app is broken down into a few distinct layers to keep the code organized and easy to maintain:

- **`main.py`**: This is the entry point. It sets up the database connection, loads your credentials, and runs the main interactive loop where you pick what you want to do.
- **`app/db.py` (The Database Layer)**: This handles all communication with Neo4j. It wraps the official Neo4j driver and executes all the raw Cypher queries. Everything here is strictly parameterized for security.
- **`app/features.py` (The Logic Layer)**: Here is where the actual business logic lives. When you select an option from the menu, the corresponding function here takes over to ask you for input, call the right database methods, and handle success or error flows.
- **`app/ui.py` (The Presentation Layer)**: All the raw terminal printing and table formatting is stuffed in here. This keeps the core logic clean from a bunch of `print()` and spacing logic.
