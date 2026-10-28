import sqlite3
import os

def update():
    db_path = os.path.join(os.path.dirname(__file__), 'institute_lms.db')
    if not os.path.exists(db_path):
        print(f"Error: Database file not found at {db_path}")
        return

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    descriptions = {
        'Python Programming Masterclass': """Learn Python from absolute basics to advanced software engineering.
Syllabus Outline:
- Core Syntax, Operators & Control Flow
- Data Structures: Lists, Tuples, Sets, Dictionaries
- Object-Oriented Programming (OOP) in Python
- Working with APIs, JSON & Databases
- Web Development with Flask Framework
- Data Analysis with Pandas & Numpy

Duration: 3 Months
Shift: Morning & Evening""",

        'Full-Stack Web Development': """Become a developer by mastering frontend and backend tech stacks.
Syllabus Outline:
- HTML5 Semantics & CSS3 Grid/Flexbox Layouts
- Javascript Basics, ES6+ & Dynamic DOM Manipulation
- Backend development with Node.js & Express
- Databases: SQLite & MongoDB Integration
- Version Control with Git & GitHub Projects
- API integrations & Deployment on Cloud Platforms

Duration: 6 Months
Shift: Morning & Evening""",

        'DIT 1-Year Diploma in IT': """Official 1-Year Diploma in Information Technology certified skills.
Syllabus Outline:
- ICT Basics, Computer Hardware & Networking Essentials
- Operating Systems Installation & Management (Windows/Linux)
- Office Automation: Advanced MS Word, Excel & Access
- Databases & SQL programming basics
- Web Design: HTML, CSS & Basic JavaScript
- Graphic Designing basics using Photoshop

Duration: 1 Year
Shift: Morning & Weekend""",

        'Computer Application & MS Office': """Master standard office applications and computer operations.
Syllabus Outline:
- Keyboard Typing Skills (English & Urdu)
- MS Word: Formatting reports, letters & mail merge
- MS Excel: Formulas, charts, pivot tables & data sorting
- MS PowerPoint: Making premium slide decks & transitions
- Internet Research, Email Writing, & Google Suite tools
- Windows Utilities, printing, and file management

Duration: 3 Months
Shift: Morning & Evening""",

        'Complete Beautician & Hair Styling Masterclass': """Professional training for cosmetology, hair styling, and salon setups.
Syllabus Outline:
- Skin Type Analysis & Professional Facial Treatments
- Party, Bridal, and HD Photography Makeup skills
- Hair Cutting: Step cut, layer cut, bob cut, and styling
- Hair Color Chemistry: Highlights, lowlights, and dyes
- Waxing, Threading, Pedicure, and Manicure skills
- Salon management, sanitation, and client billing

Duration: 6 Months
Shift: Afternoon & Evening""",

        'Commercial Cooking & Culinary Arts': """Learn commercial kitchen skills, culinary arts, and food setups.
Syllabus Outline:
- Kitchen Safety, Sanitation & Knife Skills
- Traditional Pakistani cuisines and gravy bases
- Continental: Steaks, pastas, sauces & soups
- Chinese: Manchurian, chow mein, fried rice & hotpots
- Portion Control, Food Costing & Menu Planning
- Commercial kitchen setups & restaurant management

Duration: 3 Months
Shift: Afternoon & Weekend""",

        'Professional Baking & Pastry Arts': """Master baking, cake decorating, and dessert creation.
Syllabus Outline:
- Yeast doughs: Bread, pizza bases, croissants & buns
- Cakes: Sponges, chiffons, cupcakes & frostings
- Cake Decoration: Fondant molding, royal icing, and ganache
- Pastry doughs: Puff pastry, tarts & cookies
- Custards, puddings, and premium desserts
- Ingredient chemistry and baking temperatures

Duration: 3 Months
Shift: Morning & Afternoon""",

        'Digital Marketing & SEO Mastery': """Learn how to get traffic, rank websites, and generate sales.
Syllabus Outline:
- Search Engine Optimization (SEO) On-Page & Off-Page
- Search Console, Google Analytics & Webmaster setups
- Paid Ads: Facebook, Instagram, Google Ads & Tiktok Campaigns
- Social Media Content Strategy, copywriting & Canva design
- Email Marketing campaigns and Lead Generation setups
- Freelancing on Upwork & Fiverr using marketing skills

Duration: 3 Months
Shift: Evening & Weekend"""
    }

    for title, desc in descriptions.items():
        cur.execute("UPDATE courses SET description = ? WHERE title = ?", (desc, title))
    
    conn.commit()
    print("Database course descriptions updated successfully!")
    conn.close()

if __name__ == '__main__':
    update()
