import json
import os
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uvicorn

# ----------------------------
# Student Grade System Logic
# ----------------------------

class StudentGradeSystem:
    def __init__(self, filename="students.json"):
        self.filename = filename
        self.students = {}
        self.load_data()

    def load_data(self):
        if os.path.exists(self.filename):
            with open(self.filename, "r") as file:
                self.students = json.load(file)
        else:
            self.students = {}

    def save_data(self):
        with open(self.filename, "w") as file:
            json.dump(self.students, file, indent=4)

    def add_student(self, name, grade):
        self.students[name] = grade
        self.save_data()

    def update_student(self, name, grade):
        if name in self.students:
            self.students[name] = grade
            self.save_data()
            return True
        return False

    def delete_student(self, name):
        if name in self.students:
            del self.students[name]
            self.save_data()
            return True
        return False


# ----------------------------
# FastAPI Setup
# ----------------------------

app = FastAPI()
system = StudentGradeSystem()

class Student(BaseModel):
    name: str
    grade: int


# ----------------------------
# Frontend HTML
# ----------------------------

@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Student Grade System</title>
        <style>
            body {
                font-family: Arial;
                background: #f4f4f4;
                text-align: center;
                padding: 40px;
            }
            .box {
                background: white;
                padding: 20px;
                width: 400px;
                margin: auto;
                border-radius: 10px;
                box-shadow: 0 0 10px gray;
            }
            input {
                padding: 8px;
                margin: 5px;
                width: 90%;
            }
            button {
                padding: 8px 12px;
                margin: 5px;
                cursor: pointer;
            }
            #result {
                margin-top: 20px;
                text-align: left;
            }
        </style>
    </head>
    <body>

    <div class="box">
        <h2>Student Grade Management</h2>

        <input type="text" id="name" placeholder="Student Name">
        <input type="number" id="grade" placeholder="Grade">

        <br>

        <button onclick="addStudent()">Add</button>
        <button onclick="updateStudent()">Update</button>
        <button onclick="deleteStudent()">Delete</button>
        <button onclick="getStudents()">Display</button>

        <div id="result"></div>
    </div>

    <script>
        async function addStudent() {
            const name = document.getElementById("name").value;
            const grade = document.getElementById("grade").value;

            await fetch("/add", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({name, grade})
            });

            getStudents();
        }

        async function updateStudent() {
            const name = document.getElementById("name").value;
            const grade = document.getElementById("grade").value;

            await fetch("/update", {
                method: "PUT",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({name, grade})
            });

            getStudents();
        }

        async function deleteStudent() {
            const name = document.getElementById("name").value;

            await fetch(`/delete/${name}`, {
                method: "DELETE"
            });

            getStudents();
        }

        async function getStudents() {
            const res = await fetch("/students");
            const data = await res.json();

            let output = "<h3>Student List</h3>";
            for (let name in data) {
                output += `<p>${name} : ${data[name]}</p>`;
            }

            document.getElementById("result").innerHTML = output;
        }
    </script>

    </body>
    </html>
    """


# ----------------------------
# API Routes
# ----------------------------

@app.post("/add")
def add_student(student: Student):
    system.add_student(student.name, student.grade)
    return {"message": "Student added"}

@app.put("/update")
def update_student(student: Student):
    success = system.update_student(student.name, student.grade)
    if success:
        return {"message": "Student updated"}
    return {"message": "Student not found"}

@app.delete("/delete/{name}")
def delete_student(name: str):
    success = system.delete_student(name)
    if success:
        return {"message": "Student deleted"}
    return {"message": "Student not found"}

@app.get("/students")
def get_students():
    return system.students


# ----------------------------
# Run Server
# ----------------------------

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
    
    
    
    
    # command python project.py