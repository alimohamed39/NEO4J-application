from neo4j import GraphDatabase
from neo4j.exceptions import ServiceUnavailable, AuthError

class Database:

    def __init__(self, uri: str, username: str, password: str):
        self._driver = GraphDatabase.driver(uri, auth=(username, password))

    def verify_connection(self) -> bool:
        try:
            self._driver.verify_connectivity()
            return True
        except (ServiceUnavailable, AuthError):
            return False

    def close(self):
        self._driver.close()

    def _run(self, cypher: str, parameters: dict | None = None):
        parameters = parameters or {}
        with self._driver.session() as session:
            result = session.run(cypher, parameters)
            return result.data()

    def _run_write(self, cypher: str, parameters: dict | None = None):
        parameters = parameters or {}
        with self._driver.session() as session:
            result = session.run(cypher, parameters)
            return result.consume()

    def search_lectures(self, search_string: str) -> list[dict]:
        cypher = """
        MATCH (l:Lecture)
        WITH l, toLower($search) AS term
        OPTIONAL MATCH (l)<-[:TEACHES]-(p:Professor)
        WITH l, term, collect(coalesce(p.name, '')) AS professors
        WHERE  toLower(coalesce(l.id,    '')) CONTAINS term
            OR toLower(coalesce(l.topic, '')) CONTAINS term
            OR any(pn IN professors WHERE toLower(pn) CONTAINS term)
        RETURN
            l.id    AS lectureId,
            l.topic AS topic,
            l.ects  AS ects,
            professors
        ORDER BY l.topic
        """
        return self._run(cypher, {"search": search_string})

    def find_student(self, search: str) -> list[dict]:
        cypher = """
        MATCH (s:Student)
        WITH s, toLower($search) AS term
        WHERE s.matriculationNumber = $search
           OR toLower(coalesce(s.name, '')) CONTAINS term
        RETURN
            s.matriculationNumber AS matNr,
            s.name                AS name
        ORDER BY s.name
        """
        return self._run(cypher, {"search": search})

    def get_registered_exams(self, mat_nr: str) -> list[dict]:
        cypher = """
        MATCH (s:Student {matriculationNumber: $matNr})-[:REGISTERS]->(e:Exam)
        OPTIONAL MATCH (s)-[g:HAS_GRADE]->(e)
        OPTIONAL MATCH (l:Lecture)-[:HAS_EXAM]->(e)
        RETURN
            elementId(e) AS examId,
            l.topic      AS subject,
            e.date       AS date,
            e.room       AS room,
            e.note       AS note,
            g.grade      AS existingGrade
        ORDER BY l.topic, e.date
        """
        return self._run(cypher, {"matNr": mat_nr})

    def grade_student(self, mat_nr: str, exam_id: str, grade: float) -> bool:
        cypher = """
        MATCH (s:Student {matriculationNumber: $matNr})-[:REGISTERS]->(e:Exam)
        WHERE elementId(e) = $examId
        MERGE (s)-[g:HAS_GRADE]->(e)
        SET g.grade = $grade
        RETURN count(g) AS updated
        """
        rows = self._run(cypher, {"matNr": mat_nr, "examId": exam_id, "grade": grade})
        return bool(rows) and rows[0]["updated"] == 1

    def delete_node(self, node_label: str, property_name: str, property_value: str, reason: str) -> bool:

        if not node_label.isalnum() or not property_name.isalnum():
            raise ValueError("Invalid label or property name")

        fetch_cypher = f"""
        MATCH (n:{node_label} {{{property_name}: $propValue}})
        RETURN n.name AS name
        """
        rows = self._run(fetch_cypher, {"propValue": property_value})
        if not rows:
            return False

        full_name = rows[0].get('name') or str(property_value)

        delete_cypher = f"""
        MATCH (n:{node_label} {{{property_name}: $propValue}})
        DETACH DELETE n
        """
        self._run_write(delete_cypher, {"propValue": property_value})

        notify_cypher = """
        CREATE (n:Notification {
            action:      'DELETE',
            nodeLabel:   $label,
            deletedId:   $propValue,
            deletedName: $name,
            reason:      $reason,
            timestamp:   datetime()
        })
        """
        self._run_write(notify_cypher, {
            "label":     node_label,
            "propValue": str(property_value),
            "name":      full_name,
            "reason":    reason,
        })
        return True

    def list_notifications(self) -> list[dict]:
        cypher = """
        MATCH (n:Notification)
        RETURN
            n.action      AS action,
            n.nodeLabel   AS nodeLabel,
            n.deletedId   AS deletedId,
            n.deletedName AS deletedName,
            n.reason      AS reason,
            toString(n.timestamp) AS timestamp
        ORDER BY n.timestamp DESC
        """
        return self._run(cypher)

    def get_lecture_participants(self, lecture_id: str) -> list[dict]:
        cypher = """
        MATCH (s:Student)-[:HEARS]->(l:Lecture {id: $lectureId})
        RETURN s.matriculationNumber AS matNr, s.name AS name
        ORDER BY s.name ASC
        """
        return self._run(cypher, {"lectureId": lecture_id})

    def add_participant_to_lecture(self, lecture_id: str, mat_nr: str) -> bool:
        cypher = """
        MATCH (s:Student {matriculationNumber: $matNr})
        MATCH (l:Lecture {id: $lectureId})
        MERGE (s)-[h:HEARS]->(l)
        RETURN count(h) AS created
        """
        rows = self._run(cypher, {"matNr": mat_nr, "lectureId": lecture_id})
        return bool(rows) and rows[0]["created"] > 0

    def update_student_data(self, old_mat_nr: str, new_mat_nr: str, new_name: str) -> bool:
        cypher = """
        MATCH (s:Student {matriculationNumber: $oldMatNr})
        SET s.matriculationNumber = $newMatNr, s.name = $newName
        RETURN count(s) AS updated
        """
        rows = self._run(cypher, {"oldMatNr": old_mat_nr, "newMatNr": new_mat_nr, "newName": new_name})
        return bool(rows) and rows[0]["updated"] > 0

    def get_person_connection(self, name_a: str, name_b: str) -> str:

        cypher_classmates = """
        MATCH (a:Student)-[:HEARS]->(l:Lecture)<-[:HEARS]-(b:Student)
        WHERE a.name = $nameA AND b.name = $nameB
        RETURN count(l) AS shared
        """
        rows_c = self._run(cypher_classmates, {"nameA": name_a, "nameB": name_b})
        if rows_c and rows_c[0]["shared"] > 0:
            return "classmates"

        cypher_colleagues = """
        MATCH (a:Professor)-[:TEACHES]->(l:Lecture)<-[:TEACHES]-(b:Professor)
        WHERE a.name = $nameA AND b.name = $nameB
        RETURN count(l) AS shared
        """
        rows_p = self._run(cypher_colleagues, {"nameA": name_a, "nameB": name_b})
        if rows_p and rows_p[0]["shared"] > 0:
            return "colleagues"

        return "none"

    def get_all_shortest_paths(self, name_a: str, name_b: str) -> list[dict]:

        cypher = """
        MATCH (a) WHERE coalesce(a.name, a.id, a.topic, '') = $nameA
        MATCH (b) WHERE coalesce(b.name, b.id, b.topic, '') = $nameB
        MATCH p = allShortestPaths((a)-[*]-(b))
        WHERE a <> b
        RETURN
            [n in nodes(p) | {labels: labels(n), name: coalesce(n.name, n.id, n.topic, n.subject, '<unknown>')}] as nodes,
            [r in relationships(p) | type(r)] as rels,
            length(p) as length
        ORDER BY length(p) ASC
        """
        return self._run(cypher, {"nameA": name_a, "nameB": name_b})
