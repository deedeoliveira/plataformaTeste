from flask import Flask, request, jsonify, render_template
from SPARQLWrapper import SPARQLWrapper, JSON

app = Flask(__name__)
fuseki_url = "http://localhost:3030/universityofminho/sparql"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/student-info", methods=["GET"])
def get_student_info():
    student_number = request.args.get("studentNumber")
    if not student_number:
        return jsonify({"error": "Missing studentNumber"}), 400

    sparql = SPARQLWrapper(fuseki_url)
    query = f"""
    PREFIX : <http://www.semanticweb.org/dekao/ontologies/2024/UMinho#>
    PREFIX foaf: <http://xmlns.com/foaf/0.1/>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

    SELECT ?student ?class ?studentFirstName ?studentLastName ?supervisor ?supervisorFirstName ?supervisorLastName WHERE {{
      ?student :studentNumber "{student_number}" .
      ?student rdf:type ?class .
      FILTER (
        !STRSTARTS(STR(?class), "http://www.w3.org/2002/07/owl#") &&
        !STRSTARTS(STR(?class), "http://www.w3.org/1999/02/22-rdf-syntax-ns#") &&
        !STRSTARTS(STR(?class), "http://www.w3.org/2000/01/rdf-schema#")
      )
      OPTIONAL {{ ?student foaf:firstName ?studentFirstName . }}
      OPTIONAL {{ ?student foaf:lastName ?studentLastName . }}
      ?student :isSupervisedBy ?supervisor .
      OPTIONAL {{ ?supervisor foaf:firstName ?supervisorFirstName . }}
      OPTIONAL {{ ?supervisor foaf:lastName ?supervisorLastName . }}
    }}
    """
    sparql.setQuery(query)
    sparql.setReturnFormat(JSON)
    results = sparql.query().convert()

    bindings = results["results"]["bindings"]
    if not bindings:
        return jsonify({"error": "Student not found"}), 404

    b = bindings[0]
    response = {
        "studentIRI": b["student"]["value"],
        "studentClass": b["class"]["value"],
        "studentFirstName": b.get("studentFirstName", {}).get("value", ""),
        "studentLastName": b.get("studentLastName", {}).get("value", ""),
        "supervisorIRI": b["supervisor"]["value"],
        "supervisorFirstName": b.get("supervisorFirstName", {}).get("value", ""),
        "supervisorLastName": b.get("supervisorLastName", {}).get("value", "")
    }
    return jsonify(response)

if __name__ == "__main__":
    app.run(debug=True)
