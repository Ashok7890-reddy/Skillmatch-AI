from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

def create_resume_pdf():
    filename = "test_resume.pdf"
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(1*inch, height - 1*inch, "JOHN DOE")
    
    c.setFont("Helvetica", 12)
    c.drawString(1*inch, height - 1.3*inch, "Software Engineer")
    
    # Contact
    c.setFont("Helvetica-Bold", 12)
    c.drawString(1*inch, height - 1.8*inch, "CONTACT")
    c.setFont("Helvetica", 10)
    c.drawString(1*inch, height - 2.0*inch, "Email: john.doe@email.com")
    c.drawString(1*inch, height - 2.2*inch, "Phone: (555) 123-4567")
    c.drawString(1*inch, height - 2.4*inch, "Location: San Francisco, CA")
    
    # Summary
    c.setFont("Helvetica-Bold", 12)
    c.drawString(1*inch, height - 2.9*inch, "SUMMARY")
    c.setFont("Helvetica", 10)
    text = "Experienced Software Engineer with 5+ years of expertise in full-stack"
    c.drawString(1*inch, height - 3.1*inch, text)
    text = "development, machine learning, and cloud technologies."
    c.drawString(1*inch, height - 3.3*inch, text)
    
    # Technical Skills
    c.setFont("Helvetica-Bold", 12)
    c.drawString(1*inch, height - 3.8*inch, "TECHNICAL SKILLS")
    c.setFont("Helvetica", 10)
    c.drawString(1*inch, height - 4.0*inch, "Programming: Python, JavaScript, TypeScript, Java, SQL")
    c.drawString(1*inch, height - 4.2*inch, "Web: React, Node.js, Express, Flask, Django")
    c.drawString(1*inch, height - 4.4*inch, "ML: TensorFlow, PyTorch, scikit-learn, Pandas, NumPy")
    c.drawString(1*inch, height - 4.6*inch, "Cloud: AWS, Docker, Kubernetes, CI/CD, Jenkins")
    c.drawString(1*inch, height - 4.8*inch, "Databases: PostgreSQL, MongoDB, Redis, MySQL")
    
    # Experience
    c.setFont("Helvetica-Bold", 12)
    c.drawString(1*inch, height - 5.3*inch, "PROFESSIONAL EXPERIENCE")
    
    c.setFont("Helvetica-Bold", 10)
    c.drawString(1*inch, height - 5.5*inch, "Senior Software Engineer | Tech Corp | 2021 - Present")
    c.setFont("Helvetica", 10)
    c.drawString(1*inch, height - 5.7*inch, "- Led development of microservices architecture serving 1M+ users")
    c.drawString(1*inch, height - 5.9*inch, "- Implemented ML models for recommendation system")
    c.drawString(1*inch, height - 6.1*inch, "- Mentored team of 5 junior developers")
    c.drawString(1*inch, height - 6.3*inch, "- Technologies: Python, React, AWS, Docker, PostgreSQL")
    
    c.setFont("Helvetica-Bold", 10)
    c.drawString(1*inch, height - 6.7*inch, "Software Engineer | StartupXYZ | 2019 - 2021")
    c.setFont("Helvetica", 10)
    c.drawString(1*inch, height - 6.9*inch, "- Developed RESTful APIs using Flask and Node.js")
    c.drawString(1*inch, height - 7.1*inch, "- Built responsive frontend with React")
    c.drawString(1*inch, height - 7.3*inch, "- Technologies: JavaScript, Python, MongoDB, Redis")
    
    # Education
    c.setFont("Helvetica-Bold", 12)
    c.drawString(1*inch, height - 7.8*inch, "EDUCATION")
    c.setFont("Helvetica", 10)
    c.drawString(1*inch, height - 8.0*inch, "Bachelor of Science in Computer Science")
    c.drawString(1*inch, height - 8.2*inch, "University of California, Berkeley | 2015 - 2019")
    
    # Certifications
    c.setFont("Helvetica-Bold", 12)
    c.drawString(1*inch, height - 8.7*inch, "CERTIFICATIONS")
    c.setFont("Helvetica", 10)
    c.drawString(1*inch, height - 8.9*inch, "- AWS Certified Solutions Architect")
    c.drawString(1*inch, height - 9.1*inch, "- Google Cloud Professional Data Engineer")
    c.drawString(1*inch, height - 9.3*inch, "- Certified Kubernetes Administrator (CKA)")
    
    c.save()
    print(f"PDF resume created: {filename}")

if __name__ == "__main__":
    create_resume_pdf()
